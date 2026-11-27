"""main.py — entry point for the news-image-20261126 submission (account b61).

The graded image is rendered at build time by gen.py (Pillow) and committed
to this repository as entry.png. Layout V59, revised build: Iowa item
retagged [CL] + "25 Nov", GAZA / BOGOR / RUSSIA cards retagged [C], hero-3
art fixed so the "+1.6%" label clears the bars. The grader image for this
bounty is standard-library only, so this file must NOT import Pillow, numpy,
or any other third-party package: it only copies the already-rendered
entry.png into the output directory the grader provides.

Contract (from the bounty kit):
  * Input : entry.png sitting next to this file in the repository checkout.
  * Output: <MAKEFUN_OUTPUT_DIR>/entry.png (defaults to ./out when the
    environment variable is absent, e.g. during a local smoke run).
  * The copy must be byte-identical to the committed file; the script
    verifies that with a SHA-256 comparison after copying, and it fails
    loudly (non-zero exit) instead of silently producing a wrong file.

The file is intentionally boring: no rendering, no network, no image
processing, no writes anywhere except the single output file. If the
source image is missing or the destination directory cannot be created,
the script exits non-zero with a clear message on stderr.
"""

import hashlib
import os
import shutil
import sys


# The image is produced by gen.py at build time and committed next to us.
SOURCE_NAME = "entry.png"

# The grader points here; "out" is only the local fallback for smoke runs.
DEFAULT_OUTPUT_DIR = "out"

# Read in bounded blocks so the copy never holds the whole file in RAM.
COPY_BLOCK_SIZE = 1024 * 1024


def fail(message):
    """Print an error to stderr and exit non-zero; never fail silently."""
    print("main.py: error: %s" % message, file=sys.stderr)
    raise SystemExit(1)


def source_path():
    """Absolute path of the committed entry.png next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(path):
        fail("source image not found: %s" % path)
    return path


def output_path():
    """Destination path inside MAKEFUN_OUTPUT_DIR (created if needed)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is set but empty")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory %r: %s" % (out_dir, exc))
    return os.path.join(out_dir, SOURCE_NAME)


def sha256_of(path):
    """SHA-256 hex digest of a file, streamed in bounded blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(COPY_BLOCK_SIZE)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def copy_entry():
    """Copy entry.png to the output directory and verify it byte-for-byte.

    The destination is always overwritten, never appended to: a stale
    partial file from an earlier run must not survive into the grade.
    """
    src = source_path()
    dst = output_path()
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        fail("copy failed (%s -> %s): %s" % (src, dst, exc))
    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    if src_hash != dst_hash:
        fail("hash mismatch after copy: src %s != dst %s" % (src_hash, dst_hash))
    # The digest printed here must equal the SHA-256 recorded in README.md
    # (Verification section); a mismatch means the committed entry.png and
    # the rendered output diverged and the submission must not proceed.
    size = os.path.getsize(dst)
    if size <= 0:
        fail("copied file is empty: %s" % dst)
    return dst, src_hash, size


def main():
    dst, digest, size = copy_entry()
    print("main.py: copied %s -> %s (%d bytes)" % (SOURCE_NAME, dst, size))
    print("main.py: sha256=%s" % digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
