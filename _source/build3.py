"""Tidebook static site generator v3: full Fischipedia content, quests, cross-links, new look.
Inputs: data.json, items.json, wiki.json, icons.webp, bait.webp, items.webp, locs.webp, hero.webp, site.css, site.js
Usage: python3 build3.py https://user.github.io/tidebook"""
import json, re, os, shutil, html, sys
from PIL import Image

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, 'dist')
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://example.github.io/tidebook').rstrip('/')
D = json.load(open(os.path.join(SRC, 'data.json')))
IT = json.load(open(os.path.join(SRC, 'items.json')))
W = json.load(open(os.path.join(SRC, 'wiki.json')))
X = json.load(open(os.path.join(SRC, 'extras.json')))
if os.path.exists(os.path.join(SRC, 'full.json')):
    FULL = json.load(open(os.path.join(SRC, 'full.json')))
    for k, p in FULL.items():
        if '/' in k: continue
        W[k] = p
    for k, p in FULL.items():
        if k.endswith('/Change History'):
            par = W.get(k.rsplit('/', 1)[0])
            body = p.get('lead', '') + ''.join(x for _, _, x in p['secs'])
            if par is not None and body and not any(h == 'Change History' for _, h, _ in par['secs']): par['secs'].append([2, 'Change History', body])
RDIR = json.load(open(os.path.join(SRC, 'redirects.json'))) if os.path.exists(os.path.join(SRC, 'redirects.json')) else {}
IT['items'] = [t for t in IT['items'] if not re.match(r'^-?\d+(\.\d+)?, ', t['n']) and '§' not in t['n'] and len(t['n']) > 2]
M = D['meta']; SNAP = M['fetched'][:10]
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)
strip = lambda h: re.sub(r'\s+([,.;:!?)])', r'\1', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or '')))).strip()

RARS = [('trash','Trash','#8d8d8d'),('common','Common','#7fa9ad'),('uncommon','Uncommon','#4fbf5c'),('unusual','Unusual','#b06cb8'),('rare','Rare','#6a5fc0'),('legendary','Legendary','#e0902e'),('mythic','Mythic','#f2386f'),('exotic','Exotic','#f28c28'),('secret','Secret','#8f8f8f'),('relic','Relic','#22b877'),('fragment','Fragment','#f0450f'),('gemstone','Gemstone','#a22ff2'),('divine-secret','Divine Secret','#7564ff'),('apex','Apex','#d60000'),('seed','Seed','#74b51b'),('event','Event','#4a64d9'),('limited-plus','Limited+','#d08a20')]
RI = {r[0]: i for i, r in enumerate(RARS)}
def rinfo(k): return RARS[RI[k]] if k in RI else (k, (k or 'Unknown').replace('-', ' ').title(), '#7d8a96')
def rar(k): r = rinfo(k); return f'<span class="rar" style="--rc:{r[2]}">{e(r[1])}</span>'
def rank(k): return -1 if k in ('seed', 'event', 'limited-plus') else RI.get(k, -1)
def slugify(s):
    s = s.lower().replace("'", '').replace('&', 'and')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'page'
def assign(items, used=None):
    used = set() if used is None else used
    for it in items:
        b = slugify(it['n']); s = b; k = 2
        while s in used: s = f'{b}-{k}'; k += 1
        used.add(s); it['u'] = s
for key in ('fish', 'rods', 'locs', 'bait', 'mut'): assign(D[key])
assign(IT['items'])
def num(s):
    t = str(s or '').replace(',', '').replace('kg', '').replace('%', '').replace('C$', '').strip()
    if t.startswith('inf'): return float('inf')
    if t.startswith('-inf'): return float('-inf')
    try: return float(t)
    except ValueError: return None
def fmt(x):
    if x is None: return '—'
    if x == float('inf'): return 'Unlimited'
    return f"{x:,.2f}".rstrip('0').rstrip('.')
def area(f): return f['m'] or (f['l'] or '').split(', ')[0] or 'Unknown'
def price(r):
    m = re.search(r'([\d,]+)C\$', r['src']); return int(m.group(1).replace(',', '')) if m else None
def region(r): return re.sub(r'\s*\([\d,]+ XP\)', '', r['j'])
def wiki(n): return 'https://fischipedia.org/wiki/' + n.replace(' ', '_').replace('?', '%3F')
SRCN = {'fishing-rod': 'Fishing rod', 'crab-cage': 'Crab cage', 'harpoon-gun': 'Harpoon gun', 'spear': 'Spear', 'fish-barrel': 'Fish barrel'}
def srcname(s): return SRCN.get(s, s.replace('-', ' ').capitalize())

# ---------- images ----------
if os.path.exists(OUT): shutil.rmtree(OUT)
for d in ('fish', 'rods', 'items', 'islands', 'bait', 'mutations', 'npcs', 'quests', 'wiki', 'updates', 'img/i', 'img/b', 'img/t', 'img/l', 'assets'): os.makedirs(os.path.join(OUT, d))
shutil.copy(os.path.join(SRC, 'hero.webp'), os.path.join(OUT, 'img/hero.webp'))
def cutter(sheet, cols, cell, folder):
    im = Image.open(os.path.join(SRC, sheet)).convert('RGBA'); done = {}
    def get(i):
        if i is None or i < 0: return None
        if i not in done:
            im.crop(((i % cols) * cell, (i // cols) * cell, (i % cols + 1) * cell, (i // cols + 1) * cell)).save(os.path.join(OUT, folder, f'{i}.webp'), 'WEBP', quality=88)
            done[i] = f'{folder}/{i}.webp'
        return done[i]
    return get
ICON = cutter('icons.webp', M['iconCols'], M['iconCell'], 'img/i')
BICON = cutter('bait.webp', M['baitCols'], M['iconCell'], 'img/b')
TICON = cutter('items.webp', IT['cols'], IT['cell'], 'img/t')
locim = Image.open(os.path.join(SRC, 'locs.webp')).convert('RGB'); LW, LH, LC = M['locW'], M['locH'], M['locCols']
for k, l in enumerate(D['locs']):
    locim.crop(((k % LC) * LW, (k // LC) * LH, (k % LC + 1) * LW, (k // LC + 1) * LH)).save(os.path.join(OUT, 'img/l', f"{l['u']}.webp"), 'WEBP', quality=82)
    l['ic'] = f"img/l/{l['u']}.webp"
for f in D['fish']: f['ic'] = ICON(f['i'])
for r in D['rods']: r['ic'] = ICON(r['i'])
for b in D['bait']: b['ic'] = BICON(b['i'])
for t in IT['items']: t['ic'] = TICON(t.get('i', -1))
for m in D['mut']: m['ic'] = None
for f in ('site.css', 'site.js'): shutil.copy(os.path.join(SRC, f), os.path.join(OUT, 'assets', f))
open(os.path.join(OUT, 'assets/favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0c2533"/><path d="M5 17c4-7 12-8 17-3l4-3-1 5 1 5-4-3c-5 6-13 5-17-1z" fill="#f4c152"/><circle cx="10" cy="16" r="1.6" fill="#0c2533"/></svg>')

# ---------- wiki pages: canonical titles, entity registry, link resolution ----------
P, alias = {}, {}
for k, p in W.items():
    t = p['t']; P.setdefault(t, p); alias[k.lower()] = t; alias[t.lower()] = t
for k, t in RDIR.items():
    t = t.split('#')[0]
    if t in W: alias.setdefault(k.lower(), W[t]['t'])
ENT = {}
def reg(name, url, icon, kind, obj=None):
    ENT.setdefault(name.lower(), {'url': url, 'ic': icon, 'kind': kind, 'n': name, 'obj': obj})
for f in D['fish']: reg(f['n'], f"fish/{f['u']}.html", f['ic'], 'fish', f)
for r in D['rods']: reg(r['n'], f"rods/{r['u']}.html", r['ic'], 'rod', r)
for l in D['locs']: reg(l['n'], f"islands/{l['u']}.html", None, 'island', l)
for b in D['bait']: reg(b['n'], f"bait/{b['u']}.html", b['ic'], 'bait', b)
for m in D['mut']: reg(m['n'], f"mutations/{m['u']}.html", None, 'mutation', m)
for t in IT['items']: reg(t['n'], f"items/{t['u']}.html", t['ic'], 'item', t)
def plain_lead(p): return strip(p.get('lead', ''))[:400].lower()
def is_npc(p):
    secs = {s[1] for s in p['secs']}; labs = {x[1] for x in p['ib']}
    return bool(secs & {'Quest', 'Quests', 'Questline'}) or (bool(labs & {'Location', 'Locations'}) and ' npc' in ' ' + plain_lead(p))
NPCS, WIKIS = [], []
used_slugs = set()
def uslug(n):
    b = slugify(n); s = b; k = 2
    while s in used_slugs: s = f'{b}-{k}'; k += 1
    used_slugs.add(s); return s
for t, p in sorted(P.items()):
    if t.lower() in ENT: continue
    if is_npc(p):
        s = uslug(t); reg(t, f'npcs/{s}.html', None, 'npc', p); NPCS.append((t, s, p))
    else:
        s = uslug(t); reg(t, f'wiki/{s}.html', None, 'wiki', p); WIKIS.append((t, s, p))
for k, t in alias.items():
    if k not in ENT and t.lower() in ENT: ENT[k] = ENT[t.lower()]
def resolve(target):
    x = target.lower().strip()
    return ENT.get(x) or ENT.get(alias.get(x, '').lower())
def owns(name):
    """The wiki page whose canonical title is this entity's own name (not a redirect to a list page)."""
    t = alias.get(name.lower())
    return P.get(t) if t and t.lower() == name.lower() else None

LINK = re.compile(r'<a data-w="([^"]*)">(.*?)</a>', re.S)
def rewrite(h, up, icons=True):
    h = (h or '').replace('<br></br>', '<br>').replace('<hr></hr>', '<hr>')
    def a(m):
        tgt = html.unescape(m.group(1)); inner = re.sub(r'^(.{3,}?) ?\1$', r'\1', m.group(2).strip()); r = resolve(tgt)
        if r:
            ico = f'<img class="li" src="{up}{r["ic"]}" alt="" loading="lazy">' if icons and r.get('ic') and r['kind'] in ('fish', 'rod', 'item', 'bait') else ''
            return f'<a href="{up}{r["url"]}">{ico}{inner}</a>'
        return inner
    h = LINK.sub(a, h)
    h = re.sub(r'<span class="mut" data-c="(#[0-9a-fA-F]{3,8})">', r'<span class="mut" style="--c:\1">', h)
    h = re.sub(r'<span class="it" data-r="([a-z-]+)">', lambda m: f'<span class="it" style="--rc:{rinfo(m.group(1))[2]}">', h)
    h = re.sub(r'<table>', '<div class="tw"><table>', h); h = h.replace('</table>', '</table></div>')
    return collapse_dups(h)
_EXACT_A = re.compile(r'(<a\b[^>]*>(?:(?!</a>).)*?</a>)(?:\s*\1)+', re.S)
_ICON_A = re.compile(r'<a href="([^"]+)"([^>]*)>((?:(?!</a>|<a ).)*?)</a>\s*<a href="\1"([^>]*)>((?:(?!</a>|<a ).)*?)</a>', re.S)
def _atxt(s): return re.sub(r'<[^>]+>', '', s).strip()
def collapse_dups(h):
    prev = None
    while prev != h:
        prev = h
        h = _EXACT_A.sub(r'\1', h)
        def r(m):
            a3, a5 = m.group(3), m.group(5)
            if _atxt(a3) == _atxt(a5) or not _atxt(a3) or not _atxt(a5):
                keep3 = len(_atxt(a3)) >= len(_atxt(a5))
                return f'<a href="{m.group(1)}"{m.group(2) if keep3 else m.group(4)}>{a3 if keep3 else a5}</a>'
            return m.group(0)
        h = _ICON_A.sub(r, h)
    return h
FOLD = {'dialogue', 'catch quips', 'skins', 'change history', 'full bestiary', 'gallery'}
def sections(p, up, skip=()):
    out, toc = [], []
    ss = p['secs']
    for i, (lv, h, x) in enumerate(ss):
        has_kids = i + 1 < len(ss) and ss[i + 1][0] > lv
        if h in skip or (not strip(x) and not has_kids): continue
        sid = slugify(h); body = rewrite(x, up)
        if h.lower() in FOLD: body = f'<details><summary>Show {e(h.lower())}</summary>{body}</details>'
        tag = 'h2' if lv <= 2 else 'h3'
        out.append(f'<{tag} id="{sid}">{e(h)}</{tag}>{body}')
        if lv <= 2: toc.append((sid, h))
    return ''.join(out), toc
def wiki_ib(p, up, skip_groups=('Colors', 'Visuals')):
    rows, grp = [], None
    for g, l, v in p['ib']:
        if g in skip_groups: continue
        l = re.split(r'(?:This|Level required|The (?:fish|rod))', l)[0].strip()
        v = re.sub(r'%\s*(\d+(?:\.\d+)?(?: - \d+(?:\.\d+)?)? seconds)', r'% <small>(\1)</small>', v).replace('infkg', 'Unlimited')
        v = re.sub(r'\s*\bThis (?:rod|fish|item|bait)\b[^<.]*\.', '', v)
        v = re.sub(r'([^.<>]{6,}\.)(\s*\1)+', r'\1', v)
        v = re.sub(r'\s{2,}', ' ', v).strip()
        v = rewrite(v, up, icons=False)
        if g != grp: rows.append(('__g', g)); grp = g
        rows.append((e(l), v))
    return rows

# ---------- cross-references ----------
QB = re.compile(r'<div class="qbox"><div class="bt">(.*?)</div><div class="bc">(.*?)</div></div>', re.S)
LEAF = re.compile(r'<li>((?:(?!</?li>).)*)</li>', re.S)
QUESTS = []          # (npc_title, npc_slug, location, quest_title_html, body_html)
fish_q, rod_q, craft_use, mut_rods = {}, {}, {}, {}
for t, s, p in NPCS:
    loc = next((strip(v) for g, l, v in p['ib'] if l in ('Location', 'Locations')), '')
    allx = ''.join(x for _, _, x in p['secs']) + p.get('lead', '')
    for m in QB.finditer(allx):
        title, body = m.group(1), m.group(2)
        QUESTS.append((t, s, loc, title, body))
        for leaf in LEAF.findall(body):
            for tg in re.findall(r'data-w="([^"]*)"', leaf):
                r = resolve(html.unescape(tg))
                if r and r['kind'] == 'fish': fish_q.setdefault(r['n'], []).append((t, s, strip(title), leaf))
    qtext = p.get('lead', '') + ''.join(x for _, h, x in p['secs'] if h in ('Quest', 'Quests', 'Questline', 'Obtainment', 'Rewards'))
    for sent in re.split(r'(?<=[.!?])\s+|</p>|</li>', qtext):
        if not re.search(r'quest|reward', strip(sent), re.I): continue
        for tg in set(re.findall(r'data-w="([^"]*)"', sent)):
            r = resolve(html.unescape(tg))
            if r and r['kind'] == 'rod': rod_q.setdefault(r['n'], set()).add((t, s))
for r in D['rods']:
    p = owns(r['n'])
    if not p: continue
    srcv = next((v for g, l, v in p['ib'] if l == 'Source'), '')
    npcs_src = {(z['n'], z['url'][5:-5]) for z in (resolve(html.unescape(tg)) for tg in re.findall(r'data-w="([^"]*)"', srcv)) if z and z['kind'] == 'npc'}
    if npcs_src: rod_q[r['n']] = npcs_src
    elif r['n'] in rod_q and not re.search(r'quest', strip(p.get('lead', '')) + strip(''.join(x for _, h, x in p['secs'] if h == 'Obtainment')), re.I): rod_q.pop(r['n'])
    for lv, h, x in p['secs']:
        if h == 'Obtainment' and 'rafting' in x:
            for tg in set(re.findall(r'data-w="([^"]*)"', x)):
                z = resolve(html.unescape(tg))
                if z and z['kind'] in ('fish', 'item'): craft_use.setdefault(z['n'], []).append(r)
        if h == 'Ability':
            for tg in set(re.findall(r'data-w="([^"]*)"', x)):
                z = resolve(html.unescape(tg))
                if z and z['kind'] == 'mutation':
                    lines = [strip(lf) for lf in LEAF.findall(x) if f'data-w="{tg}"' in lf]
                    mut_rods.setdefault(z['n'], []).append((r, lines[0] if lines else ''))

# ---------- page shell ----------
NAV = [('fish/', 'Fish'), ('rods/', 'Rods'), ('items/', 'Items'), ('quests/', 'Quests'), ('islands/', 'Islands'), ('npcs/', 'NPCs'), ('bait/', 'Bait'), ('mutations/', 'Mutations'), ('enchants.html', 'Enchants'), ('titles.html', 'Titles'), ('calculator.html', 'Calculator'), ('updates/', 'Updates'), ('wiki/', 'Guides')]
def page(path, title, desc, body, img=None, active='', layout='page'):
    up = '../' * path.count('/')
    body = re.sub(r'\[?\s*<a\b[^>]*fischipedia\.org[^>]*action=edit[^>]*>.*?</a>\s*\]?', '', body, flags=re.S)
    body = re.sub(r'<a\b[^>]*href="[^"]*(?:fischipedia\.org|miraheze\.org|wikitide\.net)[^"]*"[^>]*>(.*?)</a>', r'\1', body, flags=re.S)
    body = collapse_dups(body)
    canon = f"{BASE}/{path}".replace('index.html', '')
    nav = ''.join(f'<a href="{up}{h}"{" class=on" if active == lab else ""}>{lab}</a>' for h, lab in NAV)
    og = f'<meta property="og:image" content="{BASE}/{img}">' if img else ''
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="google-site-verification" content="pzmIZSHB0fdLIS3mPh_BHP6rGdgImC9caaWI65sgPHk">
<title>{e(title)}</title><meta name="description" content="{e(desc[:300])}"><link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Tidebook"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:300])}"><meta property="og:url" content="{e(canon)}">{og}
<meta name="color-scheme" content="light dark"><link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css"></head>
<body data-root="{up}">
<header class="top"><div class="bar"><a class="brand" href="{up}"><img src="{up}assets/favicon.svg" width="30" height="30" alt="">Tidebook</a>
<div class="search"><label for="gq" class="sr">Search</label><input id="gq" type="search" placeholder="Search fish, rods, quests, totems, NPCs…  ( / )" autocomplete="off"><div id="gres" class="gres"></div></div></div>
<nav class="nav">{nav}</nav></header>
<main class="{layout}">{body}</main>
<footer class="foot"><div><b>Tidebook</b> is a fan-made Fisch guide, not affiliated with the Fisch developers or Roblox.</div>
<div>Content and images are from the Fisch Wiki community and its editors, under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="nofollow">CC BY-NC-SA 4.0</a>. Tidebook is shared under the same licence. Synced {e(SNAP)}.</div></footer>
<script src="{up}assets/site.js" defer></script></body></html>'''
    doc = doc.encode('utf-16', 'surrogatepass').decode('utf-16', 'replace').replace('\ufffd', '')
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    open(full, 'w').write(doc)

def wimg(p, size=240):
    u = (p or {}).get('img') or ''
    if not u: return ''
    u = re.sub(r'/(\d+)px-', f'/{size}px-', u)
    return f'<img class="wimg" src="{e(u)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
def ic(path, alt, up, size=36, cls='ic'):
    return f'<img class="{cls}" src="{up}{path}" width="{size}" height="{size}" alt="{e(alt)}" loading="lazy">' if path else ''
def side_box(title, rows, foot=''):
    trs = ''
    for k, v in rows:
        if k == '__g': trs += f'<tr class="g"><th colspan="2">{e(v)}</th></tr>' if v else ''
        elif v not in (None, '', '—'): trs += f'<tr><th>{k}</th><td>{v}</td></tr>'
    return f'<section class="card ib"><h2>{e(title)}</h2><table>{trs}</table>{foot}</section>'
def toc_box(toc):
    return '' if len(toc) < 3 else '<nav class="card toc"><h2>On this page</h2>' + ''.join(f'<a href="#{sid}">{e(h)}</a>' for sid, h in toc) + '</nav>'
def hero(name, icon_html, chips, facts, color=None, crumbs=''):
    fx = ''.join(f'<div><span>{k}</span><b>{v}</b></div>' for k, v in facts if v not in (None, '', '—'))
    return f'''<p class="crumbs">{crumbs}</p><header class="hero"{f' style="--rc:{color}"' if color else ''}><div class="art">{icon_html}</div><div class="hd"><h1>{e(name)}</h1><div class="chips">{chips}</div>{f'<div class="facts">{fx}</div>' if fx else ''}</div></header>'''
def article(hero_html, main, side):
    return f'{hero_html}<div class="cols"><article class="main">{main}</article><aside class="side">{side}</aside></div>'
def rewrite_plain(t):
    out = e(t)
    for nm in sorted({x for x in re.findall(r"[A-Z][\w'.() -]{2,40}", t)}, key=len, reverse=True):
        r = resolve(nm.strip())
        if r and r['kind'] in ('rod', 'npc', 'fish', 'item', 'mutation', 'island') and e(nm.strip()) in out:
            out = out.replace(e(nm.strip()), f'<a href="{r["url"]}">{e(nm.strip())}</a>', 1)
    return out
def quote(txt): return f'<blockquote class="flavor">{txt}</blockquote>' if txt else ''
def src_foot(name): return ''
def chip(t, cls=''): return f'<span class="chip {cls}">{t}</span>'
def mini(items, up, keep=False):
    out = []
    if not keep: items = sorted(items, key=lambda x: (-rank(x.get('r', '')) if isinstance(x, dict) and 'r' in x and isinstance(x.get('r'), str) and x.get('r') in RI else 0, (x['n'] if isinstance(x, dict) else x).lower()))
    for x in items:
        r = resolve(x['n']) if isinstance(x, dict) else resolve(x)
        if not r: continue
        o = r['obj'] if isinstance(r.get('obj'), dict) and 'n' in r['obj'] else {}
        sub = rar(o['r']) if r['kind'] == 'fish' else (f'<span class="dim">Luck {e(o.get("luck"))}</span>' if r['kind'] == 'rod' else f'<span class="dim">{e(o.get("cat", r["kind"].title()))}</span>')
        out.append(f'<li><a href="{up}{r["url"]}">{ic(r["ic"], "", up, 30)}<span>{e(r["n"])}</span></a>{sub}</li>')
    return '<ul class="mini">' + ''.join(out) + '</ul>'
def quest_cards(qs, up):
    return ''.join(f'<div class="qbox"><div class="bt">{rewrite(tt, up)}<span class="qn"><a href="{up}npcs/{s}.html">{e(n)}</a>{" · " + e(loc) if loc else ""}</span></div><div class="bc">{rewrite(b, up)}</div></div>' for n, s, loc, tt, b in qs)
def dedupe_desc(p):
    d = p.get('desc') if p else None
    if not d: return ''
    secs = ''.join(x for _, _, x in p['secs'])
    return '' if strip(d)[:60] in strip(secs) else d

# ---------- fish ----------
for f in D['fish']:
    up = '../'; p = owns(f['n']); rn, rc = rinfo(f['r'])[1], rinfo(f['r'])[2]; a0 = area(f).split(', ')[0]
    v, kg, ck = num(f['v']), num(f['kg']), num(f['ck'])
    chips = rar(f['r']) + (chip('Limited / event') if f['lim'] else '') + ''.join(chip(e(srcname(s))) for s in (f['src'] or '').split(',') if s)
    facts = [('Location', e(f['l'] or '—')), ('Bait', e(f['b']) or 'Any'), ('Avg. value', f'{fmt(v)} C$'), ('Avg. weight', f'{fmt(kg)} kg')]
    conds = ' · '.join(x for x in (f['w'], f['t'], f['s']) if x) or 'Any weather, time and season'
    main = quote(dedupe_desc(p))
    main += f'<p class="lead">{rewrite(p["lead"], up) if p else ""}</p>' if p and p.get('lead') else ''
    main += f'<div class="where"><div><span>Best conditions</span><b>{e(conds)}</b></div><div><span>C$ per kg</span><b>{fmt(ck)}</b></div><div><span>Value</span><b><a href="../calculator.html?fish={e(f["u"])}">Price with mutations →</a></b></div></div>'
    toc = []
    if f['n'] in fish_q:
        main += '<h2 id="quests">Needed for quests</h2><ul class="qneed">' + ''.join(f'<li><b>{e(qt)}</b> <span class="dim">for</span> <a href="../npcs/{s}.html">{e(n)}</a><div>{rewrite(leaf, up)}</div></li>' for n, s, qt, leaf in fish_q[f['n']][:40]) + '</ul>'; toc.append(('quests', 'Needed for quests'))
    if f['n'] in craft_use:
        main += '<h2 id="crafting">Used to craft</h2>' + mini(craft_use[f['n']], up); toc.append(('crafting', 'Used to craft'))
    if p:
        sx, st = sections(p, up); main += sx; toc += st
    side = side_box(f['n'], wiki_ib(p, up) if p else [('Rarity', rar(f['r'])), ('Location', e(f['l']))], src_foot(f['n'])) + toc_box(toc)
    crumbs = f'<a href="../">Home</a> / <a href="./">Fish</a> / {e(f["n"])}'
    page(f"fish/{f['u']}.html", f"{f['n']} – Fisch {rn} fish: location, bait, quests and value | Tidebook", f"{f['n']} is a {rn} fish in Fisch found at {f['l'] or a0}. Bait: {f['b'] or 'any'}. Conditions: {conds}. Avg value {fmt(v)} C$." + (f" Needed for {len(fish_q[f['n']])} quest objectives." if f['n'] in fish_q else ''), article(hero(f['n'], ic(f['ic'], f['n'], up, 96), chips, facts, rc, crumbs), main, side), f['ic'], 'Fish')

# ---------- rods ----------
STATS = [('Luck', 'luck', -100, 400), ('Lure speed', 'lure', -100, 400), ('Resilience', 'res', -100, 400), ('Control', 'ctl', -0.2, 0.7)]
for r in D['rods']:
    up = '../'; p = owns(r['n']); pr = price(r); reg_ = region(r)
    bars = ''.join(f'<div class="sbar"><span>{lab}</span><span class="t"><b style="width:{max(2, min(100, ((num(r[k]) if num(r[k]) not in (None, float("inf"), float("-inf")) else (hi if num(r[k]) == float("inf") else lo)) - lo) / (hi - lo) * 100)):.0f}%"></b></span><span class="v">{e(r[k])}</span></div>' for lab, k, lo, hi in STATS)
    chips = (chip('Obtainable', 'ok') if r['ob'] else chip('Not obtainable', 'no')) + chip(e(reg_))
    facts = [('Luck', e(r['luck'])), ('Lure', e(r['lure'])), ('Max kg', e(r['kg'].replace('infkg', '∞'))), ('Price', f'{pr:,} C$' if pr else '')]
    main = quote(dedupe_desc(p))
    main += f'<p class="lead">{rewrite(p["lead"], up)}</p>' if p and p.get('lead') else ''
    main += f'<div class="bars">{bars}</div>'
    toc = []
    qn = sorted(rod_q.get(r['n'], []))
    if qn:
        qs = [q for q in QUESTS if (q[0], q[1]) in qn]
        main += f'<h2 id="quest">Quest</h2><p>Get this rod from {", ".join(f"<a href=../npcs/{s}.html>{e(n)}</a>" for n, s in qn)}. Every step and the exact fish and mutations needed:</p>' + (quest_cards(qs, up) if qs else ''.join(f'<div class="qbox"><div class="bt">{e(n)}\'s quest<span class="qn"><a href="../npcs/{s}.html">{e(n)}</a></span></div><div class="bc">{rewrite(P[n]["lead"] if n in P else "", up)}</div></div>' for n, s in qn))
        toc.append(('quest', 'Quest'))
    sk = X['skins'].get(r['n'], [])
    if sk:
        gal = ''.join(f'<figure><img src="https://static.wikitide.net/fischwiki/thumb/{e(u)}/160px-{e(u.split("/")[-1])}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.remove()"><figcaption>{e(re.sub(r"^Skin ", "", u.split("/")[-1].rsplit(".", 1)[0].replace("_", " ")))}</figcaption></figure>' for c, u in sorted(sk, key=lambda z: z[1].split('/')[-1]) if '/' in u and not u.startswith('//'))
        main += f'<h2 id="skins-gallery">Skins ({len(sk)})</h2><div class="gal">{gal}</div>'; toc.append(('skins-gallery', 'Skins'))
    mt = [tt for tt in X['titles'] if tt[0] == 'Rod Mastery Titles' and tt[2].startswith(r['n'] + "'")]
    if mt: main += f'<div class="more">Mastery title: <b>{e(mt[0][1])}</b>. See every <a href="../titles.html#rod-mastery-titles">rod mastery title</a>.</div>'
    if p:
        sx, st = sections(p, up, skip=('Skins',) if sk else ()); main += sx; toc += st
    sim = sorted([x for x in D['rods'] if x is not r and x['ob']], key=lambda x: abs((num(x['luck']) or 0) - (num(r['luck']) or 0)))[:8]
    main += '<h2 id="similar">Rods with similar luck</h2>' + mini(sim, up, keep=True); toc.append(('similar', 'Similar rods'))
    side = side_box(r['n'], wiki_ib(p, up) if p else [], src_foot(r['n'])) + toc_box(toc)
    crumbs = f'<a href="../">Home</a> / <a href="./">Rods</a> / {e(r["n"])}'
    page(f"rods/{r['u']}.html", f"{r['n']} – Fisch rod: stats, ability{', quest' if qn else ''} and how to get it | Tidebook", f"{r['n']} in Fisch: luck {r['luck']}, lure {r['lure']}, control {r['ctl']}, resilience {r['res']}, max {r['kg'].replace('infkg', 'unlimited kg')}. How to get it: {r['src']}." + (' Includes the full quest steps.' if qn else ''), article(hero(r['n'], ic(r['ic'], r['n'], up, 96), chips, facts, None, crumbs), main, side), r['ic'], 'Rods')

# ---------- items ----------
items_by = {}
for t in IT['items']: items_by.setdefault(t['cat'], []).append(t)
CAT_ORDER = ['Totems', 'Potions', 'Consumables', 'Quest Items', 'Crafting Ingredients', 'Reusable Items', 'Starter Items', 'Crates', 'Eggs', 'Boats', 'Gliders', 'Equipment', 'Companions', 'Harpoon guns', 'Spears', 'Bobbers', 'Lanterns']
cats = sorted(items_by, key=lambda c: CAT_ORDER.index(c) if c in CAT_ORDER else 99)
for t in IT['items']:
    up = '../'; p = owns(t['n'])
    redir = resolve(alias.get(t['n'].lower(), '')) if not p and t['n'].lower() in alias else None
    rows = [(e(k), e(v)) for k, v in t['f'].items() if v not in ('✓', '✗')]
    chips = chip(e(t['cat'])) + (chip('Limited / unobtainable', 'no') if t['lim'] else '')
    facts = [(e(k), e(v)) for k, v in list(t['f'].items())[:3] if v not in ('✓', '✗') and len(v) < 40]
    main = quote(dedupe_desc(p))
    main += f'<p class="lead">{rewrite(p["lead"], up)}</p>' if p and p.get('lead') else ''
    if not p:
        main += '<div class="kv">' + ''.join(f'<div><span>{k}</span><div>{v}</div></div>' for k, v in rows) + '</div>'
        if redir and redir['url'] != f"items/{t['u']}.html": main += f'<p class="more">Full details are on the <a href="{up}{redir["url"]}">{e(redir["n"])}</a> page.</p>'
    toc = []
    if t['n'] in craft_use: main += '<h2 id="crafting">Used to craft</h2>' + mini(craft_use[t['n']], up); toc.append(('crafting', 'Used to craft'))
    qmention = [q for q in QUESTS if f'data-w="{e(t["n"])}"' in q[4]]
    if qmention: main += '<h2 id="quests">Involved in quests</h2>' + quest_cards(qmention[:12], up); toc.append(('quests', 'Quests'))
    if p: sx, st = sections(p, up); main += sx; toc += st
    same = [x for x in items_by[t['cat']] if x is not t][:12]
    main += f'<h2 id="more">More {e(t["cat"].lower())}</h2>' + mini(same, up)
    side = side_box(t['n'], (wiki_ib(p, up) if p else []) or rows, src_foot(t['n'])) + toc_box(toc)
    crumbs = f'<a href="../">Home</a> / <a href="./">Items</a> / <a href="./#{slugify(t["cat"])}">{e(t["cat"])}</a> / {e(t["n"])}'
    eff = next((v for k, v in t['f'].items() if k.lower().startswith(('effect', 'description'))), '')
    how = next((v for k, v in t['f'].items() if k.lower().startswith(('obtainment', 'cost', 'price', 'source'))), '')
    page(f"items/{t['u']}.html", f"{t['n']} – Fisch {t['cat'].lower().rstrip('s')}: what it does and how to get it | Tidebook", f"{t['n']} ({t['cat']}) in Fisch. {eff} {('How to get it: ' + how) if how else ''}".strip(), article(hero(t['n'], ic(t['ic'], t['n'], up, 96) or wimg(p), chips, facts, None, crumbs), main, side), t['ic'], 'Items')

# ---------- islands ----------
by_area = {}
for f in D['fish']:
    for a in area(f).split(', '): by_area.setdefault(a, []).append(f)
rods_by = {}
for r in D['rods']: rods_by.setdefault(region(r), []).append(r)
for l in D['locs']:
    up = '../'; p = owns(l['n']); g = l.get('g')
    fl = sorted([f for f in by_area.get(l['n'], []) if not f['lim']], key=lambda f: (-rank(f['r']), f['n'])); rl = rods_by.get(l['n'], [])
    npcs_here = [(t, s) for t, s, pp in NPCS if any(l['n'] in strip(v) for g2, lb, v in pp['ib'] if lb in ('Location', 'Locations'))]
    main = f'<p class="lead">{rewrite(p["lead"], up)}</p>' if p and p.get('lead') else ''
    toc = []
    if fl: main += f'<h2 id="fish">Fish ({len(fl)})</h2>' + mini(fl, up); toc.append(('fish', 'Fish'))
    if rl: main += f'<h2 id="rods">Rods ({len(rl)})</h2>' + mini(rl, up); toc.append(('rods', 'Rods'))
    if npcs_here: main += f'<h2 id="npcs">NPCs ({len(npcs_here)})</h2><ul class="mini">' + ''.join(f'<li><a href="../npcs/{s}.html"><span>{e(t)}</span></a></li>' for t, s in npcs_here) + '</ul>'; toc.append(('npcs', 'NPCs'))
    if p: sx, st = sections(p, up, skip=('Full Bestiary',)); main += sx; toc += st
    side = side_box(l['n'], (wiki_ib(p, up) if p else []) + [('Fish', str(len(fl))), ('Rods', str(len(rl)) if rl else '')], src_foot(l['n'])) + toc_box(toc)
    hero_html = f'<p class="crumbs"><a href="../">Home</a> / <a href="./">Islands</a> / {e(l["n"])}</p><header class="banner" style="background-image:url(../{l["ic"]})"><div><h1>{e(l["n"])}</h1><p>{len(fl)} fish{f" · {len(rl)} rods" if rl else ""}{f" · GPS {g[0]}, {g[1]}, {g[2]}" if g else ""}</p></div></header>'
    page(f"islands/{l['u']}.html", f"{l['n']} – Fisch location: fish, rods, NPCs and GPS | Tidebook", f"{l['n']} in Fisch: {len(fl)} fish, {len(rl)} rods, {len(npcs_here)} NPCs" + (f", GPS {g[0]}, {g[1]}, {g[2]}" if g else '') + '.', article(hero_html, main, side), l['ic'], 'Islands')

# ---------- bait ----------
for b in D['bait']:
    up = '../'; p = owns(b['n'])
    chips = chip(e(b['r']))
    facts = [('Pref. luck', e(b['p'])), ('Univ. luck', e(b['u'])), ('Resilience', e(b['res'])), ('Lure', e(b['lure']))]
    fav = sorted([f for f in D['fish'] if b['n'] in (f['b'] or '').split(', ')], key=lambda f: (-rank(f['r']), f['n']))
    main = f'<p class="lead">{rewrite(p["lead"], up)}</p>' if p and p.get('lead') else ''
    main += f'<div class="kv"><div><span>Ability</span><div>{e(b["ab"])}</div></div><div><span>Where to get it</span><div>{e(b["ob"])}</div></div></div>'
    toc = []
    if fav: main += f'<h2 id="fish">Fish that prefer it ({len(fav)})</h2>' + mini(fav, up); toc.append(('fish', 'Fish'))
    if p: sx, st = sections(p, up, skip=('Favoring Fish',)); main += sx; toc += st
    side = side_box(b['n'], wiki_ib(p, up) if p else [], src_foot(b['n'])) + toc_box(toc)
    page(f"bait/{b['u']}.html", f"{b['n']} – Fisch bait: luck, lure and which fish want it | Tidebook", f"{b['n']} bait in Fisch: preferred luck {b['p']}, universal luck {b['u']}, resilience {b['res']}, lure {b['lure']}. Ability: {b['ab']}. {len(fav)} fish prefer it.", article(hero(b['n'], ic(b['ic'], b['n'], up, 96), chips, facts, None, f'<a href="../">Home</a> / <a href="./">Bait</a> / {e(b["n"])}'), main, side), b['ic'], 'Bait')

# ---------- mutations ----------
MUTCOL = {}
for m in D['mut']:
    up = '../'; p = owns(m['n'])
    col = next((re.search(r'#[0-9a-fA-F]{6}', v).group(0) for g, l, v in (p['ib'] if p else []) if l == 'Text' and re.search(r'#[0-9a-fA-F]{6}', v)), None)
    chips = chip(e(m['ty'])) + (chip('Appraisable', 'ok') if m['app'] else '')
    facts = [('Multiplier', f'{m["v"]}×'), ('Source', e(m['src']))]
    main = f'<p class="lead">{rewrite(p["lead"], up)}</p>' if p and p.get('lead') else ''
    toc = []
    if m['n'] in mut_rods:
        def pct(line):
            mm = re.search(r'(\d+(?:\.\d+)?)\s*%', line); return float(mm.group(1)) if mm else -1
        rows = sorted(mut_rods[m['n']], key=lambda x: (-pct(x[1]), x[0]['n']))
        main += f'<h2 id="rods">Rods that give {e(m["n"])} ({len(rows)})</h2><div class="tablewrap"><table class="list"><thead><tr><th></th><th>Rod</th><th class="n">Chance</th><th>What the rod does</th></tr></thead><tbody>' + ''.join(f'<tr><td>{ic(r["ic"], "", up, 32)}</td><td><a href="../rods/{r["u"]}.html">{e(r["n"])}</a></td><td class="n"><b>{(str(pct(line)).rstrip("0").rstrip(".") + "%") if pct(line) >= 0 else "—"}</b></td><td class="small">{e(line)}</td></tr>' for r, line in rows) + '</tbody></table></div>'
        toc.append(('rods', 'Rods'))
    qm = [q for q in QUESTS if f'data-w="{e(m["n"])}"' in q[4]]
    if qm: main += f'<h2 id="quests">Quests that ask for it ({len(qm)})</h2>' + quest_cards(qm[:15], up); toc.append(('quests', 'Quests'))
    if p: sx, st = sections(p, up); main += sx; toc += st
    side = side_box(m['n'], wiki_ib(p, up) if p else [], src_foot(m['n'])) + toc_box(toc)
    art = wimg(p, 160) or f'<span class="mutbig" style="--c:{col or "#64f0d2"}">{m["v"]}×</span>'
    MUTCOL[m['n']] = col
    page(f"mutations/{m['u']}.html", f"{m['n']} mutation – Fisch: {m['v']}× value, how to get it | Tidebook", f"The {m['n']} mutation in Fisch multiplies sell value by {m['v']}×. Type: {m['ty']}. Source: {m['src']}.", article(hero(m['n'], art, chips, facts, col, f'<a href="../">Home</a> / <a href="./">Mutations</a> / {e(m["n"])}'), main, side), None, 'Mutations')

# ---------- NPCs and guides ----------
for t, s, p in NPCS:
    up = '../'; loc = next((v for g, l, v in p['ib'] if l in ('Location', 'Locations')), '')
    mine = [q for q in QUESTS if q[1] == s]
    main = f'<p class="lead">{rewrite(p.get("lead", ""), up)}</p>'
    sx, toc = sections(p, up); main += sx
    side = side_box(t, wiki_ib(p, up), src_foot(t)) + toc_box(toc)
    chips = chip('NPC') + (chip(f'{len(mine)} quest{"s" if len(mine) != 1 else ""}', 'ok') if mine else '')
    page(f"npcs/{s}.html", f"{t} – Fisch NPC{' quests' if mine else ''}: location{', every quest step' if mine else ''} | Tidebook", f"{t} is a Fisch NPC{(' at ' + strip(loc)) if loc else ''}." + (f" {len(mine)} quests with every objective, fish and mutation needed." if mine else '') + ' ' + strip(p.get('lead', ''))[:150], article(hero(t, wimg(p), chips, [('Location', rewrite(loc, up, False))], None, f'<a href="../">Home</a> / <a href="./">NPCs</a> / {e(t)}'), main, side), p.get('img'), 'NPCs')
for t, s, p in WIKIS:
    up = '../'
    main = quote(p.get('desc')) + f'<p class="lead">{rewrite(p.get("lead", ""), up)}</p>'
    sx, toc = sections(p, up); main += sx
    side = (side_box(t, wiki_ib(p, up), src_foot(t)) if p['ib'] else f'<section class="card ib">{src_foot(t)}</section>') + toc_box(toc)
    page(f"wiki/{s}.html", f"{t} – Fisch wiki | Tidebook", f"{t} in Fisch. " + strip(p.get('lead', ''))[:240], article(hero(t, wimg(p), chip('Guide'), [], None, f'<a href="../">Home</a> / <a href="./">Guides</a> / {e(t)}'), main, side), None, 'Guides')

# ---------- list pages ----------
opt = lambda xs: ''.join(f'<option value="{e(x)}">{e(x)}</option>' for x in xs)
islands = sorted({a for f in D['fish'] if not f['lim'] for a in area(f).split(', ')})
baits = sorted({b for f in D['fish'] for b in (f['b'] or '').split(', ') if b})
used_r = sorted({f['r'] for f in D['fish']}, key=lambda k: RI.get(k, 99))
frows = ''.join(f'<tr data-n="{e(f["n"].lower())}" data-r="{e(f["r"])}" data-a="{e(area(f) + ", " + f["l"])}" data-w="{e(f["w"])}" data-t="{e(f["t"])}" data-s="{e(f["s"])}" data-b="{e(f["b"])}" data-lim="{f["lim"]}" data-src="{e(f["src"])}" data-v="{num(f["v"]) or 0}" data-rk="{rank(f["r"])}" data-q="{1 if f["n"] in fish_q else 0}"><td>{ic(f["ic"], "", "../", 32)}</td><td><a href="{f["u"]}.html">{e(f["n"])}</a>{" <span class=qtag title=\"Needed for quests\">Q</span>" if f["n"] in fish_q else ""}</td><td>{rar(f["r"])}</td><td>{e(area(f).split(", ")[0])}</td><td>{e(f["b"]) or "<span class=dim>Any</span>"}</td><td class="cond hm">{e(" · ".join(x for x in (f["w"], f["t"], f["s"]) if x)) or "<span class=dim>Any</span>"}</td><td class="n">{fmt(num(f["v"]))}</td></tr>' for f in sorted(D['fish'], key=lambda f: (-rank(f['r']), f['n'])))
page('fish/index.html', 'All Fisch fish – bestiary with locations, bait, quests and values | Tidebook', f"All {len(D['fish'])} Fisch fish with rarity, location, bait, weather, time, season, value and which quests need them.", f'''<p class="crumbs"><a href="../">Home</a> / Fish</p><h1 class="pt">Fish <span class="count" id="cnt">{len(D['fish'])}</span></h1>
<form class="filters" id="ff" data-list="fishT"><input name="q" type="search" placeholder="Name"><select name="a"><option value="">Any island or area</option>{opt(islands)}</select><select name="r"><option value="">Any rarity</option>{''.join(f'<option value="{e(k)}">{e(rinfo(k)[1])}</option>' for k in used_r)}</select><select name="s"><option value="">Any season</option>{opt(['Spring', 'Summer', 'Autumn', 'Winter'])}</select><select name="w"><option value="">Any weather</option>{opt(['Clear', 'Rain', 'Foggy', 'Windy', 'Stormy'])}</select><select name="t"><option value="">Day or night</option>{opt(['Day', 'Night'])}</select><select name="b"><option value="">Any bait</option>{opt(baits)}</select><label><input type="checkbox" name="quest"> Needed for quests</label><label><input type="checkbox" name="lim"> Event and limited</label><label><input type="checkbox" name="cage"> Crab cage</label><button type="reset">Reset</button></form>
<div class="tablewrap"><table class="list" id="fishT"><thead><tr><th></th><th data-sort="n">Name</th><th data-sort="rk" data-dir="-1">Rarity</th><th>Where</th><th>Bait</th><th class="hm">Conditions</th><th data-sort="v" data-dir="-1" class="n">Avg. C$</th></tr></thead><tbody>{frows}</tbody></table></div>''', None, 'Fish', 'wide')
rrows = ''.join(f'<tr data-n="{e(r["n"].lower())}" data-ob="{r["ob"]}" data-luck="{num(r["luck"]) or 0}" data-lure="{num(r["lure"]) or 0}" data-ctl="{num(r["ctl"]) or 0}" data-res="{num(r["res"]) or 0}" data-kg="{1e30 if num(r["kg"]) == float("inf") else (num(r["kg"]) or 0)}" data-p="{price(r) or 0}" data-how="{"Quest" if r["n"] in rod_q else "Purchasing" if r["src"].startswith("Purchas") else "Crafting" if r["src"].startswith("Crafting") else "Bestiary" if "Bestiary" in r["src"] else "Other"}"><td><input type="checkbox" class="cmp" aria-label="Compare {e(r["n"])}"></td><td>{ic(r["ic"], "", "../", 32)}</td><td><a href="{r["u"]}.html">{e(r["n"])}</a>{" <span class=qtag title=\"Quest rod\">Q</span>" if r["n"] in rod_q else ""}<div class="dim small">{e(region(r))}</div></td><td class="n">{e(r["luck"])}</td><td class="n">{e(r["lure"])}</td><td class="n">{e(r["ctl"])}</td><td class="n">{e(r["res"])}</td><td class="n">{e(r["kg"].replace("infkg", "∞").replace("kg", ""))}</td><td class="n">{fmt(price(r)) if price(r) else "<span class=dim>—</span>"}</td></tr>' for r in sorted(D['rods'], key=lambda r: -(num(r['luck']) or 0)))
page('rods/index.html', 'All Fisch rods – stats, prices, quests and where to get them | Tidebook', f"All {len(D['rods'])} Fisch rods with luck, lure speed, control, resilience, max kg, price and quest steps. Tick up to three to compare.", f'''<p class="crumbs"><a href="../">Home</a> / Rods</p><h1 class="pt">Rods <span class="count" id="cnt">{len(D['rods'])}</span></h1>
<form class="filters" id="rf" data-list="rodT"><input name="q" type="search" placeholder="Name"><select name="how"><option value="">Any source</option>{opt(['Quest', 'Purchasing', 'Crafting', 'Bestiary', 'Other'])}</select><input name="pmax" type="number" min="0" step="1000" placeholder="Max price C$"><label><input type="checkbox" name="ob" checked> Obtainable only</label><button type="reset">Reset</button></form>
<div id="cmpbox" class="cmpbox" hidden></div>
<div class="tablewrap"><table class="list" id="rodT"><thead><tr><th title="Compare">Cmp</th><th></th><th data-sort="n">Rod</th><th data-sort="luck" data-dir="-1" class="n">Luck</th><th data-sort="lure" data-dir="-1" class="n">Lure</th><th data-sort="ctl" data-dir="-1" class="n">Control</th><th data-sort="res" data-dir="-1" class="n">Resil.</th><th data-sort="kg" data-dir="-1" class="n">Max kg</th><th data-sort="p" class="n">Price C$</th></tr></thead><tbody>{rrows}</tbody></table></div>''', None, 'Rods', 'wide')
secs = []
for c in cats:
    xs = sorted(items_by[c], key=lambda t: (t['lim'], t['n'])); keys = []
    for t in xs:
        for k in t['f']:
            if k not in keys and len(keys) < 3 and t['f'][k] not in ('✓', '✗'): keys.append(k)
    rows = ''.join(f'<tr data-n="{e(t["n"].lower() + " " + " ".join(t["f"].values()).lower())}" data-lim="{t["lim"]}"><td>{ic(t["ic"], "", "../", 32)}</td><td><a href="{t["u"]}.html">{e(t["n"])}</a>{" <span class=tag>Limited</span>" if t["lim"] else ""}</td>' + ''.join(f'<td>{e(t["f"].get(k, ""))}</td>' for k in keys) + '</tr>' for t in xs)
    secs.append(f'<section class="cat" id="{slugify(c)}"><h2>{e(c)} <span class="count">{len(xs)}</span></h2><div class="tablewrap"><table class="list"><thead><tr><th></th><th>Name</th>{"".join(f"<th>{e(k)}</th>" for k in keys)}</tr></thead><tbody>{rows}</tbody></table></div></section>')
page('items/index.html', 'All Fisch items – totems, quest items, crafting materials, boats and gear | Tidebook', 'Every Fisch item: totems, potions, quest items, crafting ingredients, crates, boats, gliders, equipment, companions, harpoon guns, spears, bobbers and lanterns.', f'''<p class="crumbs"><a href="../">Home</a> / Items</p><h1 class="pt">Items <span class="count">{len(IT['items'])}</span></h1><div class="pills">{''.join(f'<a href="#{slugify(c)}">{e(c)} <span>{len(items_by[c])}</span></a>' for c in cats)}</div>
<form class="filters" id="itf"><input name="q" type="search" placeholder="Search items, e.g. sundial, keystone, crossbow"><label><input type="checkbox" name="lim"> Limited and unobtainable</label></form>{''.join(secs)}''', None, 'Items', 'wide')
cards = ''.join(f'<a class="isl" href="{l["u"]}.html"><img src="../{l["ic"]}" width="480" height="270" alt="" loading="lazy"><span><b>{e(l["n"])}</b> <span class="dim">{len([f for f in by_area.get(l["n"], []) if not f["lim"]])} fish</span></span></a>' for l in D['locs'])
page('islands/index.html', 'All Fisch islands and locations | Tidebook', 'Every major Fisch location with its fish, rods, NPCs and GPS.', f'<p class="crumbs"><a href="../">Home</a> / Islands</p><h1 class="pt">Islands <span class="count">{len(D["locs"])}</span></h1><div class="isls">{cards}</div>', 'img/l/moosewood.webp', 'Islands', 'wide')
brows = ''.join(f'<tr data-n="{e(b["n"].lower())}" data-p="{num(b["p"]) or 0}" data-u="{num(b["u"]) or 0}" data-res="{num(b["res"]) or 0}" data-lure="{num(b["lure"]) or 0}"><td>{ic(b["ic"], "", "../", 32)}</td><td><a href="{b["u"]}.html">{e(b["n"])}</a><div class="dim small">{e(b["r"])}</div></td><td class="n">{e(b["p"]) or "—"}</td><td class="n">{e(b["u"]) or "—"}</td><td class="n">{e(b["res"]) or "—"}</td><td class="n">{e(b["lure"]) or "—"}</td><td>{e("" if b["ab"] == "None" else b["ab"])}</td><td class="small">{e(b["ob"])}</td></tr>' for b in D['bait'])
page('bait/index.html', 'All Fisch bait – luck, lure speed and resilience | Tidebook', f"All {len(D['bait'])} Fisch baits with preferred and universal luck, resilience, lure speed, abilities and where to get them.", f'''<p class="crumbs"><a href="../">Home</a> / Bait</p><h1 class="pt">Bait <span class="count" id="cnt">{len(D['bait'])}</span></h1><p>Preferred luck only helps fish that like that bait. Universal luck helps everything.</p>
<form class="filters" id="bf" data-list="baitT"><input name="q" type="search" placeholder="Name"></form><div class="tablewrap"><table class="list" id="baitT"><thead><tr><th></th><th data-sort="n">Bait</th><th data-sort="p" data-dir="-1" class="n">Pref. luck</th><th data-sort="u" data-dir="-1" class="n">Univ. luck</th><th data-sort="res" data-dir="-1" class="n">Resil.</th><th data-sort="lure" data-dir="-1" class="n">Lure</th><th>Ability</th><th>Where to get it</th></tr></thead><tbody>{brows}</tbody></table></div>''', None, 'Bait', 'wide')
mrows = ''.join(f'<tr data-n="{e(m["n"].lower())}" data-v="{m["v"] or 0}" data-ty="{e(m["ty"])}"><td><a class="mut" style="--c:{MUTCOL.get(m['n']) or '#8aa'}" href="{m["u"]}.html">{e(m["n"])}</a></td><td>{e(m["ty"])}</td><td class="n"><b>{e(m["v"])}×</b></td><td>{"Yes" if m["app"] else ""}</td><td class="small">{e(m["src"])}</td><td class="n">{len(mut_rods.get(m["n"], [])) or ""}</td></tr>' for m in sorted(D['mut'], key=lambda m: -(m['v'] or 0)))
page('mutations/index.html', 'All Fisch mutations and sell multipliers | Tidebook', f"All {len(D['mut'])} Fisch mutations ranked by multiplier, with how to get them, rods that give them and quests that need them.", f'''<p class="crumbs"><a href="../">Home</a> / Mutations</p><h1 class="pt">Mutations <span class="count" id="cnt">{len(D['mut'])}</span></h1>
<form class="filters" id="mf" data-list="mutT"><input name="q" type="search" placeholder="Name"><select name="ty"><option value="">Any type</option>{opt(sorted({m["ty"] for m in D["mut"]}))}</select></form><div class="tablewrap"><table class="list" id="mutT"><thead><tr><th data-sort="n">Mutation</th><th>Type</th><th data-sort="v" data-dir="-1" class="n">Multiplier</th><th>Appraisable</th><th>Source</th><th class="n">Rods</th></tr></thead><tbody>{mrows}</tbody></table></div>''', None, 'Mutations', 'wide')
eg = {}
for x in D['ench']: eg.setdefault(x['g'], []).append(x)
eb = ''.join(f'<h2 id="{slugify(g)}">{e(g)}</h2><div class="egrid">' + ''.join(f'<div class="card ench"><b>{e(x["n"])}</b><p>{e(x["e"])}</p></div>' for x in xs) + '</div>' for g, xs in eg.items())
ench_page = resolve('Enchanting')
page('enchants.html', 'All Fisch rod enchants and what they do | Tidebook', f"All {len(D['ench'])} Fisch enchants grouped by relic: regular, exalted, cosmic, twisted, sovereign, affixes and more.", f'<p class="crumbs"><a href="./">Home</a> / Enchants</p><h1 class="pt">Enchants <span class="count">{len(D["ench"])}</span></h1><p>How enchanting works, relics and pillars: see the <a href="{ench_page["url"] if ench_page else "wiki/"}">full enchanting guide</a>.</p><div class="pills">' + ''.join(f'<a href="#{slugify(g)}">{e(g)} <span>{len(xs)}</span></a>' for g, xs in eg.items()) + f'</div>{eb}', None, 'Enchants', 'wide')

# quests index
qnpcs = {}
for q in QUESTS: qnpcs.setdefault((q[0], q[1], q[2]), []).append(q)
qcards = ''
for (n, s, loc), qs in sorted(qnpcs.items(), key=lambda x: (x[0][2] or 'zz', x[0][0])):
    rewards = sorted({r for r, v in rod_q.items() if (n, s) in v})
    qcards += f'<section class="card qnpc" data-n="{e((n + " " + loc + " " + " ".join(strip(q[3] + " " + q[4]) for q in qs)).lower())}"><header><h2><a href="../npcs/{s}.html">{e(n)}</a></h2><span class="dim">{e(loc) or "Unknown location"} · {len(qs)} quest{"s" if len(qs) != 1 else ""}</span>{"<div class=rw>Rewards: " + ", ".join(f"<a href=../{resolve(x)['url']}>{ic(resolve(x)['ic'], '', '../', 22, 'li')}{e(x)}</a>" for x in rewards) + "</div>" if rewards else ""}</header><details><summary>Show every step</summary>{quest_cards(qs, "../")}</details><ol class="qlist">{"".join(f"<li>{strip(q[3])}</li>" for q in qs)}</ol></section>'
rod_rows = ''.join(f'<tr><td>{ic(resolve(r)["ic"], "", "../", 28)}</td><td><a href="../{resolve(r)["url"]}">{e(r)}</a></td><td>{", ".join(f"<a href=../npcs/{s}.html>{e(n)}</a>" for n, s in sorted(v))}</td></tr>' for r, v in sorted(rod_q.items()))
page('quests/index.html', 'All Fisch quests – every NPC questline, fish and mutation needed | Tidebook', f"Every Fisch quest from {len(qnpcs)} NPCs: {len(QUESTS)} quests with each objective, the exact fish, mutations and attributes required, and the rods they reward.", f'''<p class="crumbs"><a href="../">Home</a> / Quests</p><h1 class="pt">Quests <span class="count">{len(QUESTS)}</span></h1>
<p>{len(QUESTS)} quests from {len(qnpcs)} NPCs. Open any NPC to see each step, the fish to bring and the mutations they need to have.</p>
<form class="filters" id="qf"><input name="q" type="search" placeholder="Search quests by NPC, place, fish or mutation, e.g. shiny, felina, oakling, keystone"></form>
<h2>Questlines</h2><div class="qgrid">{qcards}</div>
<h2 id="rods">Rods you get from quests ({len(rod_q)})</h2><div class="tablewrap"><table class="list"><thead><tr><th></th><th>Rod</th><th>Quest NPC</th></tr></thead><tbody>{rod_rows}</tbody></table></div>''', None, 'Quests', 'wide')
npc_rows = ''.join(f'<tr data-n="{e(t.lower())}"><td><a href="{s}.html">{e(t)}</a></td><td>{e(strip(next((v for g, l, v in p["ib"] if l == "Location"), "")))}</td><td class="n">{len([q for q in QUESTS if q[1] == s]) or ""}</td></tr>' for t, s, p in sorted(NPCS, key=lambda z: z[0].lower()))
page('npcs/index.html', 'All Fisch NPCs – locations and quests | Tidebook', f'All {len(NPCS)} Fisch NPCs with location, quests and dialogue.', f'<p class="crumbs"><a href="../">Home</a> / NPCs</p><h1 class="pt">NPCs <span class="count" id="cnt">{len(NPCS)}</span></h1><form class="filters" id="nf" data-list="npcT"><input name="q" type="search" placeholder="Name"></form><div class="tablewrap"><table class="list" id="npcT"><thead><tr><th data-sort="n">NPC</th><th>Location</th><th class="n">Quests</th></tr></thead><tbody>{npc_rows}</tbody></table></div>', None, 'NPCs', 'wide')
letters = {}
for t, s, p in WIKIS: letters.setdefault((t[0].upper() if t[0].isalpha() else '#'), []).append((t, s))
page('wiki/index.html', 'Fisch guides and mechanics A–Z | Tidebook', f'{len(WIKIS)} more Fisch pages: mechanics, sub-locations, events, status effects, crafting, enchanting and more.', '<p class="crumbs"><a href="../">Home</a> / Guides</p><h1 class="pt">Guides and everything else</h1><form class="filters" id="wf"><input name="q" type="search" placeholder="Filter pages"></form><div class="az">' + ''.join(f'<section data-l><h2>{L}</h2><ul>' + ''.join(f'<li data-n="{e(t.lower())}"><a href="{s}.html">{e(t)}</a></li>' for t, s in xs) + '</ul></section>' for L, xs in sorted(letters.items())) + '</div>', None, 'Guides', 'wide')

# titles
tg = {}
for tt in X['titles']: tg.setdefault(tt[0], []).append(tt)
tb = ''
for g, xs in tg.items():
    lim = len(xs[0]) > 3
    tb += f'<h2 id="{slugify(g)}">{e(g)} <span class="count">{len(xs)}</span></h2><div class="tablewrap"><table class="list"><thead><tr><th>Title</th>{"<th>Still obtainable</th>" if lim else ""}<th>How to get it</th></tr></thead><tbody>' + ''.join(f'<tr data-n="{e((x[1] + " " + x[-1]).lower())}"><td><span class="ttl">{e(x[1])}</span></td>{f"<td>{e(x[2])}</td>" if lim else ""}<td>{rewrite_plain(x[-1])}</td></tr>' for x in xs) + '</tbody></table></div>'
page('titles.html', 'All Fisch titles and how to get them | Tidebook', f'All {len(X["titles"])} Fisch titles: fish caught, levels, rod mastery, factions, events and secret titles, with how to get each one.', f'<p class="crumbs"><a href="./">Home</a> / Titles</p><h1 class="pt">Titles <span class="count">{len(X["titles"])}</span></h1><div class="pills">' + ''.join(f'<a href="#{slugify(g)}">{e(g)} <span>{len(xs)}</span></a>' for g, xs in tg.items()) + f'</div><form class="filters" id="tf"><input name="q" type="search" placeholder="Search titles or how to get them"></form>{tb}', None, 'Titles', 'wide')

# updates
VERS = sorted([(t, s, p) for t, s, p in WIKIS if re.match(r'^\d+\.\d+(\.\d+)?$', t)], key=lambda z: [int(x) for x in z[0].split('.')], reverse=True)
if VERS:
    rows = ''.join(f'<section class="card upd"><h2><a href="../wiki/{s}.html">Update {e(t)}</a></h2><p class="dim small">{e(next((strip(v) for g, l, v in p["ib"] if "date" in l.lower() or "release" in l.lower()), ""))}</p><p>{e(strip(p.get("lead", ""))[:260])}</p><a href="../wiki/{s}.html">Read the patch notes →</a></section>' for t, s, p in VERS)
    page('updates/index.html', 'Fisch updates and patch notes | Tidebook', f'{len(VERS)} Fisch updates with full patch notes, newest first, from Fischipedia.', f'<p class="crumbs"><a href="../">Home</a> / Updates</p><h1 class="pt">Updates <span class="count">{len(VERS)}</span></h1><p>Every Fisch version Fischipedia has patch notes for, newest first.</p><div class="ugrid">{rows}</div>', None, 'Updates', 'wide')
vh = P.get('Version History')
if vh and not VERS:
    sx, toc = sections(vh, '../')
    page('updates/index.html', 'Fisch updates and version history | Tidebook', 'Every Fisch update and patch from Fischipedia\'s version history, newest first.', article(hero('Fisch updates', wimg(vh), chip('Version history'), [], None, '<a href="../">Home</a> / Updates'), f'<p class="lead">{rewrite(vh.get("lead", ""), "../")}</p>' + sx, toc_box(toc) + f'<section class="card ib">{src_foot("Version History")}</section>'), None, 'Updates')

# calculator
calc_fish = [[f['n'], f['u'], num(f['ck']) or 0, num(f['kg']) or 0] for f in D['fish'] if not f['lim'] and num(f['ck'])]
calc_mut = [[m['n'], m['v'], m['ty']] for m in sorted(D['mut'], key=lambda m: -(m['v'] or 0)) if m['v']]
page('calculator.html', 'Fisch value calculator – fish price with mutations | Tidebook', 'Work out what a Fisch catch sells for: pick a fish, set its weight, add a mutation and attributes like Shiny or Big.', f'''<p class="crumbs"><a href="./">Home</a> / Calculator</p><h1 class="pt">Value calculator</h1><p>Sell value = C$ per kg × weight × mutation × attributes.</p>
<div class="calc"><form id="calc" class="card"><label>Fish<input name="fish" list="fl" placeholder="Start typing a fish"></label><datalist id="fl">{''.join(f'<option value="{e(x[0])}">' for x in calc_fish)}</datalist>
<div class="two"><label>Weight (kg)<input name="kg" type="number" min="0" step="0.1"></label><label>C$ per kg<input name="ck" type="number" min="0" step="0.01"></label></div>
<label>Mutation<select name="mut"><option value="1">None</option>{''.join(f'<option value="{x[1]}">{e(x[0])} ({x[1]}×)</option>' for x in calc_mut if x[2] != 'Attributes')}</select></label>
<fieldset><legend>Attributes</legend>{''.join(f'<label class="chk"><input type="checkbox" name="attr" value="{x[1]}"> {e(x[0])} ({x[1]}×)</label>' for x in calc_mut if x[2] == 'Attributes')}</fieldset></form>
<div class="result card"><div class="dim">Sells for about</div><div id="out" class="big">0 C$</div><ol id="steps"></ol></div></div>
<script id="calcdata" type="application/json">{json.dumps(calc_fish).replace("<", "\\u003c")}</script>''', None, 'Calculator')

# home
def tile(href, label, n, icpath, sub):
    return f'<a class="tile" href="{href}">{ic(icpath, "", "", 44) if icpath else ""}<div><b>{label}</b><span>{sub}</span></div><em>{n}</em></a>'
pick = lambda name: (resolve(name) or {}).get('ic')
tiles = ''.join([tile('fish/', 'Fish', f"{len(D['fish']):,}", pick('Megalodon'), 'Bestiary, bait, conditions'), tile('rods/', 'Rods', len(D['rods']), pick('Steady Rod'), 'Stats, compare, how to get'), tile('quests/', 'Quests', len(QUESTS), pick('Pufferfish'), 'Every step and mutation'), tile('items/#totems', 'Totems', len(items_by.get('Totems', [])), pick('Sundial Totem'), 'Weather, time, events'), tile('items/', 'Items', f"{len(IT['items']):,}", pick('Enchant Relic') or pick('Glider'), 'Quest items, boats, gear'), tile('npcs/', 'NPCs', len(NPCS), None, 'Locations and dialogue'), tile('bait/', 'Bait', len(D['bait']), pick('Truffle Worm'), 'Luck and preferred fish'), tile('mutations/', 'Mutations', len(D['mut']), None, 'Multipliers and sources'), tile('islands/', 'Islands', len(D['locs']), None, 'Fish and NPCs per island'), tile('enchants.html', 'Enchants', len(D['ench']), None, 'Every relic roll'), tile('calculator.html', 'Calculator', '', None, 'What your catch is worth'), tile('wiki/', 'Guides', len(WIKIS), None, 'Mechanics and the rest')])
top_fish = sorted([f for f in D['fish'] if not f['lim'] and num(f['v'])], key=lambda f: -num(f['v']))[:10]
quest_rods = [resolve(r)['obj'] for r in sorted(rod_q, key=lambda r: -(num(resolve(r)['obj']['luck']) or 0))][:10]
page('index.html', 'Tidebook – Fisch wiki: fish, rods, quests, totems and items', f"Fan-made Fisch wiki and database: {len(D['fish']):,} fish, {len(D['rods'])} rods, {len(QUESTS)} quests, {len(IT['items']):,} items and {len(NPCS)} NPCs, built from Fischipedia.", f'''<header class="banner home" style="background-image:url(img/hero.webp)"><div><h1>Tidebook</h1><p>Everything in Fisch on one fast site. {len(D['fish']):,} fish, {len(D['rods'])} rods, {len(QUESTS)} quests and {len(IT['items']):,} items, with the steps, fish and mutations each quest needs.</p></div></header>
<div class="tiles">{tiles}</div>
<div class="three"><section class="card"><h2>Most valuable fish</h2>{mini(top_fish, '', keep=True)}<p><a href="fish/">All fish →</a></p></section>
<section class="card"><h2>Best quest rods</h2>{mini(quest_rods, '', keep=True)}<p><a href="quests/">All quests →</a></p></section>
<section class="card"><h2>Totems</h2>{mini(items_by.get('Totems', [])[:10], '')}<p><a href="items/#totems">All totems →</a></p></section></div>''', 'img/hero.webp', '', 'wide')

# search index, sitemap, misc
idx = [[f['n'], 'Fish', rinfo(f['r'])[1], f"fish/{f['u']}.html", f['ic'] or ''] for f in D['fish']] + [[r['n'], 'Rod', region(r), f"rods/{r['u']}.html", r['ic'] or ''] for r in D['rods']] + [[t['n'], 'Item', t['cat'], f"items/{t['u']}.html", t['ic'] or ''] for t in IT['items']] + [[q[0] + ': ' + strip(q[3]), 'Quest', q[2] or 'Quest', f"npcs/{q[1]}.html", ''] for q in QUESTS] + [[t, 'NPC', strip(next((v for g, l, v in p['ib'] if l in ('Location', 'Locations')), '')) or 'NPC', f'npcs/{s}.html', ''] for t, s, p in NPCS] + [[l['n'], 'Island', 'Location', f"islands/{l['u']}.html", ''] for l in D['locs']] + [[b['n'], 'Bait', b['r'], f"bait/{b['u']}.html", b['ic'] or ''] for b in D['bait']] + [[m['n'], 'Mutation', f"{m['v']}×", f"mutations/{m['u']}.html", ''] for m in D['mut']] + [[x['n'], 'Enchant', x['g'], f"enchants.html#{slugify(x['g'])}", ''] for x in D['ench']] + [[t, 'Guide', 'Page', f'wiki/{s}.html', ''] for t, s, p in WIKIS] + [[x[1], 'Title', x[0].replace(' Titles', ''), f'titles.html#{slugify(x[0])}', ''] for x in X['titles']]
open(os.path.join(OUT, 'assets/search.json'), 'w').write(json.dumps(idx, separators=(',', ':')).encode('utf-16', 'surrogatepass').decode('utf-16', 'replace').replace('\ufffd', ''))
urls = ['', 'fish/', 'rods/', 'items/', 'quests/', 'islands/', 'npcs/', 'bait/', 'mutations/', 'enchants.html', 'titles.html', 'calculator.html', 'updates/', 'wiki/'] + [f"islands/{l['u']}.html" for l in D['locs']] + [f"fish/{f['u']}.html" for f in D['fish']] + [f"rods/{r['u']}.html" for r in D['rods']] + [f"items/{t['u']}.html" for t in IT['items']] + [f"bait/{b['u']}.html" for b in D['bait']] + [f"mutations/{m['u']}.html" for m in D['mut']] + [f'npcs/{s}.html' for t, s, p in NPCS] + [f'wiki/{s}.html' for t, s, p in WIKIS]
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{e(BASE + "/" + u)}</loc><lastmod>{SNAP}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
for old in ('bait.html', 'mutations.html'):
    tgt = old.replace('.html', '/')
    open(os.path.join(OUT, old), 'w').write(f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title><meta http-equiv="refresh" content="0; url={tgt}"><link rel="canonical" href="{BASE}/{tgt}"><a href="{tgt}">Moved here</a>')
page('404.html', 'Page not found | Tidebook', 'This Tidebook page does not exist.', '<h1 class="pt">That one got away</h1><p>This page doesn\'t exist. Try the search above or go <a href="./">home</a>.</p>', None, '')
t404 = open(os.path.join(OUT, '404.html')).read().replace('data-root=""', f'data-root="{BASE}/"')
t404 = re.sub(r'(href|src)="(?!https?:|#|/)([^"]*)"', lambda m: f'{m.group(1)}="{BASE}/{m.group(2)}"', t404)
open(os.path.join(OUT, '404.html'), 'w').write(t404)
print('pages', len(urls), 'quests', len(QUESTS), 'npcs', len(NPCS), 'wiki', len(WIKIS), 'quest rods', len(rod_q), 'fish in quests', len(fish_q))
