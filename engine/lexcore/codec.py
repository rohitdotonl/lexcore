"""Per-reader shared dictionary for version 3 lexicons. Supplements stay plain zlib."""
import hashlib
import zlib


def unpack(value):
    """Version 2 blobs or JSON text from the version 3 reader and legacy fixtures."""
    return zlib.decompress(value) if isinstance(value, bytes) else value


def decoder(db):
    row = db.execute("select dictionary,sha256 from entry_codec where id=1").fetchone()
    if not row or not isinstance(row[0], bytes) or not 0 < len(row[0]) <= 32768:
        raise ValueError("Invalid entry compression dictionary")
    dictionary, digest = row
    if hashlib.sha256(dictionary).hexdigest() != digest:
        raise ValueError("Corrupt entry compression dictionary")

    # Consume the shared zlib header and dictionary ID once. Cloning this
    # state avoids checksumming 32 KiB for each small entry. zlib still
    # validates the individual stream trailer. Accept other compression levels.
    header = zlib.compressobj(level=6, zdict=dictionary).compress(b"")
    ready = zlib.decompressobj(zdict=dictionary)
    ready.decompress(header)

    def decode(blob):
        if blob.startswith(header):
            stream = ready.copy()
            blob = blob[len(header):]
        else:
            stream = zlib.decompressobj(zdict=dictionary)
        data = stream.decompress(blob)
        if not stream.eof or stream.unused_data:
            raise ValueError("Incomplete or trailing entry data")
        return data

    return decode


def configure(db):
    """Expose the original row IDs and JSON text only when an entry is selected."""
    version = db.execute("pragma main.user_version").fetchone()[0]
    if version == 2:
        return
    if version != 3:
        raise ValueError("Unsupported index version")
    db.create_function("lexcore_unpack", 1, decoder(db), deterministic=True)
    db.execute("""create temp view entries as
                  select rowid, key, word, cast(lexcore_unpack(entry) as text) as entry
                  from main.entries""")
