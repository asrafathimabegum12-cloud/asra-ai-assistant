from pathlib import Path
import re
import shutil
import sys
from datetime import datetime

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / 'frontend'
if not FRONTEND.is_dir():
    print('ERROR: I could not find a frontend folder beside this script.')
    print('Copy this script into your project1 folder, beside backend and frontend.')
    sys.exit(1)

stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
BACKUP = ROOT / f'.asra_repair_backup_{stamp}'
BACKUP.mkdir(exist_ok=True)

CONFIG = """/* Shared API address for local development and Render deployment. */
(function () {
  const isLocal = ['localhost', '127.0.0.1'].includes(window.location.hostname);
  window.API_BASE = isLocal ? 'http://127.0.0.1:8018' : window.location.origin;
})();
"""

# Only active top-level frontend pages/scripts are changed. Historical backups are skipped.
SKIP_PARTS = ('backup', 'before-', 'sidebar-cleanup', 'sidebar-fixed')
changed = []

# Add the shared API configuration before any page scripts execute.
for path in sorted(FRONTEND.glob('*.html')):
    if any(part in path.name.lower() for part in SKIP_PARTS):
        continue
    original = path.read_text(encoding='utf-8-sig', errors='replace')
    updated = original
    if 'api-config.js' not in updated:
        if re.search(r'<head[^>]*>', updated, flags=re.I):
            updated = re.sub(r'(<head[^>]*>)', r'\1\n    <script src="api-config.js"></script>', updated, count=1, flags=re.I)
        else:
            print(f'WARNING: no <head> tag found in {path.name}; skipped config insertion')
    if updated != original:
        shutil.copy2(path, BACKUP / path.name)
        path.write_text(updated, encoding='utf-8')
        changed.append(path.relative_to(ROOT).as_posix())

(FRONTEND / 'api-config.js').write_text(CONFIG, encoding='utf-8')
changed.append('frontend/api-config.js (created)')

# Update active JS and HTML files. Backups are intentionally untouched.
for pattern in ('*.js', '*.html'):
    for path in sorted(FRONTEND.glob(pattern)):
        if any(part in path.name.lower() for part in SKIP_PARTS):
            continue
        original = path.read_text(encoding='utf-8-sig', errors='replace')
        updated = original
        # Replace quoted absolute API URLs with concatenation, preserving query strings.
        updated = re.sub(
            r"(['\"])https?://(?:127\.0\.0\.1|localhost):8018([^'\"]*)\1",
            lambda m: 'window.API_BASE + ' + repr(m.group(2)),
            updated,
        )
        # Replace absolute API URL prefixes inside template literals.
        updated = re.sub(r'https?://(?:127\.0\.0\.1|localhost):8018(?=/api/)', '${window.API_BASE}', updated)
        # The common helper and saved-profiles page use the shared global value.
        if path.name == 'feature-common.js':
            updated = re.sub(
                r"const API_BASE\s*=\s*[\s\S]*?;",
                'const API_BASE = window.API_BASE;', updated, count=1
            )
        if path.name == 'users.js':
            updated = re.sub(r"^const API_BASE\s*=\s*[^;]+;", 'const API_BASE = window.API_BASE;', updated, count=1)
        if path.name == 'dashboard.html':
            updated = re.sub(r'const API_BASE\s*=\s*window\.location\.origin\s*;', 'const API_BASE = window.API_BASE;', updated, count=1)
        if updated != original:
            shutil.copy2(path, BACKUP / path.name)
            path.write_text(updated, encoding='utf-8')
            rel = path.relative_to(ROOT).as_posix()
            if rel not in changed:
                changed.append(rel)

# Safety check: report remaining local API URLs in active files (not historical backups).
remaining = []
for pattern in ('*.js', '*.html'):
    for path in FRONTEND.glob(pattern):
        if any(part in path.name.lower() for part in SKIP_PARTS):
            continue
        data = path.read_text(encoding='utf-8-sig', errors='replace')
        if re.search(r'https?://(?:127\.0\.0\.1|localhost):8018', data):
            remaining.append(path.relative_to(ROOT).as_posix())

print('\nAsra AI Assistant API repair finished.')
print(f'Backup folder: {BACKUP.name}')
print(f'Files updated/created: {len(changed)}')
for item in changed:
    print('  -', item)
if remaining:
    print('\nWARNING: local API address still appears in these active files:')
    for item in remaining:
        print('  -', item)
else:
    print('\nSUCCESS: no hardcoded localhost:8018 API URLs remain in active top-level HTML/JS files.')
print('\nNext: restart your local app and test it before pushing the changes to GitHub/Render.')
