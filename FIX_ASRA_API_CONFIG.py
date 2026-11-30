from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / 'frontend'
CONFIG = FRONTEND / 'api-config.js'

if not FRONTEND.is_dir():
    print('ERROR: frontend folder not found. Put this file beside the frontend folder in project1.')
    sys.exit(1)

content = '''/* Shared API address for local development and Render deployment. */
(function () {
  const isLocal = ['localhost', '127.0.0.1'].includes(window.location.hostname);
  window.API_BASE = isLocal
    ? 'http://127.0.0.1:8018'
    : window.location.origin;
  console.log('Asra API address:', window.API_BASE);
})();
'''
CONFIG.write_text(content, encoding='utf-8')

bad = []
for page in sorted(FRONTEND.glob('*.html')):
    data = page.read_text(encoding='utf-8-sig', errors='replace')
    if 'api-config.js' not in data:
        bad.append(page.name)

print('SUCCESS: frontend/api-config.js has been corrected.')
print('Local browser pages will use http://127.0.0.1:8018.')
print('Deployed pages will use their own Render origin.')
if bad:
    print('\nWARNING: these pages do not load api-config.js:')
    for name in bad:
        print(' -', name)
else:
    print('All top-level HTML pages load api-config.js.')
print('\nNow refresh the website with Ctrl+Shift+R.')
input('Press Enter to close...')
