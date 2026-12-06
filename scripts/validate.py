from pathlib import Path
import re, sys
root=Path(__file__).resolve().parents[1]
errors=[]
s=(root/'SKILL.md').read_text(encoding='utf-8')
assert s.startswith('---\n')
front=s.split('---',2)[1]
name=re.search(r'^name: (.+)$',front,re.M).group(1)
if name!=root.name or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',name) or len(name)>64:errors.append('name/directory mismatch')
if len(s.splitlines())>500:errors.append('SKILL too long')
if not re.search(r'^description: .{1,1024}$',front,re.M):errors.append('description invalid')
if 'license: MIT' not in front or not (root/'LICENSE').is_file():errors.append('missing license')
for f in root.rglob('*.md'):
    t=f.read_text(encoding='utf-8')
    for link in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',t):
        if '://' in link or link.startswith('#'):continue
        p=link.split('#')[0]
        if p and not (f.parent/p).exists():errors.append(f'{f.relative_to(root)}: broken link {p}')
for p in ('private','projects','profiles','local','data','logs'):
    if (root/p).exists():errors.append(f'private path included: {p}')
for f in ('README.md','README.en.md','QUICKSTART.md','BRAND.md','COMPATIBILITY.md','CONTRIBUTING.md','.gitignore','templates/user-profile.md','references/producer-governance.md','references/production-control.md'):
    if not (root/f).is_file():errors.append(f'missing {f}')
print('PASS: package static checks' if not errors else '\n'.join(errors))
sys.exit(bool(errors))
