"""Adds Stages, Island Map, Update 2.14 (Fischmas 3) and mobile CSS to the built Tidebook site. Run from repo root: python3 _source/extend.py"""
import re,glob,json,html,math,os
R=lambda p:open(p,encoding='utf-8',errors='replace').read()
def W(p,s): open(p,'w',encoding='utf-8').write(s)
BASE='https://cohenembleton73-cloud.github.io/tidebook'
home=R('index.html'); HEAD=home[:home.find('<main')]; FOOT=home[home.find('</main>')+7:]
def page(path,title,desc,body):
    d=path.count('/'); pre='../'*d
    h=HEAD
    if pre: h=re.sub(r'(href|src|data-root)="(?!https?:|#|/)([^"]*)"',lambda m:f'{m.group(1)}="{pre+m.group(2) if m.group(1)!="data-root" else pre}"',h)
    h=re.sub(r'<title>.*?</title>',f'<title>{html.escape(title)}</title>',h)
    h=re.sub(r'(<meta name="description" content=")[^"]*',r'\1'+html.escape(desc,quote=True),h)
    h=re.sub(r'(<link rel="canonical" href=")[^"]*',r'\1'+f'{BASE}/{path}',h)
    h=re.sub(r'(<meta property="og:(?:title|description|url)" content=")[^"]*',lambda m:m.group(1)+(html.escape(title) if 'title' in m.group(0) else html.escape(desc,quote=True) if 'description' in m.group(0) else f'{BASE}/{path}'),h)
    f=re.sub(r'src="assets/',f'src="{pre}assets/',FOOT)
    W(path,h+body+f)
# ---------- STAGES ----------
rows=[]
for m in re.finditer(r'<tr data-n="([^"]*)"([^>]*)>(.*?)</tr>',R('rods/index.html'),re.S):
    a=dict(re.findall(r'data-(\w+)="([^"]*)"',m.group(2))); href=re.search(r'href="([^"]+\.html)"',m.group(3)).group(1)
    s=R('rods/'+href); name=html.unescape(re.search(r'<h1>(.*?)</h1>',s).group(1))
    ic=re.search(r'class="ic" src="\.\./([^"]+)"',s); ic=ic.group(1) if ic else ''
    ab=re.search(r'id="ability">(.*?)(?=<h2 id=|$)',s,re.S); abt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',ab.group(1))) if ab else ''
    muts=[(float(c),n.strip(),float(x)) for c,n,x in re.findall(r'(\d+(?:\.\d+)?)%\s*chance for\s+(.+?)\s*\((\d+(?:\.\d+)?)\s*[×x]\)',abt)]
    mv=sum(c/100*(x-1) for c,n,x in muts)
    wt=sum(float(v) for v in re.findall(r'\+(\d+(?:\.\d+)?)%\s*Fish Weight',abt)); xp=sum(float(v) for v in re.findall(r'\+(\d+(?:\.\d+)?)%\s*(?:XP|Fish XP)',abt))
    ps=sum(float(v) for v in re.findall(r'\+(\d+(?:\.\d+)?)%\s*Progress Speed',abt))
    npass=len(re.findall(r'Passives|Conditional Effects|Boosts',abt))
    steps=s.count('<li>',s.find('id="quest"'),s.find('id="skins-gallery"') if 'id="skins-gallery"' in s else len(s)) if 'id="quest"' in s else 0
    rows.append(dict(n=name,h=href,ic=ic,ob=a['ob']=='1',lure=float(a['lure'] or 0),ctl=float(a['ctl'] or 0),res=float(a['res'] or 0),kg=float(a['kg'] or 0),p=float(a['p'] or 0),how=a['how'],muts=muts,mv=mv,wt=wt,xp=xp,ps=ps,npass=npass,steps=steps,ab=bool(abt and 'None' not in abt[:40])))
cl=lambda v,lo,hi:max(0,min(1,(v-lo)/(hi-lo)))
for r in rows:
    kg=math.log10(max(r['kg'],10))
    stat=.30*cl(r['lure'],-10,120)+.25*cl(r['ctl'],0,.3)+.25*cl(r['res'],0,70)+.20*cl(kg,2,6)
    mut=cl(r['mv'],0,3)
    abil=.4*cl(r['wt'],0,150)+.25*cl(r['ps'],0,40)+.2*cl(r['xp'],0,100)+.15*cl(r['npass'],0,4)
    dif={'Quest':.45+.55*cl(r['steps'],0,30),'Purchasing':cl(math.log10(r['p']+1),3,7),'Crafting':.6,'Bestiary':.7,'Other':.5}.get(r['how'],.5)
    r['dif']=dif; r['score']=100*(.40*stat+.25*mut+.20*abil+.15*dif)
rows.sort(key=lambda r:r['score'])
N=len(rows); NS=7
for i,r in enumerate(rows): r['stage']=min(NS,1+i*NS//N)
dl=lambda d:'Easy' if d<.3 else 'Medium' if d<.55 else 'Hard' if d<.8 else 'Grind'
def card(r):
    fx=[f"{m[0]:g}% {m[1]} ({m[2]:g}×)" for m in r['muts'][:3]]
    if r['wt']: fx.append(f"+{r['wt']:g}% weight")
    if r['ps']: fx.append(f"+{r['ps']:g}% progress")
    kgs='Infinite' if r['kg']>=1e9 else f"{r['kg']:,.0f}kg"
    return (f'<a class="scard{"" if r["ob"] else " gone"}" href="rods/{r["h"]}" data-ob="{int(r["ob"])}"><img class="ic" src="{r["ic"]}" width="36" height="36" alt="" loading="lazy"><div><b>{html.escape(r["n"])}</b>'
      f'<span class="dim small">Lure {r["lure"]:g}% · Ctl {r["ctl"]:g} · Res {r["res"]:g}% · {kgs}</span>'
      f'<span class="dim small">{html.escape("; ".join(fx)) or "No ability"}</span></div><em class="dtag d{dl(r["dif"])}">{dl(r["dif"])}</em></a>')
names=['Starter','Beginner','Early game','Mid game','Late game','End game','Top tier']
body='<main class="wide"><p class="crumbs"><a href="./">Home</a> / Rod Stages</p><h1 class="pt">Rod Stages</h1><p>Every rod sorted into 7 stages, <b>Stage 1 (weakest) to Stage 7 (best)</b>. Luck is <b>not</b> used. Each rod is scored from its stats (lure, control, resilience, max kg: 40%), mutation chances × multipliers (25%), ability bonuses like weight, XP and progress speed (20%), and how hard it is to get (15%: quest length, price, crafting). All numbers come from the rod pages, taken from Fischipedia.</p><label class="obt"><input type="checkbox" id="obo" checked> Obtainable only</label>'
for s in range(1,NS+1):
    rs=sorted([r for r in rows if r['stage']==s],key=lambda r:-r['score'])
    body+=f'<section class="stage"><h2>Stage {s} <span class="dim small">{names[s-1]} · {len(rs)} rods</span></h2><div class="sgrid">{"".join(card(r) for r in rs)}</div></section>'
body+='</main><script>(function(){var c=document.getElementById("obo");function f(){document.querySelectorAll(".scard").forEach(function(e){e.hidden=c.checked&&e.dataset.ob=="0"})}c.onchange=f;f()})()</script>'
page('stages.html','Fisch Rod Stages – every rod ranked Stage 1 to 7 | Tidebook','Every Fisch rod sorted into 7 stages from stats, mutations, abilities and difficulty, not luck.',body)
# ---------- MAP ----------
pts=[]
for f in sorted(glob.glob('islands/*.html')):
    if f.endswith('index.html'): continue
    s=R(f); g=re.search(r'GPS (-?\d+),\s*(-?\d+),\s*(-?\d+)',s)
    if not g: continue
    nm=html.unescape(re.search(r'<h1>(.*?)</h1>',s).group(1)); st=re.search(r'<p>(\d+) fish · (\d+) rods',s)
    pts.append(dict(n=nm,u='islands/'+os.path.basename(f),x=int(g.group(1)),z=int(g.group(3)),f=int(st.group(1)) if st else 0,r=int(st.group(2)) if st else 0,i=f'img/l/{os.path.basename(f)[:-5]}.webp'))
W('assets/map.json',json.dumps(pts,separators=(',',':')))
body='''<main class="wide"><p class="crumbs"><a href="./">Home</a> / Island Map</p><h1 class="pt">Island Map <span class="count" id="mc"></span></h1><p>Drag to move, pinch or scroll to zoom, tap an island for details. Positions are the island GPS coordinates (top-down, north up), so distances are to scale.</p>
<div class="mapbar"><input id="ms" type="search" placeholder="Find an island" autocomplete="off"><button id="mz+" aria-label="Zoom in">+</button><button id="mz-" aria-label="Zoom out">−</button><button id="mr">Reset</button></div>
<div class="mapwrap"><svg id="msvg" role="img" aria-label="Map of Fisch islands" touch-action="none"></svg><div id="mpop" class="mpop" hidden></div></div><p class="dim small">GPS data from Fischipedia. Islands without GPS aren't plotted.</p></main>
<script>(function(){var S=document.getElementById("msvg"),P=document.getElementById("mpop"),D=[],V,B;
function mk(t,a){var e=document.createElementNS("http://www.w3.org/2000/svg",t);for(var k in a)e.setAttribute(k,a[k]);return e}
fetch("assets/map.json").then(function(r){return r.json()}).then(function(d){D=d;document.getElementById("mc").textContent=d.length;
var xs=d.map(function(p){return p.x}),zs=d.map(function(p){return p.z}),x0=Math.min.apply(0,xs),x1=Math.max.apply(0,xs),z0=Math.min.apply(0,zs),z1=Math.max.apply(0,zs),pad=Math.max(x1-x0,z1-z0)*.06;
B=[x0-pad,z0-pad,x1-x0+2*pad,z1-z0+2*pad];V=B.slice();S.setAttribute("viewBox",V.join(" "));S.appendChild(mk("rect",{x:B[0]-1e5,y:B[1]-1e5,width:2e5+B[2],height:2e5+B[3],fill:"var(--mapbg,#1d3b4f)"}));
var u=Math.max(B[2],B[3])/100;d.forEach(function(p,i){var g=mk("g",{"class":"mk","data-i":i,tabindex:0,role:"link","aria-label":p.n});g.appendChild(mk("circle",{cx:p.x,cy:p.z,r:u*1.1,"class":"dot"}));var t=mk("text",{x:p.x,y:p.z-u*1.8,"class":"lbl","font-size":u*2.2,"text-anchor":"middle"});t.textContent=p.n;g.appendChild(t);S.appendChild(g)});
});
function setV(){S.setAttribute("viewBox",V.join(" "));var k=V[2]/B[2];S.style.setProperty("--ls",k<.5?1:0)}
function zoom(f,cx,cy){var w=V[2]*f,h=V[3]*f;if(w>B[2]*1.5||w<B[2]/30)return;cx=cx==null?V[0]+V[2]/2:cx;cy=cy==null?V[1]+V[3]/2:cy;V=[cx-(cx-V[0])*f,cy-(cy-V[1])*f,w,h];setV()}
function pt(e){var r=S.getBoundingClientRect();return[V[0]+(e.clientX-r.left)/r.width*V[2],V[1]+(e.clientY-r.top)/r.height*V[3]]}
document.getElementById("mz+").onclick=function(){zoom(.7)};document.getElementById("mz-").onclick=function(){zoom(1.4)};document.getElementById("mr").onclick=function(){V=B.slice();setV();P.hidden=true};
S.addEventListener("wheel",function(e){e.preventDefault();var p=pt(e);zoom(e.deltaY<0?.85:1.18,p[0],p[1])},{passive:false});
var ptr={},drag=null,moved=0,pd=0;
S.addEventListener("pointerdown",function(e){ptr[e.pointerId]=e;moved=0;var k=Object.keys(ptr);if(k.length==2){var a=ptr[k[0]],b=ptr[k[1]];pd=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)}drag={x:e.clientX,y:e.clientY,v:V.slice()}});
S.addEventListener("pointermove",function(e){if(!ptr[e.pointerId])return;ptr[e.pointerId]=e;var k=Object.keys(ptr);if(k.length==2){var a=ptr[k[0]],b=ptr[k[1]],d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);if(pd){var m=pt({clientX:(a.clientX+b.clientX)/2,clientY:(a.clientY+b.clientY)/2});zoom(pd/d,m[0],m[1])}pd=d;moved=9;return}
if(!drag)return;var r=S.getBoundingClientRect(),dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.abs(dx)+Math.abs(dy)>5)moved=9;V=[drag.v[0]-dx/r.width*drag.v[2],drag.v[1]-dy/r.height*drag.v[3],drag.v[2],drag.v[3]];setV()});
function up(e){delete ptr[e.pointerId];pd=0;drag=null}S.addEventListener("pointerup",function(e){var g=e.target.closest&&e.target.closest(".mk");if(g&&moved<9)show(+g.dataset.i);else if(!g&&moved<9)P.hidden=true;up(e)});S.addEventListener("pointercancel",up);
S.addEventListener("keydown",function(e){var g=e.target.closest&&e.target.closest(".mk");if(g&&e.key=="Enter")show(+g.dataset.i)});
function show(i){var p=D[i];P.innerHTML='<img src="'+p.i+'" alt="" onerror="this.remove()"><div><b>'+p.n+'</b><span class="dim small">'+p.f+' fish · '+p.r+' rods · GPS '+p.x+', '+p.z+'</span><a href="'+p.u+'">Open island page →</a></div><button aria-label="Close" onclick="this.parentNode.hidden=true">×</button>';P.hidden=false;document.querySelectorAll(".mk").forEach(function(g){g.classList.toggle("sel",+g.dataset.i==i)})}
document.getElementById("ms").oninput=function(){var q=this.value.toLowerCase();document.querySelectorAll(".mk").forEach(function(g){var m=q&&D[+g.dataset.i].n.toLowerCase().indexOf(q)>=0;g.classList.toggle("hit",!!m)});if(!q)return;for(var i=0;i<D.length;i++)if(D[i].n.toLowerCase().indexOf(q)>=0){var p=D[i];V=[p.x-B[2]/6,p.z-B[3]/6,B[2]/3,B[3]/3];setV();show(i);break}}})();</script>'''
page('map.html','Fisch Island Map – interactive map of every island | Tidebook','Interactive Fisch map with every island plotted from its GPS coordinates. Zoom, search and open island pages.',body)
# ---------- 2.14 / FISCHMAS 3 ----------
body='''<main class="page"><p class="crumbs"><a href="../">Home</a> / <a href="../updates/">Updates</a> / Update 2.14</p><h1 class="pt">Update 2.14: Fischmas 3</h1><p class="dim">Released Dec 12, 2026 · patch 2.14.2 on Dec 13, 2026</p>
<p>Version 2.14 introduced the third annual Fischmas event, with three new event areas, the return of two old ones, new NPCs, quests, event fish and mutations. See the full <a href="fischmas-3.html">Fischmas 3 page</a>.</p>
<h2>Fischmas 3 rods</h2><div class="tablewrap"><table class="list"><thead><tr><th>Rod</th><th class="n">Peppermints</th><th>How to get it</th></tr></thead><tbody>
<tr><td>Cookie Caster</td><td class="n">500</td><td>Village shop purchase</td></tr><tr><td>Snowman Rod</td><td class="n">2,500</td><td>Snowman quests, then village purchase</td></tr><tr><td>Krampus Kutter</td><td class="n">10,000</td><td>Post-story capsule purchase</td></tr><tr><td>Northstar Line Rod</td><td class="n">12,000</td><td>Purchase near the village Christmas tree</td></tr><tr><td>Candy Cane Clobber</td><td class="n">18,000 *</td><td>Build the Gumdrop bridge (six Gumdrops), then buy</td></tr><tr><td>Santa's Wishkeeper</td><td class="n">Quest</td><td>Santa's main questline</td></tr><tr><td>Milk Rod</td><td class="n">Quest</td><td>Milk &amp; Cookies collection quest (eight landmarks)</td></tr></tbody></table></div>
<p class="dim small">* One guide says 20,000; the event price list says 18,000. Treat as unconfirmed until Fischipedia lists it.</p>
<h3>Cookie Caster (confirmed on Fischipedia)</h3><p>Lure Speed 25%, Luck 55%, Control 0.1, Resilience 9%, Max 200kg, Line Distance 25m. Ability: 2× chance for Sugar Cookies and Molasses Cookies. Cookies are twice as likely to bite and all fish have a 25% chance to be Cookie.</p>
<p>Candy Cane Clobber reportedly has Lure Speed 150%, Luck 222%, Control 0.1, infinite Max Kg and a 7.8× mutation. Full stats for the other rods are still being added to Fischipedia.</p>
<h2>Patch 2.14.2 (Dec 13)</h2><ul><li>New NPC: Penguin Pete Of The North The Third.</li><li>Fischmas 3 fish now have a preferred time of day: Molasses Cookie, Oarfishnament, Peppermint Mocha and Santa Walrus at night; Sugar Cookie and Northstar Shark by day.</li><li>Northstar Present: Northstar Bait chance 2.03% → 1.07%, quantity 2-6× → 1-4×.</li><li>Hail Husky: tug chance reduced by 99.5%.</li><li>Northstar Borealis Totem now costs 15,000 Peppermints (was 7,500).</li><li>Treasure Appraiser: the fee now scales with fish value, and the first row of the Appraisal Minigame can no longer have a 0.5× tile.</li><li>The rarest Fischmas 3 Gumdrops are now affected by Scavenging, and navigation to all Fischmas locations was improved.</li></ul>
<p class="dim small">Source: Fischipedia version 2.14 page, synced Dec 19, 2026. Patch notes there may still be updated.</p></main>'''
page('wiki/2-14.html','Fisch Update 2.14 – Fischmas 3 patch notes and rods | Tidebook','Fisch 2.14 patch notes: Fischmas 3 event, all seven new rods with Peppermint costs, and the 2.14.2 balance changes.',body)
u=R('updates/index.html')
card2='<section class="card upd"><h2><a href="../wiki/2-14.html">Update 2.14</a></h2><p class="dim small">Dec 12, 2026</p><p>Version 2.14 is the one hundred fifteenth release version of Fisch, which introduced the third annual Fischmas event.</p><a href="../wiki/2-14.html">Read the patch notes →</a></section>'
if '2-14.html' not in u:
    u=u.replace('<div class="ugrid">','<div class="ugrid">'+card2,1).replace('<span class="count">114</span>','<span class="count">115</span>'); W('updates/index.html',u)
# ---------- NAV links ----------
n=0
for f in glob.glob('**/*.html',recursive=True):
    s=R(f)
    if '>Stages</a>' in s: continue
    t=re.sub(r'<a href="((?:\.\./)*)wiki/">Guides</a>',lambda m:f'<a href="{m.group(1)}stages.html">Stages</a><a href="{m.group(1)}map.html">Map</a>'+m.group(0),s,1)
    if t!=s: W(f,t); n+=1
print('rods',N,'islands plotted',len(pts),'nav patched',n)
for s in range(1,NS+1): print(s,[r['n'] for r in sorted([r for r in rows if r['stage']==s],key=lambda r:-r['score'])[:4]])
