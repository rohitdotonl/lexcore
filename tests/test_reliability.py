"""Recovery and diagnostics, using a tiny dictionary instead of installed data."""
from contextlib import closing
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from builders import discovery as index_builder
import sample
from lexcore import LexCore, __main__, contextual, core, discovery

WORKER = """import json, sys
print("ready", flush=True)
for line in sys.stdin:
    if {crash}: sys.exit(1)
    print(json.dumps([1.0] * (len(json.loads(line)[1]) + 1)), flush=True)
"""


def write_receipt(data):
    names = ("lexicon.sqlite3", "metadata.sqlite3")
    (data / "public.sha256").write_text("".join(
        f"{hashlib.sha256((data / n).read_bytes()).hexdigest()}  {n}\n" for n in names))


class DataTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name) / "data"
        with patch("builtins.print"):
            sample.build(self.data)

    def reverse(self, data):
        with LexCore(data) as reader:
            return [hit["word"] for hit in reader.reverse("fear of heights", limit=1)["results"]]

    def test_index_survives_a_copy_without_timestamps(self):
        write_receipt(self.data)
        index_builder.build(self.data)
        copy = self.data.with_name("copy")
        shutil.copytree(self.data, copy, copy_function=shutil.copyfile)
        os.utime(copy / "lexicon.sqlite3", (1, 1))
        self.assertEqual(self.reverse(copy), ["acrophobia"])
        before = (copy / "discovery.sqlite3").stat().st_ino
        index_builder.build(copy)
        self.assertEqual((copy / "discovery.sqlite3").stat().st_ino, before)
        self.assertEqual(discovery.index_signatures(self.data / "discovery.sqlite3")[0],
                         discovery.index_signatures(copy / "discovery.sqlite3")[0])

    def test_timestamp_bound_index_still_opens_after_a_receipt_appears(self):
        index_builder.build(self.data)
        write_receipt(self.data)
        self.assertEqual(self.reverse(self.data), ["acrophobia"])

    def test_different_lexicon_is_stale(self):
        write_receipt(self.data)
        index_builder.build(self.data)
        with closing(sqlite3.connect(self.data / "lexicon.sqlite3")) as db:
            db.execute("insert into forms values('changed','dictionary')")
            db.commit()
        write_receipt(self.data)
        self.assertEqual(self.reverse(self.data), [])
        with LexCore(self.data) as reader:
            self.assertEqual(reader.status()["features"]["reverse"], "stale")

    def test_status_from_python_worker_and_command_line(self):
        with LexCore(self.data) as reader:
            status = reader.status()
        self.assertEqual((status["version"], status["profile"]), (1, "oewn"))
        self.assertEqual(set(status["features"].values()), {"missing"})
        base = [sys.executable, "-m", "lexcore", "--data", str(self.data)]
        env = {**os.environ, "PYTHONPATH": str(sample.ROOT / "engine")}
        command = subprocess.run([*base, "status"], capture_output=True, check=True, env=env)
        self.assertEqual(json.loads(command.stdout), status)
        worker = subprocess.run([*base, "serve"], input=b'{"action":"status"}\n',
                                capture_output=True, check=True, env=env)
        self.assertEqual(json.loads(worker.stdout), status)


    def test_part_of_speech_without_readings_keeps_the_entry(self):
        def model(line, options):
            return [1.0] * (len(options) + 1)

        with LexCore(self.data) as reader:
            for pos in ("adj", "noun"):
                result = core.lookup(reader.db, "bank", context="We sat on the river bank.", requested_pos=pos,
                                     grammar_weights={"unused": [0] * 4}, sense_model=model)
                self.assertEqual({g["pos"] for g in result["groups"]}, {"noun", "verb"})


class ServeTests(unittest.TestCase):
    def test_bad_requests_leave_the_worker_running(self):
        class Engine:
            def lookup(self, query):
                if query == "disk":
                    raise OSError("disk")
                if query == "empty":
                    raise AssertionError
                return {"word": query}

        lines = (b'{"query":"disk"}', b'{"query":"empty"}', b'{"query":"\xff"}', b"[", '{"query":"café"}'.encode())
        stdin = io.TextIOWrapper(io.BytesIO(b"\n".join(lines) + b"\n"), encoding="ascii")
        with patch("sys.stdin", stdin), patch("sys.stdout", new_callable=io.StringIO) as output:
            __main__.serve(Engine())
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(replies), 5)
        self.assertTrue(all(reply["error"] for reply in replies[:4]))
        self.assertEqual(replies[4], {"word": "café"})


    def test_request_ids_and_suspension(self):
        calls = []

        class Engine:
            def lookup(self, query):
                return {"id": "word", "word": query}

            def suspend_inference(self, *, fallback_only=False):
                calls.append(fallback_only)

        jobs = [{"query": "a", "requestId": 0}, {"query": "a"}, {"action": "missing", "requestId": "x"},
                {"query": "a", "requestId": [1]}, {"query": "a", "requestId": True},
                {"action": "suspend", "requestId": 7}, {"action": "suspend", "fallback_only": True},
                {"action": "close"}]
        stdin = io.TextIOWrapper(io.BytesIO("\n".join(map(json.dumps, jobs)).encode()))
        with patch("sys.stdin", stdin), patch("sys.stdout", new_callable=io.StringIO) as output:
            __main__.serve(Engine())
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(replies[0], {"id": "word", "word": "a", "requestId": 0})
        self.assertEqual(replies[1], {"id": "word", "word": "a"})
        self.assertEqual((replies[2]["requestId"], replies[2]["error"]), ("x", "Unknown action"))
        for reply in (replies[3], replies[4], replies[7]):
            self.assertIn("error", reply)
            self.assertNotIn("requestId", reply)
        self.assertEqual(replies[5:7], [{"version": 1, "requestId": 7}, {"version": 1}])
        self.assertEqual(calls, [False, True])


class WorkerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.crash, self.launches, self.now = False, 0, 1000.0
        real = subprocess.Popen

        def launch(command, **options):
            self.launches += 1
            return real([sys.executable, "-c", WORKER.format(crash=self.crash)], **options)

        for target, name, value in ((contextual.subprocess, "Popen", launch),
                                    (contextual, "verified", lambda *args: True),
                                    (contextual.time, "monotonic", lambda: self.now)):
            patcher = patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.model = contextual.LocalModel(Path(temp.name), Path(temp.name), files={})
        self.addCleanup(self.model.close)

    def test_restart_after_a_delay_and_keep_scores(self):
        self.assertEqual(self.model("a", ["x", "y"]), [1.0] * 3)
        self.model.suspend()
        self.crash = True
        self.assertIsNone(self.model("b", ["x", "y"]))
        self.assertEqual(self.model.state, "retrying")
        self.assertEqual(self.model("a", ["x", "y"]), [1.0] * 3)
        self.crash = False
        self.assertIsNone(self.model("b", ["x", "y"]))
        self.assertEqual(self.launches, 2)
        self.now += 31
        self.assertEqual(self.model("b", ["x", "y"]), [1.0] * 3)
        self.assertEqual(self.model.state, "active")
        # Audits must still see that this run was incomplete.
        self.assertTrue(self.model.failed)

    def test_idle_exit_restarts_at_once(self):
        self.model("a", ["x", "y"])
        self.model.worker.kill()
        self.model.worker.wait()
        self.assertEqual(self.model("b", ["x", "y"]), [1.0] * 3)
        self.assertFalse(self.model.failed)

    def test_repeated_failures_disable_the_model(self):
        self.crash = True
        for _ in range(6):
            self.assertIsNone(self.model("a", ["x", "y"]))
            self.now += 601
        self.assertEqual(self.launches, 4)
        self.assertEqual(self.model.state, "failed")


if __name__ == "__main__":
    unittest.main()
