'use strict';
/* USAID Docs explorer — vanilla JS, no deps */
const DATA_URL = 'data/app.json';
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];

let DATA = null;
let view = 'overview';

/* ---------- utilities ---------- */
function esc(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}
function fmtCount(n) { return n >= 1000 ? (n / 1000).toFixed(1) + 'k' : String(n); }


/* ---------- PDF viewer ---------- */
function pdfUrlFor(file) {
  const base = String(file).replace(/^docs\//, '');
  return 'docs/' + base;
}
function videoUrlFor(file) {
  const base = String(file).replace(/^docs\//, '');
  return 'docs/' + base;
}
function liveUrlFor(file) {
  const base = String(file).replace(/^docs\//, '');
  return 'https://www.usaid.gov/files/' + base;
}
function openPdf(file) {
  const viewer = $('#pdf-viewer');
  const iframe = $('#pdf-iframe');
  const video = $('#video-el');
  const note = $('#video-note');
  const isVideo = /\.mp4$/i.test(file);
  $('#pdf-title').textContent = shortName(file);
  note.hidden = true;
  note.textContent = '';
  if (isVideo) {
    iframe.removeAttribute('src');
    iframe.style.display = 'none';
    video.style.display = 'block';
    video.src = videoUrlFor(file);
    video.load();
    video.play().catch(() => {});
  } else {
    video.pause();
    video.style.display = 'none';
    video.removeAttribute('src');
    iframe.style.display = 'block';
    iframe.src = pdfUrlFor(file);
  }
  viewer.classList.add('open');
  viewer.setAttribute('aria-hidden', 'false');
}
function closePdf() {
  $('#pdf-viewer').classList.remove('open');
  $('#pdf-viewer').setAttribute('aria-hidden', 'true');
  const video = $('#video-el');
  video.pause();
  video.removeAttribute('src');
  $('#pdf-iframe').removeAttribute('src');
}
// If a video fails to load (e.g. local LFS pointer — bytes never fetched),
// say so honestly and offer the live URL as a fallback.
$('#video-el')?.addEventListener('error', () => {
  const video = $('#video-el');
  const note = $('#video-note');
  const src = video.src;
  const base = src.split('/').pop();
  note.hidden = false;
  note.innerHTML = `Video bytes aren't available locally (Git LFS object not fetched on this machine). ` +
    `<a href="${liveUrlFor('docs/' + base)}" target="_blank" rel="noopener">Play from the live usaid.gov URL</a>`;
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') closePdf(); });
$('#pdf-close')?.addEventListener('click', closePdf);
$('#pdf-back')?.addEventListener('click', closePdf);
$('#pdf-viewer')?.addEventListener('click', e => { if (e.target === $('#pdf-viewer')) closePdf(); });

/* ---------- routing ---------- */
function showView(name) {
  view = name;
  $$('.navbtn').forEach(b => b.classList.toggle('active', b.dataset.view === name));
  $$('.view').forEach(v => v.classList.toggle('active', v.id === `view-${name}`));
  if (name === 'documents') renderDocuments();
  if (name === 'graph') initGraph();
  if (name === 'overview') renderOverview();
}

/* ---------- overview ---------- */
function renderOverview() {
  if (!DATA) return;
  const s = DATA.stats;
  $('#stat-grid').innerHTML = `
    <div class="stat"><div class="num">${s.total_docs}</div><div class="label">documents</div></div>
    <div class="stat"><div class="num green">${s.docs_with_summary}</div><div class="label">summarized (of 248)</div></div>
    <div class="stat"><div class="num warn">${s.textless_docs}</div><div class="label">textless (no text layer)</div></div>
    <div class="stat"><div class="num">${s.entities}</div><div class="label">entities (≥2 docs)</div></div>
    <div class="stat"><div class="num">${s.edges}</div><div class="label">co-occurrence edges</div></div>
  `;
  const nodes = DATA.graph.nodes.map((n, i) => ({ ...n, index: i })).sort((a, b) => b.doc_count - a.doc_count).slice(0, 10);
  $('#top-entities').innerHTML = nodes.map(n => `
    <li data-node-id="${n.index}">
      <span class="ename">${esc(n.name)}</span>
      <span class="etype">${esc(n.type)}</span>
      <span class="edocs">${n.doc_count} docs</span>
    </li>`).join('');
  $$('#top-entities li').forEach(li => li.addEventListener('click', () => {
    focusNode(+li.dataset.nodeId);
    showView('graph');
  }));
  const textless = DATA.docs.filter(d => d.textless).sort((a, b) => a.title.localeCompare(b.title));
  $('#textless-list').innerHTML = textless.length
    ? textless.map(d => `
    <li data-file="${esc(d.file)}" title="Open document"><span class="txt">${esc(shortName(d.file))}</span><span class="size">${d.file.toLowerCase().endsWith('.mp4') ? 'video' : 'no text'}</span></li>
  `).join('')
    : '<li class="pdf-hint">None currently — all scanned PDFs have been OCR&#39;d.</li>';
  $$('#textless-list li[data-file]').forEach(li => li.addEventListener('click', () => openPdf(li.dataset.file)));
}

function shortName(file) {
  // strip leading docs/ and trailing .pdf/.mp4/.xlsx
  return String(file).replace(/^docs\//, '').replace(/\.(pdf|mp4|xlsx?)$/i, '');
}

/* ---------- documents ---------- */
let docFilter = { q: '', context: '' };
let selectedDoc = null;

function filteredDocs() {
  const q = docFilter.q.toLowerCase();
  const ctx = docFilter.context;
  return DATA.docs.filter(d => {
    if (ctx === 'none' && d.summary) return false;
    if (ctx && ctx !== 'none' && d.context !== ctx) return false;
    if (!q) return true;
    const hay = [d.title, d.file, (d.tags || []).join(' '), d.summary || '', d.excerpt || ''].join(' ').toLowerCase();
    return hay.includes(q);
  });
}

function renderDocuments() {
  const docs = filteredDocs();
  const list = $('#doc-list');
  if (!docs.length) {
    list.innerHTML = '<div class="empty-list">No documents match.</div>';
    $('#doc-detail').innerHTML = '<div class="empty-state">No matches.</div>';
    return;
  }
  list.innerHTML = docs.slice(0, 300).map(d => {
    const ctx = d.context || 'none';
    const badgeCls = d.context || 'none';
    const badgeText = d.context ? (d.context === 'full-document' ? 'full-doc' : d.context === 'full-document-chunked' ? 'chunked' : d.context) : 'no summary';
    return `<div class="doc-item ${selectedDoc === d.file ? 'sel' : ''}" data-file="${esc(d.file)}">
      <div class="ttl">${esc(shortName(d.file))}</div>
      <div class="meta">
        <span class="badge ${badgeCls}">${badgeText}</span>
        ${d.textless ? '<span class="badge textless">no text</span>' : ''}
        <span>${d.tags ? d.tags.slice(0,3).join(', ') : ''}</span>
      </div>
    </div>`;
  }).join('');
  $$('#doc-list .doc-item').forEach(item => item.addEventListener('click', () => {
    selectedDoc = item.dataset.file;
    renderDocuments();
    renderDocDetail(selectedDoc);
  }));
  if (selectedDoc && docs.some(d => d.file === selectedDoc)) {
    renderDocDetail(selectedDoc);
  } else {
    $('#doc-detail').innerHTML = '<div class="empty-state">Select a document.</div>';
  }
}

function renderDocDetail(file) {
  const d = DATA.docs.find(x => x.file === file);
  if (!d) { $('#doc-detail').innerHTML = '<div class="empty-state">Not found.</div>'; return; }
  const ctx = d.context || 'none';
  const ctxBadge = d.context
    ? `<span class="badge ${ctx}">${esc(ctx)}</span>`
    : '<span class="badge none">no summary</span>';
  const tags = (d.tags || []).map(t => `<span class="tag" data-tag="${esc(t)}">${esc(t)}</span>`).join('');
  const ents = (d.entities || []).slice(0, 40).map(e =>
    `<button class="entity" data-entity="${esc(e.name)}"><span>${esc(e.name)}</span><span class="t">${esc(e.type)}</span></button>`).join('');
  $('#doc-detail').innerHTML = `
    <h2>${esc(shortName(d.file))} ${d.file.toLowerCase().endsWith('.pdf') ? '<button id="pdf-open" class="pdf-open">⧉ Open PDF</button>' : ''} ${d.file.toLowerCase().endsWith('.mp4') ? '<button id="pdf-open" class="pdf-open">▶ Play video</button>' : ''}</h2>
    <div class="fpath">${esc(d.file)}</div>
    <div class="context-line">${ctxBadge}
      ${d.model ? `<span class="hint" style="margin:0">model: ${esc(d.model)}</span>` : ''}
      ${d.textless ? '<span class="badge textless">no text layer</span>' : ''}
    </div>
    ${d.summary
      ? `<div class="sum">${esc(d.summary)}</div>`
      : '<div class="empty-state"><p>This document has no summary yet (scanned/image PDF, video, or not yet summarized).</p></div>'}
    ${(d.tags || []).length ? `<h4>Tags</h4><div class="tags">${tags}</div>` : ''}
    ${(d.entities || []).length ? `<h4>Named entities (model-extracted, unverified)</h4><div class="entities">${ents}</div>` : ''}
    ${d.excerpt ? `<h4>Excerpt</h4><div class="excerpt">${esc(d.excerpt)}</div>` : ''}
  `;
  const pdfBtn = $('#pdf-open');
  if (pdfBtn) pdfBtn.addEventListener('click', () => openPdf(d.file));
  $$('#doc-detail .tag').forEach(t => t.addEventListener('click', () => {
    $('#doc-search').value = t.dataset.tag;
    docFilter.q = t.dataset.tag;
    renderDocuments();
  }));
  $$('#doc-detail .entity').forEach(e => e.addEventListener('click', () => {
    const name = e.dataset.entity.toLowerCase();
    const idx = graphIndexByName.get(name);
    if (idx !== undefined) focusNode(idx);
    showView('graph');
  }));
}

/* ---------- graph ---------- */
let gInited = false;
let gCanvas, gCtx, gW, gH;
let gView = { x: 0, y: 0, scale: 1 };
let graphIndexByName = new Map();   // lowercase name -> numeric index
let gNodes = [];          // [{id,name,type,doc_count,x,y,vx,vy,fixed}]  (id === numeric index)
let gEdges = [];          // [{source,target,weight,docs}]
let gFocus = null;
let gHover = null;
let gEdgeMode = 'all';    // 'all' | 'direct'
let gMinWeight = 2;
let gDrag = null;

function shortType(t) { return t || 'entity'; }
const TYPE_COLORS = {
  organization: '#58a6ff', person: '#3fb950', place: '#d29922',
  program: '#bc8cff', technology: '#f47067', default: '#9da5b1'
};
function nodeColor(n) { return TYPE_COLORS[n.type] || TYPE_COLORS.default; }

function initGraph() {
  if (!DATA) return;
  if (!gInited) {
    gCanvas = $('#graph-canvas');
    gCtx = gCanvas.getContext('2d');
    const wrap = gCanvas.parentElement;
    gW = wrap.clientWidth; gH = wrap.clientHeight;
    gCanvas.width = gW * devicePixelRatio; gCanvas.height = gH * devicePixelRatio;
    gCanvas.style.width = gW + 'px'; gCanvas.style.height = gH + 'px';
    gCtx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
    gInited = true;

    gNodes = DATA.graph.nodes.map((n, i) => ({
      id: i, name: n.name, type: n.type, doc_count: n.doc_count,
      x: Math.random() * gW, y: Math.random() * gH,
      vx: 0, vy: 0, fixed: false,
    }));
    gEdges = DATA.graph.edges
      .filter(e => e.weight >= gMinWeight)
      .map(e => ({ source: graphIndexByName.get((e.a || '').toLowerCase()), target: graphIndexByName.get((e.b || '').toLowerCase()), weight: e.weight, docs: e.docs }))
      .filter(e => e.source !== undefined && e.target !== undefined);

    // initial layout: place on a circle, run iterations
    const cx = gW / 2, cy = gH / 2;
    const r = Math.min(gW, gH) * 0.36;
    gNodes.forEach((n, i) => {
      const a = (i / gNodes.length) * Math.PI * 2;
      n.x = cx + Math.cos(a) * r;
      n.y = cy + Math.sin(a) * r;
    });
    runLayout(420);
    fitGraphView();
    attachGraphEvents();
    updateGraphStats();
    renderGraph();
  } else {
    // keep positions, re-render
    renderGraph();
  }
}

function runLayout(iters) {
  const width = gW, height = gH;
  const cx = width / 2, cy = height / 2;
  const n = gNodes.length;
  for (let it = 0; it < iters; it++) {
    // repulsion (O(n^2) with n≈668 is fine for a few hundred iterations)
    for (let i = 0; i < n; i++) {
      const a = gNodes[i];
      if (a.fixed) { a.vx = 0; a.vy = 0; continue; }
      for (let j = i + 1; j < n; j++) {
        const b = gNodes[j];
        let dx = a.x - b.x, dy = a.y - b.y;
        let d2 = dx * dx + dy * dy; if (d2 < 1) d2 = 1;
        const d = Math.sqrt(d2);
        const f = 260 / d2;
        dx /= d; dy /= d;
        a.vx += dx * f; a.vy += dy * f;
        b.vx -= dx * f; b.vy -= dy * f;
      }
    }
    // springs on edges
    for (const e of gEdges) {
      const a = gNodes[e.source], b = gNodes[e.target];
      let dx = b.x - a.x, dy = b.y - a.y;
      let d = Math.sqrt(dx * dx + dy * dy) || 1;
      const f = (d - 90) * 0.012 * (1 + e.weight / 20);
      dx /= d; dy /= d;
      const ax = dx * f, ay = dy * f;
      if (!a.fixed) { a.vx += ax; a.vy += ay; }
      if (!b.fixed) { b.vx -= ax; b.vy -= ay; }
    }
    // weak gravity toward center + mild friction + clamp
    for (let i = 0; i < n; i++) {
      const p = gNodes[i];
      if (p.fixed) { p.vx = 0; p.vy = 0; continue; }
      p.vx += (cx - p.x) * 0.004;
      p.vy += (cy - p.y) * 0.004;
      p.vx *= 0.86; p.vy *= 0.86;
      p.x += p.vx; p.y += p.vy;
    }
    // bounds
    for (const p of gNodes) {
      p.x = Math.max(30, Math.min(width - 30, p.x));
      p.y = Math.max(30, Math.min(height - 30, p.y));
    }
  }
}

function fitGraphView() {
  if (!gNodes.length) return;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const n of gNodes) {
    if (n.x < minX) minX = n.x; if (n.x > maxX) maxX = n.x;
    if (n.y < minY) minY = n.y; if (n.y > maxY) maxY = n.y;
  }
  const pad = 70;
  const bw = Math.max(1, maxX - minX) + pad * 2;
  const bh = Math.max(1, maxY - minY) + pad * 2;
  const scale = Math.max(0.15, Math.min(3, Math.min(gW / bw, gH / bh)));
  gView.scale = scale;
  gView.x = gW / 2 - (minX + maxX) / 2 * scale;
  gView.y = gH / 2 - (minY + maxY) / 2 * scale;
}

function resetGraph() {
  gFocus = null; gHover = null;
  for (const n of gNodes) n.fixed = false;
  runLayout(300);
  fitGraphView();
  updateNodeDetail();
  updateGraphStats();
  renderGraph();
}

function updateGraphStats() {
  const vis = gEdges.length;
  $('#graph-stats').textContent = `${gNodes.length} entities · ${vis} edges (min weight ${gMinWeight}) · ${gFocus != null ? 1 : 0} focused`;
}

function focusNode(id) {
  gFocus = id;
  updateNodeDetail();
  updateGraphStats();
  renderGraph();
}

function updateNodeDetail() {
  const el = $('#node-detail');
  if (gFocus == null) { el.innerHTML = '<div class="hint">Click a node in the graph to inspect it.</div>'; return; }
  const n = gNodes[gFocus];
  if (!n) return;
  const neighbors = new Set();
  for (const e of gEdges) {
    if (e.source === gFocus) neighbors.add(gNodes[e.target].name);
    if (e.target === gFocus) neighbors.add(gNodes[e.source].name);
  }
  const top = [...neighbors].slice(0, 10);
  el.innerHTML = `
    <div class="nname">${esc(n.name)}</div>
    <div class="ntype">${esc(n.type)} · ${n.doc_count} documents</div>
    <div class="ndocs">top neighbors: ${top.map(t => esc(t)).join(', ') || '—'}</div>
  `;
}

function renderGraph() {
  if (!gCtx) return;
  gCtx.clearRect(0, 0, gW, gH);
  gCtx.save();
  gCtx.translate(gView.x, gView.y);
  gCtx.scale(gView.scale, gView.scale);

  // edges
  const focused = gFocus != null ? gNodes[gFocus] : null;
  const focusNeighbors = new Set();
  if (focused) {
    for (const e of gEdges) {
      if (e.source === focused.id) focusNeighbors.add(gNodes[e.target].id);
      if (e.target === focused.id) focusNeighbors.add(gNodes[e.source].id);
    }
  }
  for (const e of gEdges) {
    const a = gNodes[e.source], b = gNodes[e.target];
    const isFocusedEdge = focused && (e.source === focused.id || e.target === focused.id);
    // when focused, dim non-neighbors' edges; when hover, dim non-hovered edges
    let alpha = 0.20;
    if (focused) alpha = isFocusedEdge ? 0.85 : 0.05;
    else if (gHover != null) {
      const isHoverEdge = e.source === gHover || e.target === gHover;
      alpha = isHoverEdge ? 0.8 : 0.06;
    }
    if (gEdgeMode === 'direct' && gFocus != null && !isFocusedEdge) continue;
    gCtx.strokeStyle = focused ? '#58a6ff' : '#3a4454';
    gCtx.lineWidth = Math.min(3.5, 0.4 + e.weight / 8);
    gCtx.globalAlpha = alpha;
    gCtx.beginPath();
    gCtx.moveTo(a.x, a.y);
    gCtx.lineTo(b.x, b.y);
    gCtx.stroke();
  }
  gCtx.globalAlpha = 1;

  // nodes
  for (const n of gNodes) {
    const isFocused = n.id === gFocus;
    const isNeighbor = gFocus != null && focusNeighbors.has(n.id);
    const isHover = n.id === gHover;
    const r = 4 + Math.min(26, Math.sqrt(n.doc_count) * 2.2);
    let alpha = 1;
    if (gFocus != null && !isFocused && !isNeighbor) alpha = 0.22;
    else if (gHover != null && !isHover && n.id !== gFocus) {
      // dim non-hover edges' endpoints
      let keep = false;
      for (const e of gEdges) {
        if ((e.source === gHover && e.target === n.id) || (e.target === gHover && e.source === n.id)) { keep = true; break; }
      }
      alpha = keep ? 1 : 0.35;
    }
    gCtx.globalAlpha = alpha;
    gCtx.beginPath();
    gCtx.arc(n.x, n.y, r, 0, Math.PI * 2);
    gCtx.fillStyle = nodeColor(n);
    gCtx.fill();
    if (isFocused) {
      gCtx.lineWidth = 3; gCtx.strokeStyle = '#ffffff';
      gCtx.stroke();
    } else if (isNeighbor) {
      gCtx.lineWidth = 1.5; gCtx.strokeStyle = '#58a6ff';
      gCtx.stroke();
    } else if (isHover) {
      gCtx.lineWidth = 2; gCtx.strokeStyle = '#ffffff';
      gCtx.stroke();
    } else {
      gCtx.lineWidth = 1; gCtx.strokeStyle = 'rgba(0,0,0,0.45)';
      gCtx.stroke();
    }
    // label (only for larger nodes or focused)
    if (n.doc_count >= 8 || isFocused || isNeighbor) {
      gCtx.globalAlpha = Math.min(1, alpha * 1.2);
      gCtx.fillStyle = '#e6e9ee';
      gCtx.font = `${isFocused ? 13 : 11}px -apple-system, Segoe UI, sans-serif`;
      gCtx.textAlign = 'center';
      gCtx.textBaseline = 'top';
      gCtx.fillText(n.name, n.x, n.y + r + 4);
    }
  }
  gCtx.globalAlpha = 1;
  gCtx.restore();
}

function graphScreenToWorld(sx, sy) {
  return { x: (sx - gView.x) / gView.scale, y: (sy - gView.y) / gView.scale };
}
function hitTest(sx, sy) {
  const p = graphScreenToWorld(sx, sy);
  for (let i = gNodes.length - 1; i >= 0; i--) {
    const n = gNodes[i];
    const r = 4 + Math.min(26, Math.sqrt(n.doc_count) * 2.2) + 4;
    const dx = p.x - n.x, dy = p.y - n.y;
    if (dx * dx + dy * dy <= r * r) return n.id;
  }
  return null;
}

function attachGraphEvents() {
  gCanvas.addEventListener('pointerdown', e => {
    const r = gCanvas.getBoundingClientRect();
    const sx = e.clientX - r.left, sy = e.clientY - r.top;
    const id = hitTest(sx, sy);
    gCanvas.setPointerCapture(e.pointerId);
    if (id != null) {
      gDrag = { type: 'node', id, sx, sy, ox: gNodes[id].x, oy: gNodes[id].y };
      gNodes[id].fixed = true;
    } else {
      gDrag = { type: 'pan', sx, sy, ox: gView.x, oy: gView.y };
    }
  });
  gCanvas.addEventListener('pointermove', e => {
    if (gDrag) {
      const r = gCanvas.getBoundingClientRect();
      const sx = e.clientX - r.left, sy = e.clientY - r.top;
      if (gDrag.type === 'pan') {
        gView.x = gDrag.ox + (sx - gDrag.sx);
        gView.y = gDrag.oy + (sy - gDrag.sy);
        renderGraph();
      } else {
        const w = graphScreenToWorld(sx, sy);
        const n = gNodes[gDrag.id];
        n.x = w.x; n.y = w.y;
        n.vx = 0; n.vy = 0;
        renderGraph();
      }
      return;
    }
    const r = gCanvas.getBoundingClientRect();
    const id = hitTest(e.clientX - r.left, e.clientY - r.top);
    if (id !== gHover) { gHover = id; renderGraph(); }
  });
  gCanvas.addEventListener('pointerup', e => {
    if (gDrag) {
      if (gDrag.type === 'node') {
        const n = gNodes[gDrag.id];
        n.fixed = true;
        focusNode(gDrag.id);
        // auto-release the "fixed" flag after a tick — keep it sticky but allow release on next click on empty
      } else if (gDrag.type === 'pan') {
        // click without drag → clear focus
        const dx = e.clientX - gDrag.sx, dy = e.clientY - gDrag.sy;
        if (Math.hypot(dx, dy) < 4) {
          gFocus = null; gHover = null;
          updateNodeDetail();
          renderGraph();
        }
      }
      gDrag = null;
    }
  });
  gCanvas.addEventListener('wheel', e => {
    e.preventDefault();
    const r = gCanvas.getBoundingClientRect();
    const sx = e.clientX - r.left, sy = e.clientY - r.top;
    const before = graphScreenToWorld(sx, sy);
    const factor = Math.exp(-e.deltaY * 0.0012);
    gView.scale = Math.max(0.15, Math.min(6, gView.scale * factor));
    const after = graphScreenToWorld(sx, sy);
    gView.x += (after.x - before.x) * gView.scale;
    gView.y += (after.y - before.y) * gView.scale;
    renderGraph();
  }, { passive: false });

  $('#graph-reset').addEventListener('click', () => resetGraph());
  $('#edge-direct-toggle').addEventListener('change', e => {
    gEdgeMode = e.target.checked ? 'all' : 'direct';
    renderGraph();
  });
  $('#edge-min').addEventListener('change', e => {
    gMinWeight = +e.target.value;
    gEdges = DATA.graph.edges
      .filter(ed => ed.weight >= gMinWeight)
      .map(ed => ({ source: graphIndexByName.get((ed.a || '').toLowerCase()), target: graphIndexByName.get((ed.b || '').toLowerCase()), weight: ed.weight, docs: ed.docs }))
      .filter(ed => ed.source !== undefined && ed.target !== undefined);
    updateGraphStats();
    renderGraph();
  });
  $('#node-search').addEventListener('input', e => {
    const q = e.target.value.toLowerCase().trim();
    if (!q) return;
    const match = gNodes.find(n => n.name.toLowerCase().includes(q));
    if (match) {
      focusNode(match.id);
      // center canvas on the node
      const r = gCanvas.getBoundingClientRect();
      gView.x = r.width / 2 - match.x * gView.scale;
      gView.y = r.height / 2 - match.y * gView.scale;
      renderGraph();
    }
  });
}

function copyLink(e) { /* placeholder */ }

/* ---------- wiring ---------- */
function wire() {
  $$('.navbtn').forEach(b => b.addEventListener('click', () => showView(b.dataset.view)));
  $('#doc-search').addEventListener('input', e => {
    docFilter.q = e.target.value;
    selectedDoc = null;
    renderDocuments();
  });
  $('#context-filter').addEventListener('change', e => {
    docFilter.context = e.target.value;
    selectedDoc = null;
    renderDocuments();
  });
  $('#context-clear').addEventListener('click', () => {
    docFilter = { q: '', context: '' };
    $('#doc-search').value = '';
    $('#context-filter').value = '';
    selectedDoc = null;
    renderDocuments();
  });
  window.addEventListener('resize', () => {
    if (view === 'graph' && gInited) {
      const wrap = gCanvas.parentElement;
      gW = wrap.clientWidth; gH = wrap.clientHeight;
      gCanvas.width = gW * devicePixelRatio; gCanvas.height = gH * devicePixelRatio;
      gCanvas.style.width = gW + 'px'; gCanvas.style.height = gH + 'px';
      gCtx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
      renderGraph();
    }
  });
}

async function main() {
  try {
    const r = await fetch(DATA_URL);
    if (!r.ok) throw new Error('failed to load data: ' + r.status);
    DATA = await r.json();
    graphIndexByName = new Map((DATA.graph.nodes || []).map((n, i) => [n.name.toLowerCase(), i]));
    wire();
    const h = location.hash.replace(/^#/, '').trim();
    const initial = ['overview','documents','graph'].includes(h) ? h : 'overview';
    showView(initial);
    const params = new URLSearchParams(location.search);
    const docParam = params.get('doc');
    if (docParam) {
      const match = DATA.docs.find(d => d.file === docParam || d.file.includes(docParam));
      if (match) {
        selectedDoc = match.file;
        showView('documents');
        renderDocDetail(selectedDoc);
      }
    }
    const nodeParam = params.get('node');
    if (nodeParam) {
      const idx = graphIndexByName.get(nodeParam.toLowerCase());
      if (idx !== undefined) {
        showView('graph');
        focusNode(idx);
        const wrap = gCanvas.parentElement;
        gView.x = wrap.clientWidth / 2 - gNodes[idx].x * gView.scale;
        gView.y = wrap.clientHeight / 2 - gNodes[idx].y * gView.scale;
        renderGraph();
      }
    }
  } catch (err) {
    document.body.innerHTML = '<div style="padding:40px;color:#f47067;font:16px monospace">Failed to load data/app.json — ' + esc(err.message || err) + '</div>';
  }
}
main();
