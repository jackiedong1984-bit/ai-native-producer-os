"""Validate public Skill package structure (not agent execution)."""
import argparse
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

try:
    import yaml
except ImportError:
    sys.exit("Install validation dependency: python -m pip install -r requirements-dev.txt")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--mode", choices=("repo", "install"), default="repo",
                    help="repo: any checkout directory; install: require directory = Skill name")
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
args = parser.parse_args()
root = args.root.resolve()
errors = []
required = (
    "SKILL.md", "LICENSE", "README.md", "README.en.md", "QUICKSTART.md",
    "COMPATIBILITY.md", "BRAND.md", "CHANGELOG.md", "CITATION.cff",
    "CONTRIBUTING.md", ".gitignore", "requirements-dev.txt",
    "references/producer-governance.md", "references/production-control.md",
    "references/screenwriting.md", "references/review-gates.md",
    "templates/user-profile.md", "templates/blind-review.md", "tests/acceptance.md",
)
for path in required:
    if not (root / path).is_file():
        errors.append(f"missing file: {path}")

def read_yaml(text, label):
    try:
        result = yaml.safe_load(text)
        if not isinstance(result, dict):
            raise ValueError("expected mapping")
        return result
    except (yaml.YAMLError, ValueError) as exc:
        errors.append(f"{label}: {exc}")
        return {}

skill = root / "SKILL.md"
if skill.is_file():
    text = skill.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    front = read_yaml(match.group(1), "SKILL frontmatter") if match else {}
    if not match:
        errors.append("SKILL.md: missing YAML frontmatter")
    name = front.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        errors.append("invalid Skill name")
    elif args.mode == "install" and name != root.name:
        errors.append(f"install directory must be named {name}")
    desc = front.get("description")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
        errors.append("invalid Skill description")
    if front.get("license") != "MIT":
        errors.append("expected MIT license")
    if len(text.splitlines()) > 500:
        errors.append("SKILL.md exceeds 500 lines")
    meta = front.get("metadata", {})
    version = meta.get("version") if isinstance(meta, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        errors.append("invalid metadata.version")
    if (root / "CITATION.cff").is_file():
        cff = read_yaml((root / "CITATION.cff").read_text(encoding="utf-8"), "CITATION.cff")
        if str(cff.get("version")) != version:
            errors.append("CITATION version differs from Skill version")
    for n in range(7):
        row = re.search(rf"^\|\s*G{n}\s+[^|]+\|\s*(.*?)\|", text, re.M)
        if not row or not re.search(r"\]\(references/[^)]+\)", row.group(1)):
            errors.append(f"G{n}: missing stage-to-reference mapping")

for path in ("private", "projects", "profiles", "local", "data", "logs"):
    if (root / path).exists():
        errors.append(f"private path present in public package: {path}")

def check_path(target, base, label):
    target = target.strip().strip("<>")
    parts = urlsplit(target)
    if parts.scheme or parts.netloc or not parts.path:
        return
    candidate = (base / unquote(parts.path)).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        errors.append(f"{label}: link escapes package: {target}")
        return
    if not candidate.exists():
        errors.append(f"{label}: missing path: {target}")

for f in root.rglob("*.md"):
    rel = f.relative_to(root)
    if any(part.startswith(".") for part in rel.parts):
        continue
    text = f.read_text(encoding="utf-8")
    links = re.compile(r"\[[^\]\n]+\]\(([^)\s]+)(?:\s+[^)]*)?\)")
    for m in links.finditer(text):
        check_path(m.group(1), f.parent, rel)
    # Bare references/ and templates/ paths are relative to Skill root.
    rest = links.sub("", text)
    for target in set(re.findall(r"(?:references|templates|scripts|tests|benchmarks|examples)/[A-Za-z0-9_./-]+\.(?:md|py|csv|json|yaml|yml)", rest)):
        check_path(target, root, rel)

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"PASS: {args.mode} static package checks; no agent execution tested")
