"""Builds the Tidebook static site from data.json + image sprites into ./dist."""
import json, re, os, shutil, html, sys
from PIL import Image

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, 'dist')
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://example.github.io/tidebook').rstrip('/')

D = json.load(open(os.path.join(SRC, 'data.json')))
M = D['meta']
FETCHED = M['fetched'][:10]
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)

RARS = [('trash','Trash','#919191',None),('common','Common','#8ebbbf',None),('uncommon','Uncommon','#a1ffa9',None),('unusual','Unusual','#c087c6',None),('rare','Rare','#776cb5',None),('legendary','Legendary','#f0b56d',None),('mythic','Mythic','#ff3e78',None),('exotic','Exotic','#ffdf80','linear-gradient(90deg,#ff8080,#ffdf80,#bfff80,#80ff9f,#80ffff,#9f80ff)'),('secret','Secret','#dddddd','linear-gradient(90deg,#828282,#ffffff,#828282)'),('relic','Relic','#78ffb7',None),('fragment','Fragment','#ff3f05',None),('gemstone','Gemstone','#ac39ff',None),('divine-secret','Divine Secret','#b4a0ff','linear-gradient(90deg,#7575ff,#e0bcff,#8a5cff)'),('apex','Apex','#ff0000',None),('seed','Seed','#afff2f',None),('event','Event','#4a64d9',None),('limited-plus','Limited+','#ffb949','linear-gradient(90deg,#4a64d9,#ffb949,#4a64d9)')]
RI = {r[0]: i for i, r in enumerate(RARS)}
def rinfo(k): return RARS[RI[k]] if k in RI else (k, k or 'Unknown', '#a3c9da', None)
def rstyle(k):
    r = rinfo(k); return f"--rc:{r[2]};" + (f"--rb:{r[3]};" if r[3] else '')
def rtag(k): return f'<span class="rtag" style="{rstyle(k)}">{e(rinfo(k)[1])}</span>'

def slugify(s):
    s = s.lower().replace("'", '').replace('&', 'and')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s or 'item'
def assign(items, used=None):
    used = used if used is not None else set()
    for it in items:
        b = slugify(it['n']); s = b; k = 2
        while s in used: s = f'{b}-{k}'; k += 1
        used.add(s); it['u'] = s
for key in ('fish', 'rods', 'locs'): assign(D[key])

def area(f): return f['m'] or (f['l'] or '').split(', ')[0] or 'Unknown'
def num(s):
    t = str(s or '').replace(',', '').replace('kg', '').replace('%', '').replace('C$', '').strip()
    if t.startswith('inf'): return float('inf')
    try: return float(t)
    except ValueError: return None
def fmt2(x):
    if x is None: return '—'
    if x == float('inf'): return 'Unlimited'
    return f"{x:,.2f}".rstrip('0').rstrip('.')
def price(r):
    m = re.search(r'([\d,]+)C\$', r['src']); return int(m.group(1).replace(',', '')) if m else None
def region(r): return re.sub(r'\s*\([\d,]+ XP\)', '', r['j'])
def wiki(n): return 'https://fischipedia.org/wiki/' + n.replace(' ', '_').replace('?', '%3F')
SRCN = {'fishing-rod':'Fishing','crab-cage':'Crab cage','harpoon-gun':'Harpoon','spear':'Spear','fish-barrel':'Fish barrel'}
def srcname(s): return SRCN.get(s, s.replace('-', ' ').capitalize())

# ---------- output dirs + images ----------
if os.path.exists(OUT): shutil.rmtree(OUT)
for d in ('fish', 'rods', 'islands', 'img/i', 'img/b', 'img/l'): os.makedirs(os.path.join(OUT, d))
for f in ('icons.webp', 'bait.webp', 'locs.webp', 'hero.webp'): shutil.copy(os.path.join(SRC, f), os.path.join(OUT, 'img', f))
icons = Image.open(os.path.join(SRC, 'icons.webp')).convert('RGBA'); C = M['iconCell']; IC = M['iconCols']
cut = {}
def icon_file(i):
    if i is None or i < 0: return None
    if i not in cut:
        box = ((i % IC) * C, (i // IC) * C, (i % IC + 1) * C, (i // IC + 1) * C)
        icons.crop(box).save(os.path.join(OUT, 'img/i', f'{i}.webp'), 'WEBP', quality=88)
        cut[i] = f'img/i/{i}.webp'
    return cut[i]
baits = Image.open(os.path.join(SRC, 'bait.webp')).convert('RGBA')
for b in D['bait']:
    i = b['i']
    if i is not None and i >= 0:
        bc = M['baitCols']; baits.crop(((i % bc) * C, (i // bc) * C, (i % bc + 1) * C, (i // bc + 1) * C)).save(os.path.join(OUT, 'img/b', f'{i}.webp'), 'WEBP', quality=88)
locs = Image.open(os.path.join(SRC, 'locs.webp')).convert('RGB'); LW, LH, LC = M['locW'], M['locH'], M['locCols']
for k, l in enumerate(D['locs']):
    locs.crop(((k % LC) * LW, (k // LC) * LH, (k % LC + 1) * LW, (k // LC + 1) * LH)).save(os.path.join(OUT, 'img/l', f"{l['u']}.webp"), 'WEBP', quality=82)

# ---------- shared page shell ----------
CSS = open(os.path.join(SRC, 'page.css')).read()
open(os.path.join(OUT, 'style.css'), 'w').write(CSS)
def page(path, title, desc, body, img=None, depth=1, jsonld=None):
    up = '../' * depth
    canon = f"{BASE}/{path}".replace('/index.html', '/')
    og = f'<meta property="og:image" content="{BASE}/{img}">' if img else ''
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ''
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Tidebook"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canon)}">{og}
<link rel="icon" href="{up}img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css">{ld}</head>
<body><nav class="nav"><div class="wrap"><a class="logo" href="{up}index.html"><img src="{up}img/favicon.svg" width="32" height="32" alt="">Tidebook</a><form class="nsearch" action="{up}index.html" role="search"><label for="sq" class="sr">Search Tidebook</label><input id="sq" name="q" type="search" placeholder="Search fish, rods, bait…"></form><div class="links"><a href="{up}index.html#bestiary">Bestiary</a><a href="{up}index.html#rods">Rods</a><a href="{up}islands/index.html">Islands</a><a href="{up}bait.html">Bait</a><a href="{up}mutations.html">Mutations</a><a href="{up}enchants.html">Enchants</a></div></div></nav>
<main class="band"><div class="wrap">{body}</div></main>
<footer class="band"><div class="wrap"><p><b>Tidebook</b> is an unofficial, non-commercial fan guide to Fisch on Roblox. It is not affiliated with the game's developers or Roblox.</p><p>Data and images are from <a href="https://fischipedia.org/wiki/Fisch_Wiki">Fischipedia, the official Fisch Wiki</a>, and its contributors, used under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. Tidebook's pages are shared under the same licence. Snapshot taken {e(FETCHED)}; the live game may have changed.</p></div></footer></body></html>'''
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(doc)

def img(path, size, alt, up='../'):
    return f'<img src="{up}{path}" width="{size}" height="{size}" alt="{e(alt)}" loading="lazy">' if path else f'<span class="noimg" style="width:{size}px;height:{size}px"></span>'
def cond(v): return e(v) if v else '<span class="muted">Any</span>'

fish_live = [f for f in D['fish'] if not f['lim']]
by_area = {}
for f in D['fish']:
    for a in area(f).split(', '): by_area.setdefault(a, []).append(f)
rods_by_region = {}
for r in D['rods']: rods_by_region.setdefault(region(r), []).append(r)
loc_by_name = {l['n']: l for l in D['locs']}

def mini_grid(items, kind, up='../'):
    out = []
    for x in items:
        if kind == 'fish':
            out.append(f'<a class="mcard" style="{rstyle(x["r"])}" href="{up}fish/{x["u"]}.html">{img(icon_file(x["i"]), 56, x["n"], up)}<b>{e(x["n"])}</b>{rtag(x["r"])}</a>')
        else:
            out.append(f'<a class="mcard" href="{up}rods/{x["u"]}.html">{img(icon_file(x["i"]), 56, x["n"], up)}<b>{e(x["n"])}</b><small>Luck {e(x["luck"])}</small></a>')
    return '<div class="mgrid">' + ''.join(out) + '</div>'

# ---------- fish pages ----------
for f in D['fish']:
    a = area(f).split(', ')[0]
    ic = icon_file(f['i'])
    rn = rinfo(f['r'])[1]
    where = e(f['l'] or '—') + (f'<br><span class="muted">{e(f["m"])}</span>' if f['m'] and f['m'] != f['l'] else '')
    al = ', '.join(f'<a href="../islands/{loc_by_name[x]["u"]}.html">{e(x)}</a>' for x in area(f).split(', ') if x in loc_by_name)
    v, kg, ck = num(f['v']), num(f['kg']), num(f['ck'])
    srcs = ', '.join(srcname(s) for s in (f['src'] or '').split(',') if s) or '—'
    others = [x for x in by_area.get(a, []) if x is not f and not x['lim']][:12]
    desc = f"{f['n']} is {'an' if rn[0].lower() in 'aeiou' else 'a'} {rn} fish in Fisch" + (f" found at {f['l']}" if f['l'] else '') + (f", best with {f['b']} bait" if f['b'] else '') + (f". Average value {fmt2(v)} C$ at {fmt2(kg)} kg." if v else '.')
    body = f'''<p class="crumb"><a href="../index.html">Tidebook</a> › <a href="../index.html#bestiary">Bestiary</a> › {e(f['n'])}</p>
<article class="hero2" style="{rstyle(f['r'])}"><div class="big">{img(ic, 128, f['n'] + ' icon')}</div><div><h1>{e(f['n'])}</h1><p class="tags">{rtag(f['r'])}{' <span class="muted">Limited or event fish</span>' if f['lim'] else ''}</p>
<p class="lead">{e(desc)}</p></div></article>
<div class="cols"><section class="box"><h2>Where and when</h2><dl><dt>Location</dt><dd>{where}</dd>{f'<dt>Island</dt><dd>{al}</dd>' if al else ''}<dt>Weather</dt><dd>{cond(f['w'])}</dd><dt>Time</dt><dd>{cond(f['t'])}</dd><dt>Season</dt><dd>{cond(f['s'])}</dd><dt>Bait</dt><dd>{cond(f['b'])}</dd><dt>Caught by</dt><dd>{e(srcs)}</dd></dl><p class="note">Weather, time, season and bait are preferences that raise the odds, not hard requirements.</p></section>
<section class="box"><h2>Value</h2><dl><dt>Average weight</dt><dd>{fmt2(kg)} kg</dd><dt>C$ per kg</dt><dd>{fmt2(ck)}</dd><dt>Average value</dt><dd><b class="val">{fmt2(v)} C$</b></dd></dl><p><a class="btn" href="../index.html?calc={e(f['u'])}#mutations">Price it with mutations</a></p><p class="note">Source: <a href="{e(wiki(f['n']))}">{e(f['n'])} on Fischipedia</a></p></section></div>
{f'<h2 class="sub">More fish at {e(a)}</h2>' + mini_grid(others, 'fish') if others else ''}'''
    ld = {"@context": "https://schema.org", "@type": "Thing", "name": f['n'], "description": desc, "url": f"{BASE}/fish/{f['u']}.html"}
    if ic: ld["image"] = f"{BASE}/{ic}"
    page(f"fish/{f['u']}.html", f"{f['n']} – Fisch {rn} fish: location, bait and value | Tidebook", desc, body, ic, 1, ld)

# ---------- rod pages ----------
for r in D['rods']:
    ic = icon_file(r['i']); p = price(r); reg = region(r)
    lv = re.search(r'Level (\d+)', r['src'])
    desc = f"{r['n']} is a Fisch fishing rod" + (f" from {reg}" if reg and reg != 'Limited' else '') + f". Luck {r['luck']}, lure speed {r['lure']}, control {r['ctl']}, resilience {r['res']}, max {r['kg'].replace('infkg','unlimited kg')}." + (f" Costs {p:,} C$." if p else '') + ('' if r['ob'] else ' No longer obtainable.')
    sim = sorted([x for x in D['rods'] if x is not r and x['ob']], key=lambda x: abs((num(x['luck']) or 0) - (num(r['luck']) or 0)))[:8]
    loc = loc_by_name.get(reg)
    stats = ''.join(f'<div class="sbar"><span>{lab}</span><span class="t"><b style="width:{w}%"></b></span><span class="v">{e(val)}</span></div>' for lab, val, w in [
        ('Luck', r['luck'], max(0, min(100, ((num(r['luck']) or 0) + 100) / 500 * 100))),
        ('Lure speed', r['lure'], max(0, min(100, ((num(r['lure']) or 0) + 100) / 500 * 100)) if num(r['lure']) not in (None, float('inf')) else (100 if num(r['lure']) == float('inf') else 0)),
        ('Control', r['ctl'], max(0, min(100, ((num(r['ctl']) or 0) + 0.2) / 0.9 * 100))),
        ('Resilience', r['res'], max(0, min(100, ((num(r['res']) or 0) + 100) / 500 * 100)) if num(r['res']) not in (None, float('inf'), float('-inf')) else (100 if num(r['res']) == float('inf') else 0)),
    ])
    body = f'''<p class="crumb"><a href="../index.html">Tidebook</a> › <a href="../index.html#rods">Rods</a> › {e(r['n'])}</p>
<article class="hero2"><div class="big">{img(ic, 128, r['n'] + ' icon')}</div><div><h1>{e(r['n'])}</h1><p class="tags"><span class="rtag" style="--rc:{'#64f0d2' if r['ob'] else '#ff6b57'}">{'Obtainable' if r['ob'] else 'Not obtainable'}</span></p><p class="lead">{e(desc)}</p></div></article>
<div class="cols"><section class="box"><h2>Stats</h2>{stats}<dl style="margin-top:14px"><dt>Max kg</dt><dd>{e(r['kg'].replace('infkg','Unlimited'))}</dd></dl></section>
<section class="box"><h2>How to get it</h2><dl><dt>Method</dt><dd>{e(r['src'])}</dd>{f'<dt>Price</dt><dd><b class="val">{p:,} C$</b></dd>' if p else ''}{f'<dt>Level needed</dt><dd>{lv.group(1)}</dd>' if lv else ''}<dt>Rod journal</dt><dd>{e(r['j'])}</dd>{f'<dt>Island</dt><dd><a href="../islands/{loc["u"]}.html">{e(reg)}</a></dd>' if loc else ''}</dl><p class="note">Source: <a href="{e(wiki(r['n']))}">{e(r['n'])} on Fischipedia</a></p></section></div>
<h2 class="sub">Rods with similar luck</h2>{mini_grid(sim, 'rod')}'''
    page(f"rods/{r['u']}.html", f"{r['n']} – Fisch rod stats and how to get it | Tidebook", desc, body, ic, 1)

# ---------- island pages ----------
cards = []
for l in D['locs']:
    fl = sorted([f for f in by_area.get(l['n'], []) if not f['lim']], key=lambda f: -RI.get(f['r'], -1))
    rl = rods_by_region.get(l['n'], [])
    g = l.get('g')
    desc = f"{l['n']} in Fisch: {len(fl)} fish" + (f" and {len(rl)} rods" if rl else '') + (f". GPS {g[0]}, {g[1]}, {g[2]}." if g else '.')
    body = f'''<p class="crumb"><a href="../index.html">Tidebook</a> › <a href="index.html">Islands</a> › {e(l['n'])}</p>
<article class="isle"><img src="../img/l/{l['u']}.webp" width="480" height="270" alt="{e(l['n'])} screenshot"><div><h1>{e(l['n'])}</h1><p class="lead">{e(desc)}</p><p class="note">Source: <a href="{e(wiki(l['n']))}">{e(l['n'])} on Fischipedia</a></p></div></article>
{f'<h2 class="sub">Fish ({len(fl)})</h2>' + mini_grid(fl, 'fish') if fl else '<p class="muted">Fischipedia lists no permanent fish directly under this location.</p>'}
{f'<h2 class="sub">Rods from here ({len(rl)})</h2>' + mini_grid(rl, 'rod') if rl else ''}'''
    page(f"islands/{l['u']}.html", f"{l['n']} – Fisch island: fish, rods and GPS | Tidebook", desc, body, f"img/l/{l['u']}.webp", 1)
    cards.append(f'<a class="icard" href="{l["u"]}.html"><img src="../img/l/{l["u"]}.webp" width="480" height="270" alt="" loading="lazy"><b>{e(l["n"])}</b><small>{len(fl)} fish{f" · {len(rl)} rods" if rl else ""}</small></a>')
page('islands/index.html', 'All Fisch islands and locations | Tidebook', 'Every major Fisch location with its fish, rods and GPS coordinates.', '<p class="crumb"><a href="../index.html">Tidebook</a> › Islands</p><h1>Islands</h1><p class="lead">The 30 major locations Fischipedia lists.</p><div class="igrid">' + ''.join(cards) + '</div>', 'img/l/moosewood.webp', 1)

# ---------- bait / mutations / enchants pages ----------
rows = ''.join(f'<tr><td><span class="nm">{img(f"img/b/{b["i"]}.webp" if b["i"] is not None and b["i"] >= 0 else None, 36, b["n"], "")}{e(b["n"])}</span></td><td>{e(b["r"])}</td><td class="n">{e(b["p"])}</td><td class="n">{e(b["u"])}</td><td class="n">{e(b["res"])}</td><td class="n">{e(b["lure"])}</td><td>{e("—" if b["ab"] == "None" else b["ab"])}</td><td class="muted">{e(b["ob"])}</td></tr>' for b in D['bait'])
page('bait.html', 'All Fisch bait: luck, lure and resilience stats | Tidebook', f"All {len(D['bait'])} Fisch baits with preferred luck, universal luck, resilience, lure speed, abilities and where to get them.", f'<p class="crumb"><a href="index.html">Tidebook</a> › Bait</p><h1>Bait</h1><p class="lead">Preferred luck helps only the fish that favour that bait; universal luck helps every catch.</p><div class="scroll"><table><thead><tr><th>Bait</th><th>Rarity</th><th class="n">Pref. luck</th><th class="n">Univ. luck</th><th class="n">Resil.</th><th class="n">Lure</th><th>Ability</th><th>Where to get</th></tr></thead><tbody>{rows}</tbody></table></div>', 'img/b/0.webp', 0)
mrows = ''.join(f'<tr><td><b>{e(m["n"])}</b></td><td>{e(m["ty"])}</td><td class="n"><b>{e(m["v"])}×</b></td><td>{"Yes" if m["app"] else "No"}</td><td class="muted">{e(m["src"])}</td></tr>' for m in sorted(D['mut'], key=lambda m: -(m['v'] or 0)))
page('mutations.html', 'All Fisch mutations and value multipliers | Tidebook', f"All {len(D['mut'])} Fisch mutations ranked by sell multiplier, with type, source and whether they can be appraised.", f'<p class="crumb"><a href="index.html">Tidebook</a> › Mutations</p><h1>Mutations</h1><p class="lead">Sell-price multipliers from highest to lowest. Try them on a fish in the <a href="index.html#mutations">value calculator</a>.</p><div class="scroll"><table><thead><tr><th>Mutation</th><th>Type</th><th class="n">Multiplier</th><th>Appraisable</th><th>Source</th></tr></thead><tbody>{mrows}</tbody></table></div>', None, 0)
eg = {}
for x in D['ench']: eg.setdefault(x['g'], []).append(x)
eb = ''.join(f'<h2 class="sub" id="{slugify(g)}">{e(g)} ({len(xs)})</h2><div class="egrid">' + ''.join(f'<div class="ench"><b>{e(x["n"])}</b><p>{e(x["e"])}</p></div>' for x in xs) + '</div>' for g, xs in eg.items())
page('enchants.html', 'All Fisch rod enchants and what they do | Tidebook', f"All {len(D['ench'])} Fisch enchants grouped by relic: regular, exalted, cosmic, twisted, sovereign, affixes and more.", f'<p class="crumb"><a href="index.html">Tidebook</a> › Enchants</p><h1>Enchants</h1><p class="lead">Grouped by the relic or system that rolls them.</p>{eb}', None, 0)

# ---------- home app ----------
app = open(os.path.join(SRC, 'app.html')).read()
for f in D['fish']: f['ic'] = None
small = {**D}
small['fish'] = [{k: v for k, v in f.items() if k != 'ic'} for f in D['fish']]
json.dump(small, open(os.path.join(OUT, 'data.json'), 'w'), separators=(',', ':'))
links = '<ul class="seo">' + ''.join(f'<li><a href="fish/{f["u"]}.html">{e(f["n"])}</a></li>' for f in fish_live) + ''.join(f'<li><a href="rods/{r["u"]}.html">{e(r["n"])}</a></li>' for r in D['rods']) + '</ul>'
app = app.replace('<!--SEO_LINKS-->', links).replace('__BASE__', BASE).replace('__FETCHED__', FETCHED).replace('__NFISH__', f"{len(D['fish']):,}").replace('__NRODS__', str(len(D['rods'])))
open(os.path.join(OUT, 'index.html'), 'w').write(app)

# ---------- misc ----------
open(os.path.join(OUT, 'img/favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 34"><circle cx="17" cy="17" r="16" fill="#64f0d2"/><path d="M6 18c5-8 14-9 19-3l4-3-1 6 1 6-4-3c-5 6-14 5-19-3z" fill="#06192a"/><circle cx="11" cy="17" r="1.8" fill="#64f0d2"/></svg>')
urls = ['', 'bait.html', 'mutations.html', 'enchants.html', 'islands/'] + [f"islands/{l['u']}.html" for l in D['locs']] + [f"fish/{f['u']}.html" for f in D['fish']] + [f"rods/{r['u']}.html" for r in D['rods']]
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{e(BASE + "/" + u)}</loc><lastmod>{FETCHED}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
page('404.html', 'Page not found | Tidebook', 'This Tidebook page does not exist.', '<h1>That fish got away</h1><p class="lead">This page does not exist. Try the <a href="./">bestiary</a> or the search above.</p>', None, 0)
p404=os.path.join(OUT,'404.html');t=open(p404).read()
for pre in ('index.html','islands/','bait.html','mutations.html','enchants.html','style.css','img/'):
    t=t.replace(f'href="{pre}',f'href="{BASE}/{pre}').replace(f'src="{pre}',f'src="{BASE}/{pre}').replace(f'action="{pre}',f'action="{BASE}/{pre}')
open(p404,'w').write(t)
print('pages:', len(urls), 'icons cut:', len(cut))
