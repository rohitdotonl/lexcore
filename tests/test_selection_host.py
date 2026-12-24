"""Native messaging validates selections and exposes only local definitions."""
import io
import json
import os
import struct
from unittest import TestCase
from unittest.mock import Mock, patch
from clients.chromium import host


def frame(value):
    data = value if isinstance(value, bytes) else json.dumps(value).encode()
    return struct.pack("=I", len(data)) + data


class SelectionHostTests(TestCase):
    def test_mismatch_and_missing_offsets_rejected_before_lookup(self):
        reader = Mock()
        for span in ([0, 4], None, [True, 5], [-4, 9]):
            with self.assertRaises(ValueError):
                host.lookup(dict(query="bank", context="the bank", span=span), reader)
        reader.assert_not_called()

    def test_pass_exact_span_and_limit_fields(self):
        reader = Mock()
        lookup = reader.return_value.lookup
        lookup.return_value = dict(groups=[dict(senses=[dict(definition="shore", examples=["test"])])])
        result = host.lookup(dict(query="bank", context="the bank", span=[4, 8], action="save"), reader)
        lookup.assert_called_once_with("bank", context="the bank", span=[4, 8], limit=3, example_limit=0)
        self.assertEqual(result, {"meanings": ["shore"]})

    def session(self, data, *, close=True, idle=5):
        source, sink = os.pipe()
        self.addCleanup(os.close, source)
        os.write(sink, data)
        if close:
            os.close(sink)
        else:
            self.addCleanup(os.close, sink)
        output = io.BytesIO()
        with patch.object(host, "LexCore") as reader:
            reader.return_value.lookup.return_value = {"groups": [{"senses": [{"definition": "shore"}]}]}
            host.serve(source, output, idle=idle)
        replies, raw = [], output.getvalue()
        while raw:
            size, = struct.unpack("=I", raw[:4])
            replies.append(json.loads(raw[4:4 + size]))
            raw = raw[4 + size:]
        return replies, reader

    def test_one_reader_serves_a_connection_and_survives_bad_jobs(self):
        replies, reader = self.session(
            frame({"query": "bank", "requestId": 1}) + frame({"query": "", "requestId": 2})
            + frame([]) + frame(b"{") + frame({"query": "bank"}))
        self.assertEqual(replies, [{"meanings": ["shore"], "requestId": 1}, {"error": True, "requestId": 2},
                                   {"error": True}, {"error": True}, {"meanings": ["shore"]}])
        reader.assert_called_once_with()
        reader.return_value.close.assert_called_once_with()

    def test_bad_frames_end_the_connection(self):
        for data in (struct.pack("=I", 0), struct.pack("=I", 1 << 30), struct.pack("=I", 9) + b"{}", b"\x01"):
            replies, reader = self.session(data)
            self.assertEqual(replies, [{"error": True}])
            reader.assert_not_called()

    def test_idle_connection_ends_and_releases_the_reader(self):
        replies, reader = self.session(frame({"query": "bank"}), close=False, idle=0.05)
        self.assertEqual(len(replies), 1)
        reader.return_value.close.assert_called_once_with()
