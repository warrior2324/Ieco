"""Split assets/site.css into what the live site can use and what only the retired VECTOR demos used.

Usage: python3 tools/split_css.py          (report only)
       python3 tools/split_css.py --write  (rewrite site.css, write the rest to vector-demo.css)
Rules split out on a later run are added to the end of vector-demo.css.

A rule is moved out only when every one of its selectors needs a class or id that appears nowhere in
the live HTML or the live scripts. Anything uncertain stays."""
import re, os, glob, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
css = open(f'{ROOT}/assets/site.css', encoding='utf-8').read()

words = set(); prefixes = set()
live = [f for f in glob.glob(f'{ROOT}/**/*.html', recursive=True) if '/tools/' not in f and '/supabase/' not in f]
live += [f for f in glob.glob(f'{ROOT}/assets/*.js') if not f.endswith('vector.js')]
for f in live:
    s = open(f, encoding='utf-8').read()
    for w in re.findall(r'[A-Za-z0-9_-]+', s):
        words.add(w)
        if w.endswith('-') and len(w) > 2: prefixes.add(w)
def used(name):
    if name in words: return True
    return any(name.startswith(p) for p in prefixes)

def blocks(text):
    """Yield top-level items: ('comment', s) | ('rule', prelude, body) | ('at', prelude, body) | ('raw', s)."""
    i, n = 0, len(text)
    while i < n:
        if text[i].isspace(): i += 1; continue
        if text.startswith('/*', i):
            j = text.index('*/', i) + 2; yield ('comment', text[i:j]); i = j; continue
        j = i; q = None
        while j < n:
            c = text[j]
            if q:
                if c == '\\': j += 1
                elif c == q: q = None
            elif c in '"\'': q = c
            elif c in '{;': break
            j += 1
        if j >= n: yield ('raw', text[i:]); break
        if text[j] == ';': yield ('raw', text[i:j + 1]); i = j + 1; continue
        prelude = text[i:j].strip(); k = j + 1; depth = 1; q = None
        while k < n and depth:
            c = text[k]
            if q:
                if c == '\\': k += 1
                elif c == q: q = None
            elif c in '"\'': q = c
            elif c == '{': depth += 1
            elif c == '}': depth -= 1
            elif text.startswith('/*', k): k = text.index('*/', k) + 1
            k += 1
        body = text[j + 1:k - 1]
        yield (('at' if prelude.startswith('@') else 'rule'), prelude, body); i = k

def split_sel(sel):
    out, cur, d = [], '', 0
    for c in sel:
        if c in '([': d += 1
        elif c in ')]': d -= 1
        if c == ',' and d == 0: out.append(cur); cur = ''
        else: cur += c
    out.append(cur); return [s.strip() for s in out if s.strip()]

def strip_fn(sel):
    # drop the contents of :not(), :is(), :where(), :has() and attribute selectors: they never make a selector dead
    prev = None
    while prev != sel:
        prev = sel; sel = re.sub(r':(not|is|where|has)\([^()]*\)', '', sel)
    return re.sub(r'\[[^\]]*\]', '', sel)

def dead_selector(sel):
    s = strip_fn(sel)
    names = re.findall(r'[.#](-?[A-Za-z_][\w-]*)', s)
    return any(not used(nm) for nm in names)

def dead_rule(prelude):
    sels = split_sel(prelude)
    return bool(sels) and all(dead_selector(s) for s in sels)

live_out, dead_out, stats = [], [], {'rules': 0, 'dead': 0}
keyframes = []
for it in blocks(css):
    if it[0] in ('comment', 'raw'): live_out.append(it[1]); continue
    kind, prelude, body = it
    if kind == 'rule':
        stats['rules'] += 1
        if dead_rule(prelude): stats['dead'] += 1; dead_out.append(f'{prelude} {{{body}}}')
        else: live_out.append(f'{prelude} {{{body}}}')
    else:
        if prelude.startswith(('@media', '@supports')):
            L, Dd = [], []
            for sub in blocks(body):
                if sub[0] in ('comment', 'raw'): L.append(sub[1]); continue
                if sub[0] == 'at': L.append(f'{sub[1]} {{{sub[2]}}}'); continue
                stats['rules'] += 1
                if dead_rule(sub[1]): stats['dead'] += 1; Dd.append(f'  {sub[1]} {{{sub[2]}}}')
                else: L.append(f'  {sub[1]} {{{sub[2]}}}')
            if L: live_out.append(prelude + ' {\n' + '\n'.join(L) + '\n}')
            if Dd: dead_out.append(prelude + ' {\n' + '\n'.join(Dd) + '\n}')
        elif prelude.startswith('@keyframes'):
            keyframes.append((prelude.split()[1], f'{prelude} {{{body}}}', len(live_out)))
            live_out.append(None)   # placeholder, decided below
        else:
            live_out.append(f'{prelude} {{{body}}}')
live_text = '\n'.join(x for x in live_out if x)
for name, text, idx in keyframes:
    if re.search(r'\b' + re.escape(name) + r'\b', live_text): live_out[idx] = text
    else: dead_out.append(text)
live_text = '\n'.join(x for x in live_out if x) + '\n'
dead_text = ('/* Styles for the retired VECTOR platform, portal, desk and stress-test demos, and for earlier editions\n   of the fund page (Dec 2026).\n'
             '   No live page uses them. They were split out of site.css on 12 Dec 2026 and are kept, with\n'
             '   assets/vector.js and the tools/vx_*.py builders, for the future VECTOR website.\n'
             '   To revive a demo, load this file after site.css. */\n' + '\n'.join(dead_out) + '\n')
print(stats, 'live', len(live_text), 'dead', len(dead_text))
if '--write' in sys.argv:
    open(f'{ROOT}/assets/site.css', 'w', encoding='utf-8').write(live_text)
    demo = f'{ROOT}/assets/vector-demo.css'
    if os.path.exists(demo) and dead_out:      # never lose what was split out before: add to it
        open(demo, 'a', encoding='utf-8').write('\n/* split out later */\n' + '\n'.join(dead_out) + '\n')
    elif dead_out:
        open(demo, 'w', encoding='utf-8').write(dead_text)
    print('written')
