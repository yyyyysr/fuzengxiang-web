"""Copy the part of the full knowledge base that the website needs at runtime into ./kb.

    python scripts/sync_kb.py [--src ../藏书家智能体/knowledge_base]

The full knowledge base (corpus, pipeline, extraction caches) lives in the wiki-knowledge-base
repository; this repository only carries what the server reads, so a fresh clone runs as is.
"""
from __future__ import annotations

import argparse
import filecmp
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRS = ["assets", "wiki", "data/export", "data/index/onnx"]
FILES = ["data/index/kb.sqlite", "data/index/embeddings.npy", "data/index/embeddings_ids.json",
         "pipeline/kb/__init__.py", "pipeline/kb/config.py", "pipeline/kb/wiki.py"]


def mirror(src: Path, dst: Path) -> int:
    """Make dst an exact copy of src; returns the number of files written or removed."""
    changed = 0
    for f in src.rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts:
            t = dst / f.relative_to(src)
            if not t.exists() or not filecmp.cmp(f, t, shallow=False):
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, t)
                changed += 1
    for t in sorted(dst.rglob("*"), reverse=True):
        rel = t.relative_to(dst)
        if t.is_file() and not (src / rel).exists():
            t.unlink()
            changed += 1
        elif t.is_dir() and not any(t.iterdir()):
            t.rmdir()
    return changed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT.parent / "藏书家智能体" / "knowledge_base"))
    src, dst = Path(ap.parse_args().src).resolve(), ROOT / "kb"
    if not (src / "data" / "export").exists():
        raise SystemExit(f"not a knowledge base: {src}")
    total = 0
    for d in DIRS:
        total += mirror(src / d, dst / d)
    for f in FILES:
        s, t = src / f, dst / f
        if not t.exists() or not filecmp.cmp(s, t, shallow=False):
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, t)
            total += 1
    size = sum(p.stat().st_size for p in dst.rglob("*") if p.is_file())
    print(f"kb/ synced from {src}: {total} files changed, {size / 1048576:.1f} MB total")


if __name__ == "__main__":
    main()
