"""Read-only public package checks. Run before every release."""
from pathlib import Path
from html.parser import HTMLParser
import re,sys
ROOT=Path(__file__).resolve().parents[1]
errors=[]
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        for key in ['src','href']:
            value=attrs.get(key,'')
            if value and not value.startswith(('#','https://','http://','data:','mailto:')):
                if not (ROOT/'docs'/value.split('#')[0]).is_file():errors.append('Missing site asset: '+value)
parser=Links();parser.feed((ROOT/'docs/index.html').read_text(encoding='utf-8'))
for p in ROOT.rglob('*'):
    if any(part in ['.git','.venv','__pycache__','outputs','build','dist'] or part.endswith('.egg-info') for part in p.relative_to(ROOT).parts):continue
    if p.is_symlink():errors.append('Symlink: '+str(p.relative_to(ROOT)))
    if not p.is_file():continue
    if p.suffix.lower() in ['.pth','.pt','.ckpt','.mp4','.avi','.dcm','.nii','.pdf','.docx','.zip']:
        errors.append('Private/heavy artifact type: '+str(p.relative_to(ROOT)))
    if p.stat().st_size>5_000_000:errors.append('Oversized file: '+str(p.relative_to(ROOT)))
    if p.suffix in ['.py','.md','.html','.css','.js','.toml','.yml','.yaml','.json','.txt']:
        s=p.read_text(encoding='utf-8')
        if re.search(r'[A-Za-z]:[\\/](?:Users|Documents)|(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',s):
            errors.append('Potential private path or credential: '+str(p.relative_to(ROOT)))
print('Release check:', 'PASS' if not errors else 'FAIL')
for error in errors:print(error)
sys.exit(bool(errors))
