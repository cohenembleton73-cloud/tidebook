"""Tidebook static site generator (v2: wiki-style redesign + items).
Inputs in this folder: data.json, items.json, icons.webp, bait.webp, items.webp, locs.webp, hero.webp
Usage: python3 build2.py https://user.github.io/tidebook"""
import json, re, os, shutil, html, sys
from PIL import Image

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, 'dist')
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://example.github.io/tidebook').rstrip('/')
D = json.load(open(os.path.join(SRC, 'data.json')))
IT = json.load(open(os.path.join(SRC, 'items.json')))
IT['items'] = [t for t in IT['items'] if not re.match(r'^-?\d+(\.\d+)?, ', t['n']) and '§' not in t['n'] and len(t['n']) > 2]
M = D['meta']
SNAP = M['fetched'][:10]
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)

RARS = [('trash','Trash','#919191'),('common','Common','#8ebbbf'),('uncommon','Uncommon','#5fd36b'),('unusual','Unusual','#b56fbd'),('rare','Rare','#6a5fc0'),('legendary','Legendary','#e89a3c'),('mythic','Mythic','#ff3e78'),('exotic','Exotic','#ff9f40'),('secret','Secret','#9a9a9a'),('relic','Relic','#2fcf86'),('fragment','Fragment','#ff3f05'),('gemstone','Gemstone','#ac39ff'),('divine-secret','Divine Secret','#7a6bff'),('apex','Apex','#e00000'),('seed','Seed','#7bbf1f'),('event','Event','#4a64d9'),('limited-plus','Limited+','#d9932a')]
RI = {r[0]: i for i, r in enumerate(RARS)}
def rinfo(k): return RARS[RI[k]] if k in RI else (k, (k or 'Unknown').title(), '#8a96a3')
def rar(k): r = rinfo(k); return f'<span class="rar"><i style="background:{r[2]}"></i>{e(r[1])}</span>'
def rank(k): return -1 if k in ('seed', 'event', 'limited-plus') else RI.get(k, -1)

def slugify(s):
    s = s.lower().replace("'", '').replace('&', 'and')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'item'
def assign(items):
    used = set()
    for it in items:
        b = slugify(it['n']); s = b; k = 2
        while s in used: s = f'{b}-{k}'; k += 1
        used.add(s); it['u'] = s
for key in ('fish', 'rods', 'locs'): assign(D[key])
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
SRCN = {'fishing-rod':'Fishing rod','crab-cage':'Crab cage','harpoon-gun':'Harpoon gun','spear':'Spear','fish-barrel':'Fish barrel'}
def srcname(s): return SRCN.get(s, s.replace('-', ' ').capitalize())

# ---------- dirs and images ----------
if os.path.exists(OUT): shutil.rmtree(OUT)
for d in ('fish', 'rods', 'items', 'islands', 'img/i', 'img/b', 'img/t', 'img/l', 'assets'): os.makedirs(os.path.join(OUT, d))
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
locs = Image.open(os.path.join(SRC, 'locs.webp')).convert('RGB'); LW, LH, LC = M['locW'], M['locH'], M['locCols']
for k, l in enumerate(D['locs']):
    locs.crop(((k % LC) * LW, (k // LC) * LH, (k % LC + 1) * LW, (k // LC + 1) * LH)).save(os.path.join(OUT, 'img/l', f"{l['u']}.webp"), 'WEBP', quality=82)
for f in D['fish']: f['ic'] = ICON(f['i'])
for r in D['rods']: r['ic'] = ICON(r['i'])
for b in D['bait']: b['ic'] = BICON(b['i'])
for t in IT['items']: t['ic'] = TICON(t.get('i', -1))

shutil.copy(os.path.join(SRC, 'site.css'), os.path.join(OUT, 'assets/site.css'))
shutil.copy(os.path.join(SRC, 'site.js'), os.path.join(OUT, 'assets/site.js'))

NAV = [('fish/', 'Fish'), ('rods/', 'Rods'), ('items/', 'Items'), ('islands/', 'Islands'), ('bait.html', 'Bait'), ('mutations.html', 'Mutations'), ('enchants.html', 'Enchants'), ('calculator.html', 'Calculator')]
def page(path, title, desc, body, img=None, active='', jsonld=None, wide=False):
    depth = path.count('/'); up = '../' * depth
    canon = f"{BASE}/{path}".replace('index.html', '')
    nav = ''.join(f'<a href="{up}{h}"{" class=on" if active == lab else ""}>{lab}</a>' for h, lab in NAV)
    og = f'<meta property="og:image" content="{BASE}/{img}">' if img else ''
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ''
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Tidebook"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canon)}">{og}
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Rubik:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css">{ld}</head>
<body data-root="{up}">
<header class="top"><div class="bar"><a class="brand" href="{up}"><img src="{up}assets/favicon.svg" width="28" height="28" alt="">Tidebook</a>
<div class="search"><label for="gq" class="sr">Search</label><input id="gq" type="search" placeholder="Search fish, rods, totems, boats…" autocomplete="off"><div id="gres" class="gres"></div></div></div>
<nav class="nav">{nav}</nav></header>
<main class="{'wide' if wide else 'page'}">{body}</main>
<footer class="foot"><p>Tidebook is a fan-made Fisch guide. Not affiliated with the Fisch developers or Roblox.</p>
<p>All game data and images come from <a href="https://fischipedia.org/wiki/Fisch_Wiki">Fischipedia</a> (the official Fisch Wiki) and its editors, used under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. This site uses the same licence. Last synced {e(SNAP)}.</p></footer>
<script src="{up}assets/site.js" defer></script></body></html>'''
    doc = doc.encode('utf-16', 'surrogatepass').decode('utf-16', 'replace').replace('\ufffd', '')
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    open(full, 'w').write(doc)

def ic(path, alt, up, size=36):
    return f'<img class="ic" src="{up}{path}" width="{size}" height="{size}" alt="{e(alt)}" loading="lazy">' if path else f'<span class="ic none" style="width:{size}px;height:{size}px"></span>'
def infobox(title, img_html, rows, foot=''):
    trs = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in rows if v not in (None, '', '—'))
    return f'<aside class="infobox"><h2>{e(title)}</h2><div class="pic">{img_html}</div><table>{trs}</table>{foot}</aside>'
def any_(v): return e(v) if v else '<span class="dim">Any</span>'

loc_by = {l['n']: l for l in D['locs']}
by_area = {}
for f in D['fish']:
    for a in area(f).split(', '): by_area.setdefault(a, []).append(f)
rods_by = {}
for r in D['rods']: rods_by.setdefault(region(r), []).append(r)
def isl_links(names, up):
    return ', '.join(f'<a href="{up}islands/{loc_by[x]["u"]}.html">{e(x)}</a>' if x in loc_by else e(x) for x in names if x)
def mini(items, kind, up):
    out = []
    for x in items:
        href = f'{up}{kind}/{x["u"]}.html'
        sub = rar(x['r']) if kind == 'fish' else (f'<span class="dim">Luck {e(x["luck"])}</span>' if kind == 'rods' else f'<span class="dim">{e(next((v for k, v in x["f"].items() if k.lower() in ("cost", "price")), ""))}</span>')
        out.append(f'<li><a href="{href}">{ic(x["ic"], "", up, 32)}<span>{e(x["n"])}</span></a>{sub}</li>')
    return '<ul class="mini">' + ''.join(out) + '</ul>'

# ---------- fish ----------
for f in D['fish']:
    up = '../'; a0 = area(f).split(', ')[0]; rn = rinfo(f['r'])[1]
    v, kg, ck = num(f['v']), num(f['kg']), num(f['ck'])
    srcs = ', '.join(srcname(s) for s in (f['src'] or '').split(',') if s) or '—'
    art = 'an' if rn[0].lower() in 'aeiou' else 'a'
    lead = f"<b>{e(f['n'])}</b> is {art} {e(rn)} {'event or limited ' if f['lim'] else ''}catch in Fisch" + (f", found at {e(f['l'])}" if f['l'] else '') + '.'
    tips = []
    if f['b']: tips.append(f"Bring <b>{e(f['b'])}</b> bait.")
    conds = [x for x in (f['w'], f['t'], f['s']) if x]
    if conds: tips.append('Best odds in ' + e(' / '.join(conds)) + ' conditions.')
    if not conds and not f['b']: tips.append("It isn't picky about weather, time, season or bait.")
    others = [x for x in by_area.get(a0, []) if x is not f and not x['lim']][:16]
    box = infobox(f['n'], ic(f['ic'], f['n'], up, 120), [('Rarity', rar(f['r'])), ('Location', e(f['l'])), ('Island', isl_links(area(f).split(', '), up)), ('Bait', any_(f['b'])), ('Weather', any_(f['w'])), ('Time', any_(f['t'])), ('Season', any_(f['s'])), ('Caught with', e(srcs)), ('Avg. weight', f'{fmt(kg)} kg'), ('C$ / kg', fmt(ck)), ('Avg. value', f'<b>{fmt(v)} C$</b>')], f'<p class="src"><a href="{e(wiki(f["n"]))}">View on Fischipedia</a></p>')
    body = f'''<p class="crumbs"><a href="../">Home</a> / <a href="./">Fish</a> / {e(f['n'])}</p><div class="article">{box}<h1>{e(f['n'])}</h1><p>{lead}</p><p>{' '.join(tips)}</p>
<p class="dim small">Weather, time, season and bait are the conditions Fischipedia lists as raising the odds. They aren't hard requirements.</p>
<p>At its average weight of {fmt(kg)} kg it sells for about {fmt(v)} C$. Mutations multiply that: <a href="../calculator.html?fish={e(f['u'])}">price it with a mutation</a>.</p>
{f'<h2>Other fish at {e(a0)}</h2>' + mini(others, 'fish', up) if others else ''}</div>'''
    page(f"fish/{f['u']}.html", f"{f['n']} | Fisch {rn} fish location, bait and value – Tidebook", re.sub('<[^>]+>', '', lead + ' ' + ' '.join(tips)) + f" Avg value {fmt(v)} C$.", body, f['ic'], 'Fish')

def fish_rows(up):
    rows = []
    for f in sorted(D['fish'], key=lambda f: (-rank(f['r']), f['n'])):
        rows.append(f'<tr data-n="{e(f["n"].lower())}" data-r="{e(f["r"])}" data-a="{e(area(f) + ", " + f["l"])}" data-w="{e(f["w"])}" data-t="{e(f["t"])}" data-s="{e(f["s"])}" data-b="{e(f["b"])}" data-lim="{f["lim"]}" data-src="{e(f["src"])}" data-v="{num(f["v"]) or 0}" data-kg="{num(f["kg"]) or 0}" data-rk="{rank(f["r"])}"><td>{ic(f["ic"], "", up)}</td><td><a href="{f["u"]}.html">{e(f["n"])}</a></td><td>{rar(f["r"])}</td><td>{e(area(f).split(", ")[0])}</td><td>{any_(f["b"])}</td><td class="cond">{e(" · ".join(x for x in (f["w"], f["t"], f["s"]) if x)) or "<span class=dim>Any</span>"}</td><td class="n">{fmt(num(f["v"]))}</td></tr>')
    return ''.join(rows)
islands = sorted({a for f in D['fish'] if not f['lim'] for a in area(f).split(', ')})
baits = sorted({b for f in D['fish'] for b in (f['b'] or '').split(', ') if b})
used_r = sorted({f['r'] for f in D['fish']}, key=lambda k: RI.get(k, 99))
opt = lambda xs: ''.join(f'<option value="{e(x)}">{e(x)}</option>' for x in xs)
page('fish/index.html', 'All Fisch fish – bestiary with locations, bait and values | Tidebook', f"All {len(D['fish'])} Fisch fish with rarity, location, bait, weather, time, season and average value. Filter by island and conditions.", f'''<p class="crumbs"><a href="../">Home</a> / Fish</p><h1>Fish <span class="count" id="cnt">{len(D['fish'])}</span></h1>
<form class="filters" id="ff" data-list="fishT"><input name="q" type="search" placeholder="Name"><select name="a"><option value="">Any island or area</option>{opt(islands)}</select><select name="r"><option value="">Any rarity</option>{''.join(f'<option value="{e(k)}">{e(rinfo(k)[1])}</option>' for k in used_r)}</select><select name="s"><option value="">Any season</option>{opt(['Spring','Summer','Autumn','Winter'])}</select><select name="w"><option value="">Any weather</option>{opt(['Clear','Rain','Foggy','Windy','Stormy'])}</select><select name="t"><option value="">Day or night</option>{opt(['Day','Night'])}</select><select name="b"><option value="">Any bait</option>{opt(baits)}</select><label><input type="checkbox" name="lim"> Show event and limited fish</label><label><input type="checkbox" name="cage"> Crab cage only</label><button type="reset">Reset</button></form>
<div class="tablewrap"><table class="list" id="fishT"><thead><tr><th></th><th data-sort="n">Name</th><th data-sort="rk" data-dir="-1">Rarity</th><th>Where</th><th>Bait</th><th>Conditions</th><th data-sort="v" data-dir="-1" class="n">Avg. C$</th></tr></thead><tbody>{fish_rows('../')}</tbody></table></div>''', None, 'Fish', wide=True)

# ---------- rods ----------
for r in D['rods']:
    up = '../'; p = price(r); reg = region(r); lv = re.search(r'Level (\d+)', r['src'])
    sim = sorted([x for x in D['rods'] if x is not r and x['ob']], key=lambda x: abs((num(x['luck']) or 0) - (num(r['luck']) or 0)))[:10]
    box = infobox(r['n'], ic(r['ic'], r['n'], up, 120), [('Status', 'Obtainable' if r['ob'] else '<span class="dim">Not obtainable</span>'), ('Lure speed', e(r['lure'])), ('Luck', e(r['luck'])), ('Control', e(r['ctl'])), ('Resilience', e(r['res'])), ('Max kg', e(r['kg'].replace('infkg', 'Unlimited'))), ('Price', f'{p:,} C$' if p else ''), ('Level', lv.group(1) if lv else ''), ('Rod journal', e(r['j']))], f'<p class="src"><a href="{e(wiki(r["n"]))}">View on Fischipedia</a></p>')
    where = f'<a href="../islands/{loc_by[reg]["u"]}.html">{e(reg)}</a>' if reg in loc_by else e(reg)
    lead = f"<b>{e(r['n'])}</b> is a fishing rod in Fisch" + (f" from {where}" if reg and reg != 'Limited' else '') + '.' + (' It can no longer be obtained.' if not r['ob'] else '')
    body = f'''<p class="crumbs"><a href="../">Home</a> / <a href="./">Rods</a> / {e(r['n'])}</p><div class="article">{box}<h1>{e(r['n'])}</h1><p>{lead}</p><h2>How to get it</h2><p>{e(r['src'])}</p>
<h2>Rods with similar luck</h2>{mini(sim, 'rods', up)}</div>'''
    page(f"rods/{r['u']}.html", f"{r['n']} | Fisch rod stats and how to get it – Tidebook", f"{r['n']} in Fisch: luck {r['luck']}, lure {r['lure']}, control {r['ctl']}, resilience {r['res']}, max {r['kg'].replace('infkg','unlimited kg')}. How to get it: {r['src']}.", body, r['ic'], 'Rods')
rrows = ''.join(f'<tr data-n="{e(r["n"].lower())}" data-ob="{r["ob"]}" data-luck="{num(r["luck"]) or 0}" data-lure="{num(r["lure"]) or 0}" data-ctl="{num(r["ctl"]) or 0}" data-res="{num(r["res"]) or 0}" data-kg="{1e30 if num(r["kg"]) == float("inf") else (num(r["kg"]) or 0)}" data-p="{price(r) or 0}" data-how="{"Purchasing" if r["src"].startswith("Purchas") else "Crafting" if r["src"].startswith("Crafting") else "Bestiary" if "Bestiary" in r["src"] else "Other"}"><td><input type="checkbox" class="cmp" aria-label="Compare {e(r["n"])}"></td><td>{ic(r["ic"], "", "../")}</td><td><a href="{r["u"]}.html">{e(r["n"])}</a><div class="dim small">{e(region(r))}</div></td><td class="n">{e(r["luck"])}</td><td class="n">{e(r["lure"])}</td><td class="n">{e(r["ctl"])}</td><td class="n">{e(r["res"])}</td><td class="n">{e(r["kg"].replace("infkg", "∞").replace("kg", ""))}</td><td class="n">{fmt(price(r)) if price(r) else "<span class=dim>—</span>"}</td></tr>' for r in sorted(D['rods'], key=lambda r: -(num(r['luck']) or 0)))
page('rods/index.html', 'All Fisch rods – stats, prices and where to get them | Tidebook', f"All {len(D['rods'])} Fisch rods with luck, lure speed, control, resilience, max kg and price. Tick up to three to compare.", f'''<p class="crumbs"><a href="../">Home</a> / Rods</p><h1>Rods <span class="count" id="cnt">{len(D['rods'])}</span></h1>
<form class="filters" id="rf" data-list="rodT"><input name="q" type="search" placeholder="Name"><select name="how"><option value="">Any source</option>{opt(['Purchasing','Crafting','Bestiary','Other'])}</select><input name="pmax" type="number" min="0" step="1000" placeholder="Max price C$"><label><input type="checkbox" name="ob" checked> Obtainable only</label><button type="reset">Reset</button></form>
<div id="cmpbox" class="cmpbox" hidden></div>
<div class="tablewrap"><table class="list" id="rodT"><thead><tr><th title="Compare">Cmp</th><th></th><th data-sort="n">Rod</th><th data-sort="luck" data-dir="-1" class="n">Luck</th><th data-sort="lure" data-dir="-1" class="n">Lure</th><th data-sort="ctl" data-dir="-1" class="n">Control</th><th data-sort="res" data-dir="-1" class="n">Resil.</th><th data-sort="kg" data-dir="-1" class="n">Max kg</th><th data-sort="p" class="n">Price C$</th></tr></thead><tbody>{rrows}</tbody></table></div>''', None, 'Rods', wide=True)

# ---------- items ----------
CAT_ORDER = ['Totems', 'Consumables', 'Potions', 'Quest Items', 'Crafting Ingredients', 'Reusable Items', 'Starter Items', 'Crates', 'Eggs', 'Boats', 'Gliders', 'Equipment', 'Companions', 'Harpoon guns', 'Spears', 'Bobbers', 'Lanterns']
items_by = {}
for t in IT['items']: items_by.setdefault(t['cat'], []).append(t)
cats = sorted(items_by, key=lambda c: CAT_ORDER.index(c) if c in CAT_ORDER else 99)
def ifield(t, *keys):
    for k in keys:
        for kk, v in t['f'].items():
            if kk.lower().startswith(k): return v
    return ''
for t in IT['items']:
    up = '../'
    rows = [('Type', e(t['cat'])), ('Status', '<span class="dim">Limited or unobtainable</span>' if t['lim'] else '')] + [(e(k), e(v)) for k, v in t['f'].items() if v not in ('✓', '✗')]
    box = infobox(t['n'], ic(t['ic'], t['n'], up, 120), rows, f'<p class="src"><a href="{e(wiki(t["n"]))}">View on Fischipedia</a></p>')
    eff = ifield(t, 'effect', 'description', 'notes', 'use')
    how = ifield(t, 'obtainment', 'cost', 'price', 'source', 'location')
    same = [x for x in items_by[t['cat']] if x is not t][:16]
    lead = f"<b>{e(t['n'])}</b> is {('an' if t['cat'][0].lower() in 'aeiou' else 'a')} {e(t['cat'].lower().rstrip('s') if t['cat'] not in ('Equipment',) else 'equipment item')} in Fisch."
    body = f'''<p class="crumbs"><a href="../">Home</a> / <a href="./">Items</a> / <a href="./#{slugify(t['cat'])}">{e(t['cat'])}</a> / {e(t['n'])}</p><div class="article">{box}<h1>{e(t['n'])}</h1><p>{lead}</p>
{f'<h2>What it does</h2><p>{e(eff)}</p>' if eff else ''}{f'<h2>How to get it</h2><p>{e(how)}</p>' if how else ''}
<h2>More {e(t['cat'].lower())}</h2>{mini(same, 'items', up)}</div>'''
    desc = f"{t['n']} ({t['cat']}) in Fisch." + (f" {eff}" if eff else '') + (f" How to get it: {how}" if how else '')
    page(f"items/{t['u']}.html", f"{t['n']} | Fisch {t['cat'].lower()} – Tidebook", desc[:300], body, t['ic'], 'Items')
secs = []
for c in cats:
    xs = sorted(items_by[c], key=lambda t: (t['lim'], t['n']))
    keys = []
    for t in xs:
        for k in t['f']:
            if k not in keys and len(keys) < 3 and t['f'][k] not in ('✓', '✗'): keys.append(k)
    head = ''.join(f'<th>{e(k)}</th>' for k in keys)
    rows = ''.join(f'<tr data-n="{e(t["n"].lower() + " " + " ".join(t["f"].values()).lower())}" data-lim="{t["lim"]}"><td>{ic(t["ic"], "", "../")}</td><td><a href="{t["u"]}.html">{e(t["n"])}</a>{" <span class=tag>Limited</span>" if t["lim"] else ""}</td>' + ''.join(f'<td>{e(t["f"].get(k, ""))}</td>' for k in keys) + '</tr>' for t in xs)
    secs.append(f'<section class="cat" id="{slugify(c)}" data-cat="{e(c)}"><h2>{e(c)} <span class="count">{len(xs)}</span></h2><div class="tablewrap"><table class="list"><thead><tr><th></th><th>Name</th>{head}</tr></thead><tbody>{rows}</tbody></table></div></section>')
toc = ''.join(f'<a href="#{slugify(c)}">{e(c)} <span class="dim">{len(items_by[c])}</span></a>' for c in cats)
page('items/index.html', 'All Fisch items – totems, quest items, boats, gear and more | Tidebook', f"Every Fisch item from Fischipedia: totems, potions, quest items, crafting ingredients, crates, boats, gliders, equipment, companions, harpoon guns, spears, bobbers and lanterns.", f'''<p class="crumbs"><a href="../">Home</a> / Items</p><h1>Items <span class="count">{len(IT['items'])}</span></h1>
<div class="toc">{toc}</div><form class="filters" id="itf"><input name="q" type="search" placeholder="Search items, e.g. sundial, aurora, crossbow"><label><input type="checkbox" name="lim"> Show limited and unobtainable</label></form>{''.join(secs)}''', None, 'Items', wide=True)

# ---------- islands ----------
cards = []
for l in D['locs']:
    up = '../'
    fl = sorted([f for f in by_area.get(l['n'], []) if not f['lim']], key=lambda f: (-rank(f['r']), f['n']))
    rl = rods_by.get(l['n'], []); g = l.get('g')
    box = infobox(l['n'], f'<img src="../img/l/{l["u"]}.webp" width="480" height="270" alt="{e(l["n"])}">', [('GPS', f'{g[0]}, {g[1]}, {g[2]}' if g else ''), ('Fish', str(len(fl))), ('Rods', str(len(rl)) if rl else '')], f'<p class="src"><a href="{e(wiki(l["n"]))}">View on Fischipedia</a></p>')
    body = f'''<p class="crumbs"><a href="../">Home</a> / <a href="./">Islands</a> / {e(l['n'])}</p><div class="article">{box}<h1>{e(l['n'])}</h1>
<p><b>{e(l['n'])}</b> has {len(fl)} permanent fish{f' and {len(rl)} rods in its rod journal' if rl else ''}.</p>
{f'<h2>Fish</h2>' + mini(fl, 'fish', up) if fl else ''}{f'<h2>Rods</h2>' + mini(rl, 'rods', up) if rl else ''}</div>'''
    page(f"islands/{l['u']}.html", f"{l['n']} | Fisch location: fish, rods and GPS – Tidebook", f"{l['n']} in Fisch: {len(fl)} fish" + (f", {len(rl)} rods" if rl else '') + (f", GPS {g[0]}, {g[1]}, {g[2]}" if g else '') + '.', body, f"img/l/{l['u']}.webp", 'Islands')
    cards.append(f'<a class="isl" href="{l["u"]}.html"><img src="../img/l/{l["u"]}.webp" width="480" height="270" alt="" loading="lazy"><span><b>{e(l["n"])}</b> <span class="dim">{len(fl)} fish</span></span></a>')
page('islands/index.html', 'All Fisch islands and locations | Tidebook', 'Every major Fisch location with its fish, rods and GPS coordinates.', f'<p class="crumbs"><a href="../">Home</a> / Islands</p><h1>Islands <span class="count">{len(D["locs"])}</span></h1><div class="isls">{"".join(cards)}</div>', 'img/l/moosewood.webp', 'Islands', wide=True)

# ---------- bait / mutations / enchants ----------
brows = ''.join(f'<tr data-n="{e(b["n"].lower())}" data-p="{num(b["p"]) or 0}" data-u="{num(b["u"]) or 0}" data-res="{num(b["res"]) or 0}" data-lure="{num(b["lure"]) or 0}"><td>{ic(b["ic"], "", "")}</td><td><b>{e(b["n"])}</b><div class="dim small">{e(b["r"])}</div></td><td class="n">{e(b["p"]) or "—"}</td><td class="n">{e(b["u"]) or "—"}</td><td class="n">{e(b["res"]) or "—"}</td><td class="n">{e(b["lure"]) or "—"}</td><td>{e("" if b["ab"] == "None" else b["ab"])}</td><td class="small">{e(b["ob"])}</td></tr>' for b in D['bait'])
page('bait.html', 'All Fisch bait – luck, lure speed and resilience | Tidebook', f"All {len(D['bait'])} Fisch baits with preferred luck, universal luck, resilience, lure speed, ability and where to get them.", f'''<p class="crumbs"><a href="./">Home</a> / Bait</p><h1>Bait <span class="count">{len(D['bait'])}</span></h1><p>Preferred luck only helps fish that like that bait. Universal luck helps everything.</p>
<form class="filters" id="bf" data-list="baitT"><input name="q" type="search" placeholder="Name"></form><div class="tablewrap"><table class="list" id="baitT"><thead><tr><th></th><th data-sort="n">Bait</th><th data-sort="p" data-dir="-1" class="n">Pref. luck</th><th data-sort="u" data-dir="-1" class="n">Univ. luck</th><th data-sort="res" data-dir="-1" class="n">Resil.</th><th data-sort="lure" data-dir="-1" class="n">Lure</th><th>Ability</th><th>Where to get it</th></tr></thead><tbody>{brows}</tbody></table></div>''', None, 'Bait', wide=True)
mrows = ''.join(f'<tr data-n="{e(m["n"].lower())}" data-v="{m["v"] or 0}" data-ty="{e(m["ty"])}"><td><b>{e(m["n"])}</b></td><td>{e(m["ty"])}</td><td class="n"><b>{e(m["v"])}×</b></td><td>{"Yes" if m["app"] else ""}</td><td class="small">{e(m["src"])}</td></tr>' for m in sorted(D['mut'], key=lambda m: -(m['v'] or 0)))
page('mutations.html', 'All Fisch mutations and sell multipliers | Tidebook', f"All {len(D['mut'])} Fisch mutations ranked by sell multiplier, with type, source and whether they can be appraised.", f'''<p class="crumbs"><a href="./">Home</a> / Mutations</p><h1>Mutations <span class="count">{len(D['mut'])}</span></h1><p>Sell multipliers, highest first. Try one on a fish in the <a href="calculator.html">calculator</a>.</p>
<form class="filters" id="mf" data-list="mutT"><input name="q" type="search" placeholder="Name"><select name="ty"><option value="">Any type</option>{opt(sorted({m["ty"] for m in D["mut"]}))}</select></form><div class="tablewrap"><table class="list" id="mutT"><thead><tr><th data-sort="n">Mutation</th><th>Type</th><th data-sort="v" data-dir="-1" class="n">Multiplier</th><th>Appraisable</th><th>Source</th></tr></thead><tbody>{mrows}</tbody></table></div>''', None, 'Mutations', wide=True)
eg = {}
for x in D['ench']: eg.setdefault(x['g'], []).append(x)
eb = ''.join(f'<h2 id="{slugify(g)}">{e(g)}</h2><table class="list"><tbody>' + ''.join(f'<tr><td class="w"><b>{e(x["n"])}</b></td><td>{e(x["e"])}</td></tr>' for x in xs) + '</tbody></table>' for g, xs in eg.items())
page('enchants.html', 'All Fisch rod enchants and what they do | Tidebook', f"All {len(D['ench'])} Fisch enchants grouped by relic: regular, exalted, cosmic, twisted, sovereign, affixes and more.", f'<p class="crumbs"><a href="./">Home</a> / Enchants</p><h1>Enchants <span class="count">{len(D["ench"])}</span></h1><div class="toc">' + ''.join(f'<a href="#{slugify(g)}">{e(g)} <span class="dim">{len(xs)}</span></a>' for g, xs in eg.items()) + f'</div>{eb}', None, 'Enchants')

# ---------- calculator ----------
calc_fish = [[f['n'], f['u'], num(f['ck']) or 0, num(f['kg']) or 0] for f in D['fish'] if not f['lim'] and num(f['ck'])]
calc_mut = [[m['n'], m['v'], m['ty']] for m in sorted(D['mut'], key=lambda m: -(m['v'] or 0)) if m['v']]
page('calculator.html', 'Fisch value calculator – fish price with mutations | Tidebook', 'Work out what a Fisch catch sells for: pick a fish, set its weight, add a mutation and attributes like Shiny or Big.', f'''<p class="crumbs"><a href="./">Home</a> / Calculator</p><h1>Value calculator</h1><p>Sell value is C$ per kg × weight × mutation × attributes.</p>
<div class="calc"><form id="calc"><label>Fish<input name="fish" list="fl" placeholder="Start typing a fish"></label><datalist id="fl">{''.join(f'<option value="{e(x[0])}">' for x in calc_fish)}</datalist>
<label>Weight (kg)<input name="kg" type="number" min="0" step="0.1"></label><label>C$ per kg<input name="ck" type="number" min="0" step="0.01"></label>
<label>Mutation<select name="mut"><option value="1">None</option>{''.join(f'<option value="{x[1]}">{e(x[0])} ({x[1]}×)</option>' for x in calc_mut if x[2] != 'Attributes')}</select></label>
<fieldset><legend>Attributes</legend>{''.join(f'<label class="chk"><input type="checkbox" name="attr" value="{x[1]}"> {e(x[0])} ({x[1]}×)</label>' for x in calc_mut if x[2] == 'Attributes')}</fieldset></form>
<div class="result"><div class="dim">Sells for about</div><div id="out" class="big">0 C$</div><ol id="steps"></ol></div></div>
<script id="calcdata" type="application/json">{json.dumps(calc_fish).replace("<", "\\u003c")}</script>''', None, 'Calculator')

# ---------- home ----------
def tile(href, label, n, icpath):
    return f'<a class="tile" href="{href}">{ic(icpath, "", "", 48) if icpath else ""}<b>{label}</b><span class="dim">{n}</span></a>'
first = lambda xs: next((x['ic'] for x in xs if x.get('ic')), None)
pick = lambda name, xs: next((x['ic'] for x in xs if x['n'] == name and x.get('ic')), first(xs))
tiles = ''.join([tile('fish/', 'Fish', f"{len(D['fish']):,}", pick('Megalodon', D['fish'])), tile('rods/', 'Rods', len(D['rods']), pick('Steady Rod', D['rods'])), tile('items/#totems', 'Totems', len(items_by.get('Totems', [])), pick('Sundial Totem', IT['items'])), tile('items/#quest-items', 'Quest items', len(items_by.get('Quest Items', [])), first(items_by.get('Quest Items', []))), tile('items/#boats', 'Boats', len(items_by.get('Boats', [])), first(items_by.get('Boats', []))), tile('items/', 'All items', f"{len(IT['items']):,}", first(items_by.get('Potions', []))), tile('bait.html', 'Bait', len(D['bait']), first(D['bait'])), tile('mutations.html', 'Mutations', len(D['mut']), None), tile('enchants.html', 'Enchants', len(D['ench']), None), tile('islands/', 'Islands', len(D['locs']), None), tile('calculator.html', 'Value calculator', '', None)])
top_fish = sorted([f for f in D['fish'] if not f['lim'] and num(f['v'])], key=lambda f: -num(f['v']))[:12]
page('index.html', 'Tidebook – Fisch wiki and database (fish, rods, totems, items)', f"Fan-made Fisch database: {len(D['fish']):,} fish, {len(D['rods'])} rods and {len(IT['items']):,} items like totems, boats and quest items, with locations, bait, stats and a value calculator.", f'''<div class="banner" style="background-image:url(img/hero.webp)"><div><h1>Tidebook</h1><p>Fisch database. Fish, rods, totems, quest items, boats and more, pulled from Fischipedia.</p></div></div>
<div class="tiles">{tiles}</div>
<div class="two"><section><h2>Most valuable fish</h2>{mini(top_fish, 'fish', '')}<p><a href="fish/">All fish →</a></p></section>
<section><h2>Totems</h2>{mini(items_by.get('Totems', [])[:12], 'items', '')}<p><a href="items/#totems">All totems →</a></p></section></div>''', 'img/hero.webp', '')

# ---------- search index + misc ----------
idx = [[f['n'], 'Fish', rinfo(f['r'])[1], f"fish/{f['u']}.html", f['ic'] or ''] for f in D['fish']] + [[r['n'], 'Rod', region(r), f"rods/{r['u']}.html", r['ic'] or ''] for r in D['rods']] + [[t['n'], 'Item', t['cat'], f"items/{t['u']}.html", t['ic'] or ''] for t in IT['items']] + [[l['n'], 'Island', 'Location', f"islands/{l['u']}.html", ''] for l in D['locs']] + [[b['n'], 'Bait', b['r'], 'bait.html', b['ic'] or ''] for b in D['bait']] + [[m['n'], 'Mutation', f"{m['v']}×", 'mutations.html', ''] for m in D['mut']] + [[x['n'], 'Enchant', x['g'], f"enchants.html#{slugify(x['g'])}", ''] for x in D['ench']]
open(os.path.join(OUT, 'assets/search.json'), 'w').write(json.dumps(idx, separators=(',', ':')).encode('utf-8','ignore').decode())
open(os.path.join(OUT, 'assets/favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#13324a"/><path d="M5 17c4-7 12-8 17-3l4-3-1 5 1 5-4-3c-5 6-13 5-17-1z" fill="#f2c14e"/><circle cx="10" cy="16" r="1.6" fill="#13324a"/></svg>')
urls = ['', 'fish/', 'rods/', 'items/', 'islands/', 'bait.html', 'mutations.html', 'enchants.html', 'calculator.html'] + [f"islands/{l['u']}.html" for l in D['locs']] + [f"fish/{f['u']}.html" for f in D['fish']] + [f"rods/{r['u']}.html" for r in D['rods']] + [f"items/{t['u']}.html" for t in IT['items']]
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{e(BASE + "/" + u)}</loc><lastmod>{SNAP}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
page('404.html', 'Page not found | Tidebook', 'This Tidebook page does not exist.', '<h1>That one got away</h1><p>This page doesn\'t exist. Try the search above or go <a href="./">home</a>.</p>', None, '')
t = open(os.path.join(OUT, '404.html')).read().replace('data-root=""', f'data-root="{BASE}/"')
for pre in ('href="assets/', 'src="assets/', 'href="fish/', 'href="rods/', 'href="items/', 'href="islands/', 'href="bait', 'href="mutations', 'href="enchants', 'href="calculator', 'href="./"', 'href=""'):
    t = t.replace(pre, pre.replace('="', f'="{BASE}/', 1))
open(os.path.join(OUT, '404.html'), 'w').write(t)
print('pages', len(urls), 'items', len(IT['items']))
