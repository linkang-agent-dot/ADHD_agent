"""Reject newly staged ordinary blobs over 10 MiB; never inspect working-file sizes."""
import subprocess
import sys

LIMIT = 10 * 1024 * 1024
# Live config tables under gdconfig/tsv/ that were already over the limit when this gate landed.
# They must stay ordinary text blobs: gdconfig/.gitattributes merges tsv/**/*.tsv with tsv3way,
# which cannot merge LFS pointers. Only such live tables qualify -- never copies elsewhere
# (e.g. AIDocs snapshots) or new large files. Keep CLAUDE.md and docs/git-hooks-setup.md in sync.
ALLOWED = {
    b"gdconfig/tsv/i18n/Text__Text.tsv",
    b"gdconfig/tsv/ItemObtain__ItemObtain.tsv",
}


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    # -z preserves spaces, tabs and non-ASCII filenames. Renames/copies are represented
    # as deletion/addition so their new paths receive the same check.
    changed = set(git("diff", "--cached", "--name-only", "--no-renames", "--diff-filter=AM", "-z").split(b"\0"))
    blobs = {}
    for entry in git("ls-files", "--stage", "-z").split(b"\0"):
        if not entry:
            continue
        metadata, path = entry.split(b"\t", 1)
        mode, oid, stage = metadata.split()
        if path in changed and stage == b"0" and mode in (b"100644", b"100755"):
            blobs.setdefault(oid, []).append(path)
    if not blobs:
        return 0
    result = subprocess.run(["git", "cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"],
                            input=b"\n".join(blobs) + b"\n", stdout=subprocess.PIPE, check=True)
    bad = []
    for line in result.stdout.splitlines():
        oid, kind, size = line.split()
        if kind == b"blob" and int(size) > LIMIT:
            for path in blobs[oid]:
                if path in ALLOWED:
                    print(f"[large-file] allowed: {path.decode('utf-8', errors='replace')}: {size.decode()} bytes", file=sys.stderr)
                else:
                    bad.append((path, int(size)))
    for path, size in bad:
        print(f"[large-file] {path.decode('utf-8', errors='replace')}: {size} bytes exceeds {LIMIT} bytes", file=sys.stderr)
    if bad:
        print("[large-file] Use Git LFS or an artifact store. Existing history is unchanged. "
              "A live gdconfig/tsv table merged by tsv3way may be registered in ALLOWED of .githooks/check_large_files.py. "
              "For any other intentional ordinary blob, document why and use SKIP_LARGE_FILE_CHECK=1.", file=sys.stderr)
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
