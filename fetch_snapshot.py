#!/usr/bin/env python3
"""Download an OSM snapshot release, check it against a pinned manifest, and install it.

    fetch_snapshot.py MANIFEST --dest DIR [--check] [--from TARBALL]

MANIFEST (e.g. manifests/osm-data-v2.sha256, or your own pinned copy) names the repo, tag and asset
in '# repo:', '# tag:' and '# asset:' lines, then '<sha256>  <path>' per file. Only those files are
unpacked, into a staging folder, and checked there; DIR is touched only when all of them match.
Does nothing when DIR already matches. --check only checks DIR (exit 1 when something differs).
--from uses a tarball already on disk instead of downloading.

Stdlib only; no token (the repo is public). Python 3.12, or 3.11.4 / 3.10.12 or later (tar filter).
Data (c) OpenStreetMap contributors, ODbL 1.0. This script: MIT (LICENSE.md).
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path


def read_manifest(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    """(header keys -> values, file path -> sha256)."""
    head: dict[str, str] = {}
    files: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line.startswith("#"):
            key, sep, val = line[1:].partition(":")
            if sep and key.strip() in ("repo", "tag", "asset"):
                head[key.strip()] = val.strip()
        elif line:
            digest, name = line.split(maxsplit=1)
            files[name.strip()] = digest
    missing = [k for k in ("repo", "tag", "asset") if k not in head]
    if missing or not files:
        raise ValueError(f"{path}: needs '# repo:', '# tag:', '# asset:' and at least one file "
                         f"(missing: {', '.join(missing) or 'files'})")
    for name in files:
        if name.startswith("/") or ".." in Path(name).parts:
            raise ValueError(f"{path}: unsafe path {name!r}")
    return head, files


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bad_files(root: Path, files: dict[str, str]) -> list[str]:
    bad = []
    for name, digest in files.items():
        p = root / name
        if not p.is_file():
            bad.append(f"missing: {p}")
        elif sha256(p) != digest:
            bad.append(f"hash differs from the manifest: {p}")
    return bad


def download(repo: str, tag: str, asset: str, dest: Path) -> None:
    url = f"https://github.com/{repo}/releases/download/{tag}/{asset}"
    req = urllib.request.Request(url, headers={"User-Agent": "osm-snapshots-fetch"})
    with urllib.request.urlopen(req, timeout=300) as r, dest.open("wb") as f:
        shutil.copyfileobj(r, f)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--from", dest="tarball", type=Path)
    args = ap.parse_args(argv)
    if not hasattr(tarfile, "data_filter"):
        print(f"Python {sys.version.split()[0]} is too old: needs 3.12, or 3.11.4 / 3.10.12 or later",
              file=sys.stderr)
        return 1
    try:
        head, files = read_manifest(args.manifest)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    tag, asset = head["tag"], head["asset"]
    if not (bad := bad_files(args.dest, files)):
        print(f"{tag} already in place and matching ({args.dest})")
        return 0
    if args.check:
        print("\n".join(bad), file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        tgz, stage = Path(tmp) / asset, Path(tmp) / "stage"
        stage.mkdir()
        try:
            if args.tarball:
                shutil.copyfile(args.tarball, tgz)
            else:
                download(head["repo"], tag, asset, tgz)
            with tarfile.open(tgz) as t:
                for name in files:                  # only the manifest's files, nothing else
                    t.extract(name, stage, filter="data")
        except urllib.error.HTTPError as e:
            print(f"{asset}: download failed: {e.code} {e.reason} ({e.url})", file=sys.stderr)
            return 1
        except (OSError, urllib.error.URLError, tarfile.TarError, KeyError) as e:
            print(f"{asset}: download or unpack failed: {e}", file=sys.stderr)
            return 1
        if bad := bad_files(stage, files):
            print("\n".join(bad) + f"\n{asset}: hash check failed, nothing installed", file=sys.stderr)
            return 1
        for name in files:
            (args.dest / name).parent.mkdir(parents=True, exist_ok=True)
            tmp_dst = (args.dest / name).with_name((args.dest / name).name + ".part")
            shutil.copyfile(stage / name, tmp_dst)
            tmp_dst.replace(args.dest / name)
    if bad := bad_files(args.dest, files):
        print("\n".join(bad), file=sys.stderr)
        return 1
    print(f"{tag} installed in {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
