#!/usr/bin/env python3
"""Checks every skill in this repo before a merge. Standard library only.

    python3 scripts/check.py

Checks, per skill folder in skills/:
  - SKILL.md exists and its front matter uses only the Agent Skills fields
    (name, description, license, compatibility, metadata, allowed-tools);
  - name matches the folder, is lowercase-hyphen and at most 64 characters;
  - description is 1 to 1024 characters, compatibility at most 500;
  - metadata.kind is core, style or tool; a style names its engine and a status;
    a style marked ready links a preview and an example;
  - a style links to ../video-core/SKILL.md, so the shared rules are read first;
  - SKILL.md stays under 500 lines and every relative link in it resolves;
  - markdown written for this repo has no em or en dashes (house style).
Repo-wide: no video, audio or font files are tracked, no file is over 5 MB,
and the README style list is current (scripts/index.py --check).
Exit code 1 on any failure.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MEDIA = {".mp4", ".mov", ".mkv", ".webm", ".wav", ".mp3", ".m4a", ".aiff", ".flac",
         ".ttf", ".otf", ".woff", ".woff2"}
# third-party code keeps its own text; the house style applies to our own markdown
STYLE_EXEMPT = ("/parts/", "/LICENSE", "/node_modules/")

errors = []


def fail(path, msg):
    errors.append(f"{path.relative_to(ROOT) if isinstance(path, Path) else path}: {msg}")


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def front_matter(text, path):
    """Parse the simple YAML subset skills use: top-level scalars, folded
    scalars (>- or |) and one level of string metadata."""
    if not text.startswith("---\n"):
        fail(path, "SKILL.md must start with '---' front matter")
        return None
    end = text.find("\n---", 4)
    if end < 0:
        fail(path, "front matter is not closed with '---'")
        return None
    lines = text[4:end].split("\n")
    data, meta, key, block = {}, None, None, None
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t"):
            if block is not None:
                data[key] = (data[key] + " " + line.strip()).strip()
            elif meta is not None:
                m = re.match(r"^\s+([A-Za-z0-9_-]+):\s*(.*)$", line)
                if not m:
                    fail(path, f"cannot read metadata line: {line.strip()}")
                    continue
                meta[m.group(1)] = unquote(m.group(2))
            else:
                fail(path, f"unexpected indented line: {line.strip()}")
            continue
        block, meta = None, None
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            fail(path, f"cannot read front matter line: {line}")
            continue
        key, val = m.group(1), m.group(2)
        if key == "metadata" and not val:
            meta = {}
            data[key] = meta
        elif val in (">", ">-", "|", "|-"):
            data[key], block = "", True
        else:
            data[key] = unquote(val)
    return data


def check_skill(folder):
    skill = folder / "SKILL.md"
    if not skill.exists():
        fail(folder, "missing SKILL.md")
        return
    text = skill.read_text(encoding="utf-8")
    fm = front_matter(text, skill)
    if fm is None:
        return
    for k in fm:
        if k not in ALLOWED:
            fail(skill, f"front matter field '{k}' is not an Agent Skills field (claude.ai rejects it)")
    name = fm.get("name", "")
    if name != folder.name:
        fail(skill, f"name '{name}' must match the folder name '{folder.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        fail(skill, "name must be lowercase letters, digits and single hyphens, at most 64 characters")
    desc = fm.get("description", "")
    if not 1 <= len(desc) <= 1024:
        fail(skill, f"description must be 1 to 1024 characters (has {len(desc)})")
    if len(fm.get("compatibility", "")) > 500:
        fail(skill, "compatibility must be at most 500 characters")
    meta = fm.get("metadata")
    if not isinstance(meta, dict):
        fail(skill, "metadata block is required")
        meta = {}
    kind = meta.get("kind")
    if kind not in ("core", "style", "tool"):
        fail(skill, "metadata.kind must be core, style or tool")
    if kind == "style":
        if not meta.get("engine"):
            fail(skill, "a style must name its engine in metadata.engine")
        status = meta.get("status")
        if status not in ("draft", "ready"):
            fail(skill, "metadata.status must be draft or ready")
        if status == "ready":
            for f in ("preview", "example"):
                if not meta.get(f, "").startswith("http"):
                    fail(skill, f"a ready style needs metadata.{f} as a link to a rendered film")
        if "../video-core/SKILL.md" not in text:
            fail(skill, "a style must tell the agent to read ../video-core/SKILL.md first")
    n = text.count("\n") + 1
    if n > 500:
        fail(skill, f"SKILL.md is {n} lines; keep it under 500 and move detail to references/")
    body = text[text.find("\n---", 4) + 4:]
    for target in re.findall(r"\]\(([^)#\s]+)\)", body) + re.findall(r"`((?:references|looks|scripts|assets)/[^`\s]+)`", body):
        if target.startswith(("http://", "https://", "mailto:")) or "<" in target or "*" in target:
            continue
        if not (folder / target).exists():
            fail(skill, f"link or path '{target}' does not exist in this skill")


def check_style_text():
    for md in ROOT.rglob("*.md"):
        p = str(md)
        if any(s in p for s in STYLE_EXEMPT) or "/.git/" in p:
            continue
        t = md.read_text(encoding="utf-8")
        for i, line in enumerate(t.split("\n"), 1):
            if "—" in line or "–" in line:
                fail(md, f"line {i}: use a comma, colon or full stop instead of a dash (house style)")
                break


def check_tracked_files():
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        files = [p.relative_to(ROOT) for p in ROOT.rglob("*") if p.is_file() and "/.git/" not in str(p)]
    else:
        files = [Path(f) for f in out.decode().split("\0") if f]
    for f in files:
        full = ROOT / f
        if f.suffix.lower() in MEDIA:
            fail(f, "video, audio and font files do not go in git; host previews on a release or link them")
        if full.exists() and full.stat().st_size > 5 * 1024 * 1024:
            fail(f, "file is over 5 MB")


def check_examples():
    readme = ROOT / "examples" / "README.md"
    if not readme.is_file():
        return
    t = readme.read_text(encoding="utf-8")
    if "<!-- fill" in t:
        fail(readme, "an entry still has <!-- fill --> markers: finish it (scripts/add_example.py writes them)")
    for target in re.findall(r'src="([^"]+)"|\]\(([^)#\s]+)', t):
        rel = target[0] or target[1]
        if rel.startswith("http"):
            continue
        if not (readme.parent / rel).exists():
            fail(readme, f"'{rel}' does not exist")


def main():
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if not folders:
        fail(SKILLS, "no skills found")
    for folder in folders:
        check_skill(folder)
    check_style_text()
    check_tracked_files()
    check_examples()
    idx = subprocess.run([sys.executable, str(ROOT / "scripts" / "index.py"), "--check"], capture_output=True, text=True)
    if idx.returncode != 0:
        fail("README.md", idx.stdout.strip() or idx.stderr.strip() or "style list is stale: run python3 scripts/index.py")
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s).")
        sys.exit(1)
    print(f"ok: {len(folders)} skills checked")


if __name__ == "__main__":
    main()
