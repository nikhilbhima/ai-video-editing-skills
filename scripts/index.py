#!/usr/bin/env python3
"""Writes the skill list in README.md from each skill's SKILL.md, so the list never drifts.

    python3 scripts/index.py           rewrite the list between the markers
    python3 scripts/index.py --check   exit 1 if the README list is stale

The list sits between <!-- skills:start --> and <!-- skills:end --> in README.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402  (reuses the front matter reader)

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START, END = "<!-- skills:start -->", "<!-- skills:end -->"
ORDER = {"core": 0, "tool": 1, "style": 2}


def first_sentence(desc):
    desc = desc.strip()
    if desc.lower().startswith("use when "):
        desc = desc[len("use when "):]
        desc = desc[0].upper() + desc[1:]
    cut = desc.find(". ")
    return desc if cut < 0 else desc[: cut + 1]


def rows():
    items = []
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        skill = folder / "SKILL.md"
        if not skill.exists():
            continue
        fm = check.front_matter(skill.read_text(encoding="utf-8"), skill) or {}
        meta = fm.get("metadata") or {}
        items.append((ORDER.get(meta.get("kind"), 9), folder.name, fm, meta))
    items.sort()
    out = ["| Skill | What it makes | Engine | Preview |", "| --- | --- | --- | --- |"]
    for _, name, fm, meta in items:
        kind = meta.get("kind", "")
        engine = meta.get("engine", "") if kind == "style" else ""
        if kind != "style":
            preview = "(shared)"
        elif meta.get("preview", "").startswith("http"):
            preview = f"[watch]({meta['preview']})"
        else:
            preview = "coming soon"
        out.append(f"| [`{name}`](skills/{name}/SKILL.md) | {first_sentence(fm.get('description', ''))} | {engine} | {preview} |")
    return "\n".join(out)


def main():
    text = README.read_text(encoding="utf-8")
    a, b = text.find(START), text.find(END)
    if a < 0 or b < 0:
        print("README.md is missing the skills markers")
        sys.exit(1)
    new = text[: a + len(START)] + "\n" + rows() + "\n" + text[b:]
    if "--check" in sys.argv:
        if new != text:
            print("README skill list is stale: run python3 scripts/index.py")
            sys.exit(1)
        return
    README.write_text(new, encoding="utf-8")
    print("README skill list updated")


if __name__ == "__main__":
    main()
