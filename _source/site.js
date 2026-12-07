// Tidebook site script: header search, table filters/sorting, rod compare, calculator.
(() => {
  const root = document.body.dataset.root || '';
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ---- header search ---- */
  const q = $('#gq'), box = $('#gres');
  let idx = null, act = -1;
  const load = () => idx ? Promise.resolve(idx) : fetch(root + 'assets/search.json').then(r => r.json()).then(d => (idx = d));
  const score = (n, t) => { n = n.toLowerCase(); if (n === t) return 0; if (n.startsWith(t)) return 1; if (n.split(/[\s'-]+/).some(w => w.startsWith(t))) return 2; if (n.includes(t)) return 3; return t.split(/\s+/).every(w => n.includes(w)) ? 4 : 99; };
  const draw = async () => {
    const t = q.value.trim().toLowerCase(); if (!t) { box.classList.remove('on'); return; }
    const d = await load();
    const hits = d.map(x => [x, score(x[0], t)]).filter(x => x[1] < 99).sort((a, b) => a[1] - b[1] || a[0][0].length - b[0][0].length).slice(0, 60);
    const groups = {}; hits.forEach(([x]) => (groups[x[1]] = groups[x[1]] || []).push(x));
    let html = '';
    for (const g of ['Fish', 'Rod', 'Item', 'Quest', 'NPC', 'Island', 'Bait', 'Mutation', 'Enchant', 'Title', 'Guide']) {
      if (!groups[g]) continue;
      html += `<div class="grp">${g === 'Fish' ? 'Fish' : g + 's'}</div>` + groups[g].slice(0, 7).map(x => `<a href="${root}${esc(x[3])}">${x[4] ? `<img src="${root}${esc(x[4])}" width="28" height="28" alt="" loading="lazy">` : '<span class="sp"></span>'}<span>${esc(x[0])}</span><small>${esc(x[2])}</small></a>`).join('');
    }
    box.innerHTML = html || `<div class="none">Nothing found for "${esc(q.value)}"</div>`; box.classList.add('on'); act = -1;
  };
  if (q) {
    q.addEventListener('input', draw);
    q.addEventListener('focus', () => { load(); if (q.value.trim()) draw(); });
    q.addEventListener('keydown', e => {
      const links = [...box.querySelectorAll('a')];
      if (e.key === 'ArrowDown' && links.length) { e.preventDefault(); act = (act + 1) % links.length; }
      else if (e.key === 'ArrowUp' && links.length) { e.preventDefault(); act = (act - 1 + links.length) % links.length; }
      else if (e.key === 'Enter') { e.preventDefault(); const l = links[act < 0 ? 0 : act]; if (l) location.href = l.href; return; }
      else if (e.key === 'Escape') { box.classList.remove('on'); q.blur(); return; } else return;
      links.forEach((l, i) => l.classList.toggle('act', i === act)); links[act]?.scrollIntoView({ block: 'nearest' });
    });
    document.addEventListener('click', e => { if (!e.target.closest('.search')) box.classList.remove('on'); });
    document.addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); } });
    const pq = new URLSearchParams(location.search).get('q'); if (pq) { q.value = pq; q.focus(); draw(); }
  }

  /* ---- sortable tables ---- */
  document.querySelectorAll('table.list').forEach(tb => {
    tb.querySelectorAll('th[data-sort]').forEach(th => th.addEventListener('click', () => {
      const k = th.dataset.sort, cur = th.classList.contains('asc') ? 1 : th.classList.contains('desc') ? -1 : 0;
      const dir = cur ? -cur : (+th.dataset.dir || 1);
      tb.querySelectorAll('th').forEach(x => x.classList.remove('asc', 'desc')); th.classList.add(dir > 0 ? 'asc' : 'desc');
      const body = tb.tBodies[0], rows = [...body.rows];
      rows.sort((a, b) => { const x = a.dataset[k], y = b.dataset[k]; const nx = parseFloat(x), ny = parseFloat(y); return (isNaN(nx) || isNaN(ny) ? String(x).localeCompare(String(y)) : nx - ny) * dir; });
      rows.forEach(r => body.appendChild(r));
    }));
  });

  /* ---- list filters ---- */
  const has = (val, list, want) => { if (!want) return true; const any = list.some(w => val.includes(w)); return !any || val.includes(want); };
  const filters = {
    ff: (r, f) => (!f.quest.checked || r.dataset.q === '1') && (f.lim.checked || r.dataset.lim === '0') && (!f.q.value || r.dataset.n.includes(f.q.value.toLowerCase())) && (!f.a.value || r.dataset.a.split(', ').includes(f.a.value)) && (!f.r.value || r.dataset.r === f.r.value) && has(r.dataset.s, ['Spring', 'Summer', 'Autumn', 'Winter'], f.s.value) && has(r.dataset.w, ['Clear', 'Rain', 'Foggy', 'Windy', 'Stormy'], f.w.value) && has(r.dataset.t, ['Day', 'Night'], f.t.value) && (!f.b.value || r.dataset.b.split(', ').includes(f.b.value)) && (!f.cage.checked || r.dataset.src.includes('crab-cage')),
    rf: (r, f) => (!f.q.value || r.dataset.n.includes(f.q.value.toLowerCase())) && (!f.ob.checked || r.dataset.ob === '1') && (!f.how.value || r.dataset.how === f.how.value) && (!f.pmax.value || +r.dataset.p <= +f.pmax.value),
    bf: (r, f) => !f.q.value || r.dataset.n.includes(f.q.value.toLowerCase()),
    nf: (r, f) => !f.q.value || r.dataset.n.includes(f.q.value.toLowerCase()),
    mf: (r, f) => (!f.q.value || r.dataset.n.includes(f.q.value.toLowerCase())) && (!f.ty.value || r.dataset.ty === f.ty.value),
  };
  Object.keys(filters).forEach(id => {
    const f = document.getElementById(id); if (!f) return;
    const tb = document.getElementById(f.dataset.list), cnt = $('#cnt');
    const run = () => { let n = 0; for (const r of tb.tBodies[0].rows) { const ok = filters[id](r, f.elements); r.classList.toggle('hide', !ok); if (ok) n++; } if (cnt) cnt.textContent = n; };
    f.addEventListener('input', run); f.addEventListener('change', run); f.addEventListener('submit', e => e.preventDefault());
    f.addEventListener('reset', () => setTimeout(run)); run();
  });
  const itf = $('#itf');
  if (itf) {
    const run = () => { const t = itf.elements.q.value.toLowerCase(), lim = itf.elements.lim.checked;
      document.querySelectorAll('section.cat').forEach(s => { let n = 0; for (const r of s.querySelectorAll('tbody tr')) { const ok = (lim || r.dataset.lim === '0') && (!t || r.dataset.n.includes(t)); r.classList.toggle('hide', !ok); if (ok) n++; } s.hidden = n === 0; s.querySelector('.count').textContent = n; }); };
    itf.addEventListener('input', run); itf.addEventListener('submit', e => e.preventDefault()); run();
  }

  const qf = $('#qf');
  if (qf) { const run = () => { const t = qf.elements.q.value.toLowerCase().trim(); document.querySelectorAll('.qnpc').forEach(c => { c.hidden = !!t && !t.split(/\s+/).every(w => c.dataset.n.includes(w)); }); }; qf.addEventListener('input', run); qf.addEventListener('submit', e => e.preventDefault()); }
  const tf = $('#tf');
  if (tf) { const run = () => { const t = tf.elements.q.value.toLowerCase().trim(); document.querySelectorAll('table.list tbody tr').forEach(r => r.classList.toggle('hide', !!t && !r.dataset.n.includes(t))); }; tf.addEventListener('input', run); tf.addEventListener('submit', e => e.preventDefault()); }
  /* snow */
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) { const sn = document.createElement('div'); sn.className = 'snow'; sn.setAttribute('aria-hidden', 'true'); for (let i = 0; i < 18; i++) { const f = document.createElement('i'); f.style.left = (Math.random() * 100) + '%'; f.style.animationDuration = (8 + Math.random() * 10) + 's'; f.style.animationDelay = (-Math.random() * 16) + 's'; f.style.opacity = .25 + Math.random() * .4; f.style.transform = `scale(${.5 + Math.random()})`; sn.appendChild(f); } document.body.appendChild(sn); }
  /* back to top */
  { const btn = document.createElement('button'); btn.className = 'totop'; btn.type = 'button'; btn.setAttribute('aria-label', 'Back to top'); btn.textContent = '↑'; btn.addEventListener('click', () => scrollTo({ top: 0, behavior: 'smooth' })); document.body.appendChild(btn); const onscroll = () => btn.classList.toggle('on', scrollY > 600); addEventListener('scroll', onscroll, { passive: true }); onscroll(); }
  const wf = $('#wf');
  if (wf) { const run = () => { const t = wf.elements.q.value.toLowerCase().trim(); document.querySelectorAll('.az section').forEach(s => { let n = 0; s.querySelectorAll('li').forEach(li => { const ok = !t || li.dataset.n.includes(t); li.hidden = !ok; if (ok) n++; }); s.hidden = !n; }); }; wf.addEventListener('input', run); wf.addEventListener('submit', e => e.preventDefault()); }

  /* ---- rod compare ---- */
  const rodT = $('#rodT'), cmp = $('#cmpbox');
  if (rodT && cmp) {
    const stats = [['Luck', 'luck'], ['Lure', 'lure'], ['Control', 'ctl'], ['Resilience', 'res'], ['Max kg', 'kg']];
    const drawCmp = () => {
      const rows = [...rodT.querySelectorAll('input.cmp:checked')].map(c => c.closest('tr'));
      if (!rows.length) { cmp.hidden = true; return; } cmp.hidden = false;
      const cells = rows.map(r => r.cells);
      let html = '<table><tr><th>Compare</th>' + rows.map(r => `<th>${r.cells[2].querySelector('a').outerHTML}</th>`).join('') + '</tr>';
      stats.forEach(([lab, k], si) => { const vals = rows.map(r => +r.dataset[k]); const best = Math.max(...vals); html += `<tr><th>${lab}</th>` + rows.map((r, i) => `<td class="${vals[i] === best && rows.length > 1 ? 'best' : ''}">${r.cells[3 + si].textContent}</td>`).join('') + '</tr>'; });
      cmp.innerHTML = html + '</table>';
    };
    rodT.addEventListener('change', e => { if (!e.target.classList.contains('cmp')) return; const on = rodT.querySelectorAll('input.cmp:checked'); if (on.length > 3) e.target.checked = false; drawCmp(); });
  }

  /* ---- calculator ---- */
  const calc = $('#calc');
  if (calc) {
    const fish = JSON.parse($('#calcdata').textContent), F = calc.elements, fmt = n => Math.round(n).toLocaleString('en-GB');
    const setFish = f => { if (!f) return; F.fish.value = f[0]; F.kg.value = f[3]; F.ck.value = f[2]; };
    const run = () => {
      const kg = +F.kg.value || 0, ck = +F.ck.value || 0, m = +F.mut.value || 1; let v = kg * ck;
      const steps = [`${kg.toLocaleString('en-GB')} kg × ${ck} C$/kg = ${fmt(v)} C$`];
      if (m !== 1) { v *= m; steps.push(`× ${m} (${F.mut.selectedOptions[0].text.replace(/ \(.*/, '')}) = ${fmt(v)} C$`); }
      calc.querySelectorAll('input[name=attr]:checked').forEach(a => { v *= +a.value; steps.push(`× ${a.value} (${a.parentElement.textContent.trim().replace(/ \(.*/, '')}) = ${fmt(v)} C$`); });
      $('#out').textContent = fmt(v) + ' C$'; $('#steps').innerHTML = steps.map(s => `<li>${esc(s)}</li>`).join('');
    };
    F.fish.addEventListener('change', () => { setFish(fish.find(f => f[0].toLowerCase() === F.fish.value.trim().toLowerCase())); run(); });
    calc.addEventListener('input', run); calc.addEventListener('submit', e => e.preventDefault());
    const u = new URLSearchParams(location.search).get('fish');
    setFish(fish.find(f => f[1] === u) || fish.find(f => f[0] === 'Megalodon') || fish[0]); run();
  }
})();
