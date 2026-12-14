"""Build a read-only sense-cluster sidecar index offline from installed databases.

Links near-duplicate Wiktionary sub-senses per (word, pos) without modifying
canonical sense IDs, definitions, or existing databases.
"""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from lexcore import LexCore
from lexcore.ranking import tokens
from lexcore.semantic import DOT


def cluster_group(word, senses, parents, vectors):
    """Return [(sense_id, cluster_id)] for merged senses in one POS group."""
    real = [s for s in senses if not s.get("inflection")]
    n = len(real)
    if n < 2:
        return []
    uf = list(range(n))

    def find(x):
        while uf[x] != x:
            uf[x] = uf[uf[x]]
            x = uf[x]
        return x

    embs = [vectors.embed(s["definition"], word) for s in real]
    toks = [tokens(s["definition"]) - tokens(word) for s in real]
    syns = [set(s.get("synonyms", ())) for s in real]
    ants = [set(s.get("antonyms", ())) for s in real]
    for i in range(n):
        for j in range(i + 1, n):
            if (syns[i] & ants[j]) or (syns[j] & ants[i]):
                continue
            sim = DOT(embs[i], embs[j])
            same_parent = (
                real[i]["id"] in parents
                and parents[real[i]["id"]] == parents.get(real[j]["id"])
            )
            shared_tok = len(toks[i] & toks[j])
            shared_syn = bool(syns[i] & syns[j])
            if (same_parent and sim >= 0.58) or (
                sim >= 0.80 and (shared_tok >= 2 or shared_syn)
            ):
                ri, rj = find(i), find(j)
                if ri != rj:
                    # Keep the earlier (higher-priority) sense ID as cluster representative.
                    if ri < rj:
                        uf[rj] = ri
                    else:
                        uf[ri] = rj

    groups = {}
    for i, sense in enumerate(real):
        groups.setdefault(find(i), []).append(sense["id"])
    rows = []
    for root, members in groups.items():
        if len(members) > 1:
            canonical = real[root]["id"]
            for sid in members:
                rows.append((word, sid, canonical))
    return rows


def build(directory, target, *, words=None):
    """Build clusters.sqlite3 from an installed enriched dictionary with vectors."""
    from lexcore import core
    from lexcore.ranking import identifier

    directory = Path(directory).resolve()
    target = Path(target)
    if target.exists():
        raise FileExistsError(target)
    rows = []
    with LexCore(directory, use_senses=False, use_syntax=False) as engine:
        vectors = engine._vectors()
        if vectors is None:
            raise ValueError("Semantic vectors are required to build sense clusters")
        if words is not None:
            for word in words:
                result = engine.lookup(word, exact=True, example_limit=0)
                if not result.get("groups"):
                    continue
                parents = engine._parent_readings(word)
                for group in result["groups"]:
                    if len(group["senses"]) >= 2:
                        rows.extend(cluster_group(word, group["senses"], parents, vectors))
        else:
            # Fast streaming pass directly over entries table, skipping single-sense POS groups.
            parent_map = {}
            if engine._parent_path:
                with closing(sqlite3.connect(engine._parent_path.as_uri() + "?mode=ro", uri=True)) as pdb:
                    for word, sid, gloss in pdb.execute("select word,id,gloss from parents"):
                        parent_map.setdefault(word, {})[sid] = gloss
            current_key = None
            bucket = []

            def flush(word, raw_rows):
                entries = core.decoded_entries(raw_rows)
                by_pos = {}
                for entry in entries:
                    by_pos.setdefault(entry["pos"], []).extend(entry["senses"])
                parents = parent_map.get(word, {})
                for pos, raw_senses in by_pos.items():
                    if len(raw_senses) < 2:
                        continue
                    seen = set()
                    senses = []
                    for s in raw_senses:
                        gloss = " ".join(s["definition"].casefold().split()).rstrip(".")
                        if not gloss or gloss in seen:
                            continue
                        seen.add(gloss)
                        if not s.get("inflection"):
                            s["id"] = identifier(word, pos, gloss)
                            senses.append(s)
                    if len(senses) >= 2:
                        rows.extend(cluster_group(word, senses, parents, vectors))

            for key, w, blob in engine.db.execute(
                "SELECT key, word, entry FROM entries WHERE instr(key, ' ') = 0 ORDER BY key, rowid"
            ):
                if key != current_key:
                    if current_key is not None and bucket:
                        flush(current_key, bucket)
                    current_key = key
                    bucket = []
                bucket.append((w, blob))
            if current_key is not None and bucket:
                flush(current_key, bucket)
    with closing(sqlite3.connect(target)) as db:
        db.execute(
            "create table clusters(word text,id text,cluster text,primary key(word,id)) without rowid"
        )
        db.executemany("insert or ignore into clusters values (?,?,?)", sorted(rows))
        db.commit()
        if db.execute("pragma integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Invalid cluster index")
    if target.stat().st_size > 24_000_000:
        raise ValueError("Cluster index exceeds size budget")
    return len(rows)


def upgrade(directory):
    directory = Path(directory).resolve()
    with TemporaryDirectory(dir=directory) as folder:
        stage = Path(folder) / "clusters.sqlite3"
        count = build(directory, stage)
        stage.replace(directory / "clusters.sqlite3")
        return count


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", help="Dictionary data directory")
    args = parser.parse_args()
    from lexcore import data_path

    data_dir = Path(args.data) if args.data else data_path()
    count = upgrade(data_dir)
    print(f"Built clusters.sqlite3 ({count} clustered sense links)")
