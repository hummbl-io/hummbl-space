(function () {
  'use strict';

  function loadBootstrap() {
    var node = document.getElementById('space-bootstrap');
    if (!node) return { axes: { axes: [] }, marks: [], terrain: {}, schema: {} };
    try {
      return JSON.parse(node.textContent || '{}');
    } catch (_err) {
      return { axes: { axes: [] }, marks: [], terrain: {}, schema: {} };
    }
  }

  var DATA = loadBootstrap();
  var AXES_DATA = DATA.axes || { axes: [] };
  var MARKS_DATA = Array.isArray(DATA.marks) ? DATA.marks : [];
  var TERRAIN_DATA = DATA.terrain || {};
  var SCHEMA_DATA = DATA.schema || {};

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function switchTab(tabId, fromHash) {
    var btns = Array.from(document.querySelectorAll('.tab-btn'));
    var panes = Array.from(document.querySelectorAll('.tab-pane'));

    btns.forEach(function (btn) {
      var isTarget = btn.getAttribute('data-tab') === tabId;
      btn.classList.toggle('active', isTarget);
      btn.setAttribute('aria-selected', isTarget ? 'true' : 'false');
      btn.setAttribute('tabindex', isTarget ? '0' : '-1');
    });

    panes.forEach(function (pane) {
      var isTarget = pane.id === 'pane-' + tabId;
      pane.classList.toggle('active', isTarget);
      pane.hidden = !isTarget;
      pane.setAttribute('tabindex', isTarget ? '0' : '-1');
    });

    if (!fromHash) {
      try {
        history.replaceState(null, '', '#' + tabId);
      } catch (_err) {
        // Ignore history restrictions in sandboxed viewers.
      }
    }
  }

  function activateHashTab() {
    var h = (window.location.hash || '').replace(/^#/, '');
    if (h && document.getElementById('pane-' + h)) {
      switchTab(h, true);
    }
  }

  function renderAxes() {
    var tbody = document.getElementById('axes-table-body');
    if (tbody) {
      tbody.replaceChildren();
      (AXES_DATA.axes || []).forEach(function (a) {
        var tr = el('tr');
        var tdAxis = el('td');
        tdAxis.appendChild(el('strong', null, a.axis));
        var tdFormula = el('td');
        tdFormula.appendChild(el('code', 'code-chip', a.formula));
        var tdRange = el('td', 'mono-sm', a.range);
        var tdInterp = el('td', 'muted-sm', a.interpretation);
        tr.appendChild(tdAxis);
        tr.appendChild(tdFormula);
        tr.appendChild(tdRange);
        tr.appendChild(tdInterp);
        tbody.appendChild(tr);
      });
    }

    var terrainBody = document.getElementById('terrain-table-body');
    if (terrainBody && TERRAIN_DATA.interpolation) {
      terrainBody.replaceChildren();

      var trIdw = el('tr');
      var tdIdwM = el('td');
      tdIdwM.appendChild(el('strong', null, TERRAIN_DATA.interpolation.method));
      var tdIdwF = el('td');
      tdIdwF.appendChild(el('code', 'mono', TERRAIN_DATA.interpolation.formula));
      tdIdwF.appendChild(
        document.createTextNode(' (p=' + TERRAIN_DATA.interpolation.default_power + ')')
      );
      var tdIdwA = el(
        'td',
        'muted-sm',
        'Continuous elevation surface generation from discrete mark points.'
      );
      trIdw.appendChild(tdIdwM);
      trIdw.appendChild(tdIdwF);
      trIdw.appendChild(tdIdwA);
      terrainBody.appendChild(trIdw);

      var trCon = el('tr');
      var tdConM = el('td');
      tdConM.appendChild(el('strong', null, TERRAIN_DATA.contours.method));
      var tdConF = el(
        'td',
        null,
        'Interval: ' +
          TERRAIN_DATA.contours.interval_units +
          ' units, Levels: ' +
          (TERRAIN_DATA.contours.levels || []).join(', ')
      );
      var tdConA = el(
        'td',
        'muted-sm',
        'Isoline topological boundary extraction across the manifold.'
      );
      trCon.appendChild(tdConM);
      trCon.appendChild(tdConF);
      trCon.appendChild(tdConA);
      terrainBody.appendChild(trCon);

      var trHill = el('tr');
      var tdHillM = el('td');
      tdHillM.appendChild(el('strong', null, 'Hillshade Illumination'));
      var tdHillF = el(
        'td',
        null,
        'Azimuth: ' +
          TERRAIN_DATA.hillshade.azimuth_deg +
          '°, Altitude: ' +
          TERRAIN_DATA.hillshade.altitude_deg +
          '°'
      );
      var tdHillA = el('td', 'muted-sm', '3D directional solar shading for depth perception.');
      trHill.appendChild(tdHillM);
      trHill.appendChild(tdHillF);
      trHill.appendChild(tdHillA);
      terrainBody.appendChild(trHill);
    }
  }

  function renderCatalog() {
    var tbody = document.getElementById('catalog-table-body');
    if (!tbody) return;
    tbody.replaceChildren();

    MARKS_DATA.forEach(function (m) {
      var s = m.scores;
      var scoreStr =
        s.perspective +
        '/' +
        s.inversion +
        '/' +
        s.composition +
        '/' +
        s.decomposition +
        '/' +
        s.recursion +
        '/' +
        s.systems;

      var tr = el('tr');

      var tdId = el('td');
      var strong = el('strong');
      strong.appendChild(el('code', 'mono', m.id));
      tdId.appendChild(strong);

      var tdKind = el('td');
      tdKind.appendChild(el('span', 'badge badge-forest', m.kind));

      var tdScores = el('td', 'mono-sm', scoreStr);
      var tdX = el('td', 'coord-x', m.computed.x);
      var tdY = el('td', 'coord-y', m.computed.y);
      var tdZ = el('td', 'coord-z', m.computed.topology_index);
      var tdProv = el('td', 'muted-sm', m.provenance.rater + ' (' + m.provenance.asOf + ')');

      tr.appendChild(tdId);
      tr.appendChild(tdKind);
      tr.appendChild(tdScores);
      tr.appendChild(tdX);
      tr.appendChild(tdY);
      tr.appendChild(tdZ);
      tr.appendChild(tdProv);
      tbody.appendChild(tr);
    });
  }

  function drawCanvas(activeX, activeY, activeZ) {
    var canvas = document.getElementById('manifold-canvas');
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var w = canvas.width;
    var h = canvas.height;

    ctx.clearRect(0, 0, w, h);

    ctx.strokeStyle = '#1d3326';
    ctx.lineWidth = 1;
    for (var gx = 0; gx <= w; gx += 80) {
      ctx.beginPath();
      ctx.moveTo(gx, 0);
      ctx.lineTo(gx, h);
      ctx.stroke();
    }
    for (var gy = 0; gy <= h; gy += 40) {
      ctx.beginPath();
      ctx.moveTo(0, gy);
      ctx.lineTo(w, gy);
      ctx.stroke();
    }

    ctx.strokeStyle = '#325d45';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(w / 2, 0);
    ctx.lineTo(w / 2, h);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, h / 2);
    ctx.lineTo(w, h / 2);
    ctx.stroke();

    MARKS_DATA.forEach(function (m) {
      var cx = w / 2 + m.computed.x * 3.5;
      var cy = h / 2 - m.computed.y * 1.5;

      ctx.fillStyle = '#68d391';
      ctx.beginPath();
      ctx.arc(cx, cy, 6, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#a7f3d0';
      ctx.font = '10px monospace';
      ctx.fillText(m.name, cx + 9, cy + 3);
    });

    if (activeX !== undefined) {
      var acx = w / 2 + activeX * 3.5;
      var acy = h / 2 - activeY * 1.5;

      ctx.fillStyle = '#fbbf24';
      ctx.beginPath();
      ctx.arc(acx, acy, 8, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#fde68a';
      ctx.font = 'bold 11px monospace';
      ctx.fillText('Active Mark (TI: ' + activeZ + ')', acx + 12, acy + 4);
    }
  }

  function updateCalculator() {
    var ids = ['perspective', 'inversion', 'composition', 'decomposition', 'recursion', 'systems'];
    var vals = {};
    ids.forEach(function (k) {
      var rng = document.getElementById('rng-' + k);
      var lbl = document.getElementById('lbl-' + k);
      var v = rng ? parseInt(rng.value, 10) : 0;
      vals[k] = v;
      if (lbl) lbl.textContent = String(v);
    });

    var p = vals.perspective;
    var i = vals.inversion;
    var c = vals.composition;
    var d = vals.decomposition;
    var r = vals.recursion;
    var s = vals.systems;

    var x = c - d;
    var y = p - i;
    var topology = Math.round(p * 0.12 + i * 0.12 + c * 0.18 + d * 0.18 + r * 0.18 + s * 0.22);

    var sp = {
      scores: {
        perspective: p,
        inversion: i,
        composition: c,
        decomposition: d,
        recursion: r,
        systems: s,
        topology: topology,
      },
      space_point: {
        x: x,
        y: y,
        z: topology,
      },
      normalized_coordinates: {
        u: Math.round(((x + 100) / 200) * 1000) / 1000,
        v: Math.round(((y + 100) / 200) * 1000) / 1000,
      },
      provenance: {
        status: 'synthetic',
        asOf: new Date().toISOString(),
      },
    };

    var out = document.getElementById('spacepoint-output');
    if (out) out.textContent = JSON.stringify(sp, null, 2);
    drawCanvas(x, y, topology);
  }

  function copySpacePoint() {
    var out = document.getElementById('spacepoint-output');
    var status = document.getElementById('copy-status');
    var text = out ? out.textContent || '' : '';
    if (!navigator.clipboard || !navigator.clipboard.writeText) {
      if (status) status.textContent = 'Clipboard unavailable';
      return;
    }
    navigator.clipboard
      .writeText(text)
      .then(function () {
        if (status) status.textContent = 'Copied!';
      })
      .catch(function () {
        if (status) status.textContent = 'Copy failed';
      });
  }

  function bindEvents() {
    var tabBtns = Array.from(document.querySelectorAll('.tab-btn'));
    tabBtns.forEach(function (btn, idx) {
      btn.addEventListener('click', function () {
        var tabId = btn.getAttribute('data-tab');
        if (tabId) switchTab(tabId, false);
      });
      btn.addEventListener('keydown', function (ev) {
        var nextIdx = idx;
        if (ev.key === 'ArrowRight') nextIdx = (idx + 1) % tabBtns.length;
        else if (ev.key === 'ArrowLeft') nextIdx = (idx - 1 + tabBtns.length) % tabBtns.length;
        else if (ev.key === 'Home') nextIdx = 0;
        else if (ev.key === 'End') nextIdx = tabBtns.length - 1;
        else return;
        ev.preventDefault();
        var nextBtn = tabBtns[nextIdx];
        nextBtn.focus();
        var nextTab = nextBtn.getAttribute('data-tab');
        if (nextTab) switchTab(nextTab, false);
      });
    });

    window.addEventListener('hashchange', activateHashTab);

    ['perspective', 'inversion', 'composition', 'decomposition', 'recursion', 'systems'].forEach(
      function (k) {
        var rng = document.getElementById('rng-' + k);
        if (rng) rng.addEventListener('input', updateCalculator);
      }
    );

    var copyBtn = document.getElementById('copy-spacepoint-btn');
    if (copyBtn) copyBtn.addEventListener('click', copySpacePoint);
  }

  window.addEventListener('DOMContentLoaded', function () {
    renderAxes();
    renderCatalog();
    updateCalculator();
    var schemaEl = document.getElementById('space-schema-preview');
    if (schemaEl) schemaEl.textContent = JSON.stringify(SCHEMA_DATA, null, 2);
    bindEvents();
    activateHashTab();
  });
})();
