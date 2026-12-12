"""VECTOR page, third edition (11 Dec 2026).

Order, as a serious investor would want to read it:
  hero (the best selling point) → the platform (guided tour and how it works) → I'ECO Capital (the bank)
  → the intelligence software → the two desks → risk (stress test, then the rules) → the client portal
  → the seed partner brief → contact.

Usage: python3 tools/build_vector.py money-management.html [en|ru]"""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import vx_common
from vx_common import T

PATH = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
vx_common.set_lang(LANG)
import vx_platform, vx_cutaway, vx_portal, vx_sections

s = open(PATH, encoding='utf-8').read()
src = open(os.path.join(os.path.dirname(PATH) or '.', 'what-we-do.html'), encoding='utf-8').read()
i = src.index('<svg class="orbit"')
ORBIT = src[i:src.index('</svg>', i) + 6]
seed_start = s.index('<section id="seed"')
old_seed = s[seed_start:s.index('</section>', seed_start) + len('</section>')]

body = '\n\n'.join([
    vx_sections.hero(ORBIT),
    vx_platform.build(),
    vx_cutaway.build(),
    vx_sections.intelligence(vx_sections.today()),
    vx_sections.desks(),
    vx_sections.risk(),
    vx_portal.build(),
    vx_sections.seed(old_seed),
])
a = s.index('<section id="top"')
# the VECTOR body ends at a marker; the generic contact section is not repeated on this page (12 Dec)
END = '<!-- /vector -->'
if END in s:
    b = s.index(END) + len(END)
else:
    b = s.index('<section id="connect"')
    b = s.index('</section>', b) + len('</section>')
s = s[:a] + body + '\n' + END + s[b:]
s = re.sub(r'<title>[^<]*</title>', '<title>I\'ECO Holdings | VECTOR</title>', s, count=1)
if 'assets/vector.js' not in s:
    up = '../' if os.path.dirname(PATH).endswith('ru') else ''
    s = s.replace('</body>', f'<script src="{up}assets/vector.js" defer></script>\n</body>', 1)
open(PATH, 'w', encoding='utf-8').write(s)
if vx_common.MISSING:
    json.dump(vx_common.MISSING, open('/tmp/vx_missing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('missing translations:', len(vx_common.MISSING))
print('VECTOR page built', LANG)
