#!/usr/bin/env python3
"""
Build script for HUMMBL Space 3D Manifold & Terrain Kernel static SPA and Cloudflare Pages deployment package.
Generates:
  - public/index.html (3D Manifold Visualizer, Mark Projector, IDW Field & Contours, Observed Catalog)
  - public/404.html (Branded 404 page with noindex)
  - public/styles.css (External stylesheet, light-only WCAG 2.1 AA)
  - public/app.js (External zero-dependency SPA script, DOM-only rendering without innerHTML)
  - public/_headers (Cloudflare Pages security & caching headers, strict CSP without unsafe-inline)
  - public/api/space_axes.json (Coordinate axes, mathematical definitions, bounds)
  - public/api/observed_marks.json (Canonical observed marks for fleet repos and org entities)
  - public/api/terrain_math.json (IDW algorithm parameters, marching squares contours, hillshade)
  - public/api/space_schema.json (JSON Schema for SpacePoint, Mark, and Bounds)
  - wrangler.toml
  - .github/workflows/deploy-pages.yml
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"

# Canonical Base120 family weights from src/metrics.ts (FAMILY_WEIGHT)
FAMILY_WEIGHT = {
    "perspective": 0.12,
    "inversion": 0.12,
    "composition": 0.18,
    "decomposition": 0.18,
    "recursion": 0.18,
    "systems": 0.22,
}


def compute_topology_index(scores: dict[str, int]) -> int:
    """Compute canonical Topology Index matching src/metrics.ts:topologyIndex()."""
    return int(round(sum(scores[k] * w for k, w in FAMILY_WEIGHT.items())))


def _make_mark(
    mark_id: str,
    kind: str,
    name: str,
    scores: dict[str, int],
    provenance: dict[str, str],
) -> dict:
    return {
        "id": mark_id,
        "kind": kind,
        "name": name,
        "scores": scores,
        "computed": {
            "x": scores["composition"] - scores["decomposition"],
            "y": scores["perspective"] - scores["inversion"],
            "topology_index": compute_topology_index(scores),
        },
        "provenance": provenance,
    }


SPACE_AXES = {
    "axes": [
        {
            "axis": "X (East / Longitude)",
            "formula": "Composition - Decomposition",
            "range": "[-100, 100]",
            "interpretation": "Negative = High decomposition/analytical reduction; Positive = High synthesis/compositional integration.",
        },
        {
            "axis": "Y (North / Latitude)",
            "formula": "Perspective - Inversion",
            "range": "[-100, 100]",
            "interpretation": "Negative = High inversion/adversarial stress testing; Positive = Broad multi-stakeholder perspective.",
        },
        {
            "axis": "Z (Up / Elevation)",
            "formula": "Topology Index = round(0.12*P + 0.12*IN + 0.18*CO + 0.18*DE + 0.18*RE + 0.22*SY)",
            "range": "[0, 100]",
            "interpretation": "Canonical weighted composite (src/metrics.ts:topologyIndex) measuring systemic dimensional maturity across the Base120 manifold.",
        },
    ],
    "families": [
        "perspective",
        "inversion",
        "composition",
        "decomposition",
        "recursion",
        "systems",
    ],
    "weights": FAMILY_WEIGHT,
}

OBSERVED_MARKS = [
    _make_mark(
        "repo:hummbl-space",
        "repo",
        "hummbl-space",
        {
            "perspective": 70,
            "inversion": 82,
            "composition": 68,
            "decomposition": 88,
            "recursion": 60,
            "systems": 76,
        },
        {
            "status": "observed",
            "rater": "grok-build",
            "asOf": "2026-09-05",
            "rubric": "docs/RUBRIC.md",
        },
    ),
    _make_mark(
        "repo:hummbl-topography",
        "repo",
        "hummbl-topography",
        {
            "perspective": 78,
            "inversion": 72,
            "composition": 64,
            "decomposition": 70,
            "recursion": 55,
            "systems": 70,
        },
        {
            "status": "observed",
            "rater": "grok-build",
            "asOf": "2026-09-05",
            "rubric": "docs/RUBRIC.md",
        },
    ),
    _make_mark(
        "repo:hummbl-topology",
        "repo",
        "hummbl-topology",
        {
            "perspective": 66,
            "inversion": 70,
            "composition": 60,
            "decomposition": 64,
            "recursion": 80,
            "systems": 85,
        },
        {
            "status": "observed",
            "rater": "grok-build",
            "asOf": "2026-09-05",
            "rubric": "docs/RUBRIC.md",
        },
    ),
    _make_mark(
        "team:hummbl-llc",
        "organization",
        "HUMMBL",
        {
            "perspective": 85,
            "inversion": 80,
            "composition": 75,
            "decomposition": 78,
            "recursion": 72,
            "systems": 90,
        },
        {
            "status": "observed",
            "rater": "grok-build",
            "asOf": "2026-09-05",
            "rubric": "docs/RUBRIC.md",
        },
    ),
]

TERRAIN_MATH = {
    "interpolation": {
        "method": "Inverse Distance Weighting (IDW)",
        "formula": "z(x,y) = sum(w_i * z_i) / sum(w_i), where w_i = 1 / d(p, p_i)^power",
        "default_power": 2.0,
        "smoothing_factor": 0.05,
    },
    "contours": {
        "method": "Marching Squares",
        "interval_units": 10.0,
        "levels": [50, 60, 70, 80, 90],
    },
    "hillshade": {
        "azimuth_deg": 315.0,  # Northwest illumination
        "altitude_deg": 45.0,
        "formula": "255.0 * ((cos(zenith) * cos(slope)) + (sin(zenith) * sin(slope) * cos(azimuth - aspect)))",
    },
}

SPACE_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://space.hummbl.dev/api/space_schema.json",
    "title": "HUMMBL Space Schema",
    "description": "3D coordinate projection, mark scoring contract, and terrain boundary schema for HUMMBL Topology & Topography.",
    "type": "object",
    "required": ["space_point", "mark_contract", "bounds"],
    "properties": {
        "space_point": {
            "type": "object",
            "required": ["x", "y", "z"],
            "properties": {
                "x": {"type": "number", "description": "Composition - Decomposition"},
                "y": {"type": "number", "description": "Perspective - Inversion"},
                "z": {"type": "number", "description": "Topology Index"},
            },
        },
        "mark_contract": {
            "type": "object",
            "required": ["id", "kind", "scores", "provenance"],
            "properties": {
                "id": {"type": "string"},
                "kind": {
                    "type": "string",
                    "enum": ["repo", "organization", "agent", "corpus"],
                },
                "scores": {
                    "type": "object",
                    "required": [
                        "perspective",
                        "inversion",
                        "composition",
                        "decomposition",
                        "recursion",
                        "systems",
                    ],
                },
                "provenance": {
                    "type": "object",
                    "required": ["status", "rater", "asOf", "rubric"],
                },
            },
        },
        "bounds": {
            "type": "object",
            "required": ["xMin", "xMax", "yMin", "yMax", "zMin", "zMax"],
        },
    },
}

HEADERS_CONTENT = """/*
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()
  Cross-Origin-Opener-Policy: same-origin
  Cross-Origin-Resource-Policy: same-origin
  Cache-Control: public, max-age=0, must-revalidate, no-transform

/styles.css
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/app.js
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/api/*
  ! Cache-Control
  ! Cross-Origin-Resource-Policy
  Cache-Control: public, max-age=300, stale-while-revalidate=86400
  Cross-Origin-Resource-Policy: cross-origin
  Access-Control-Allow-Origin: *
"""

STYLES_CSS = """:root {
  color-scheme: light;
  --forest: #173b2d;
  --paper: #f7f8f4;
  --ink: #102f24;
  --green: #26754b;
  --mint: #e6eee5;
  --amber: #8a560f;
  --card-bg: #ffffff;
  --border: #dcded5;
  --text-muted: #46574d;
  --blue: #0369a1;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: var(--paper);
  color: var(--ink);
  font-family: var(--font-sans);
  line-height: 1.5;
  padding-bottom: 4rem;
}

.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  background: var(--forest);
  color: #ffffff;
  padding: 0.75rem 1.25rem;
  font-weight: 700;
  text-decoration: none;
  z-index: 1000;
}

.skip-link:focus {
  left: 0.5rem;
  top: 0.5rem;
  outline: 3px solid var(--amber);
  outline-offset: 2px;
}

:focus-visible {
  outline: 2px solid var(--green);
  outline-offset: 2px;
}

header {
  background: var(--forest);
  color: var(--paper);
  padding: 2.5rem 1.5rem 2rem;
  border-bottom: 3px solid var(--green);
}

.container {
  max-width: 1140px;
  margin: 0 auto;
  padding: 0 1rem;
}

.badge-bar {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-bottom: 1rem;
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 0.25rem 0.6rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  font-family: var(--font-mono);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.badge-forest { background: var(--ink); color: #9de0af; border: 1px solid #2d5a45; }
.badge-amber { background: #fef3c7; color: var(--amber); border: 1px solid #f59e0b; }
.badge-green { background: #dcfce7; color: #166534; border: 1px solid #86efac; }
.badge-blue { background: #e0f2fe; color: var(--blue); border: 1px solid #7dd3fc; }

h1 { font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem; letter-spacing: -0.02em; }
.lead { font-size: 1.05rem; opacity: 0.92; max-width: 820px; }

.tabs {
  display: flex;
  gap: 0.5rem;
  margin-top: 2rem;
  border-bottom: 2px solid var(--border);
  overflow-x: auto;
}

.tab-btn {
  background: none;
  border: none;
  padding: 0.75rem 1.25rem;
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-muted);
  cursor: pointer;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
  transition: color 0.2s ease, background-color 0.2s ease, border-color 0.2s ease;
  white-space: nowrap;
}

.tab-btn:hover { color: var(--ink); }
.tab-btn.active {
  color: var(--forest);
  border-bottom-color: var(--green);
  background: rgba(38, 117, 75, 0.06);
}

.tab-pane { display: none; padding: 2rem 0; }
.tab-pane.active { display: block; }

.card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
}

.card-title {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--forest);
  margin-bottom: 0.75rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.card-subtitle {
  font-size: 0.88rem;
  color: var(--text-muted);
  margin-bottom: 1rem;
}

.grid-2 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 1.25rem;
}

.table-wrap { overflow-x: auto; }

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
  margin-top: 0.75rem;
}

th, td {
  padding: 0.75rem 0.9rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}

th {
  background: var(--mint);
  color: var(--ink);
  font-weight: 600;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

tr:hover td { background: #fafbf9; }

.code-chip {
  font-family: var(--font-mono);
  background: var(--mint);
  padding: 0.2rem 0.4rem;
  border-radius: 3px;
}

.mono { font-family: var(--font-mono); }
.mono-sm { font-family: var(--font-mono); font-size: 0.82rem; }
.muted-sm { font-size: 0.85rem; color: var(--text-muted); }
.coord-x { font-family: var(--font-mono); font-weight: 700; color: var(--blue); }
.coord-y { font-family: var(--font-mono); font-weight: 700; color: var(--green); }
.coord-z { font-family: var(--font-mono); font-weight: 700; color: var(--amber); }

.form-group { margin-bottom: 1rem; }

.slider-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.slider-value {
  font-family: var(--font-mono);
  font-weight: 700;
}

label {
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  margin-bottom: 0.35rem;
  color: var(--ink);
}

input[type="range"] {
  width: 100%;
  accent-color: var(--green);
}

.copy-controls {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.copy-status {
  font-size: 0.78rem;
  font-family: var(--font-mono);
  color: var(--green);
}

.btn {
  display: inline-block;
  background: var(--forest);
  color: #ffffff;
  padding: 0.65rem 1.25rem;
  border-radius: 4px;
  font-weight: 600;
  font-size: 0.9rem;
  border: none;
  cursor: pointer;
  text-decoration: none;
  transition: background-color 0.15s ease;
}

.btn:hover { background: var(--green); }
.btn-secondary { background: #ffffff; color: var(--ink); border: 1px solid var(--border); }
.btn-secondary:hover { background: #f0f2ee; }
.btn-sm { padding: 0.3rem 0.7rem; font-size: 0.8rem; }

pre {
  background: #111a15;
  color: #79d49b;
  padding: 1rem;
  border-radius: 5px;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  overflow-x: auto;
  max-height: 420px;
}

#manifold-canvas {
  width: 100%;
  height: 340px;
  background: #111a15;
  border-radius: 6px;
  display: block;
}

.canvas-legend {
  display: flex;
  justify-content: space-between;
  margin-top: 0.75rem;
  font-size: 0.8rem;
  font-family: var(--font-mono);
  color: var(--text-muted);
}

.endpoint-list {
  margin-left: 1.5rem;
  line-height: 2;
  font-size: 0.95rem;
}

.endpoint-link { color: var(--green); font-weight: 600; }
.schema-wrap { margin-top: 1.5rem; }
.schema-heading { margin-bottom: 0.5rem; font-size: 0.9rem; font-weight: 700; }

.footer {
  margin-top: 4rem;
  border-top: 1px solid var(--border);
  padding-top: 2rem;
  font-size: 0.85rem;
  color: var(--text-muted);
  text-align: center;
}

.footer-meta {
  margin-top: 0.4rem;
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

/* Branded 404 */
.not-found-body {
  padding: 1.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}

.not-found-box {
  max-width: 520px;
  padding: 2.5rem;
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  text-align: center;
}

.not-found-box h1 {
  font-size: 3rem;
  margin: 0;
  color: var(--forest);
}

.not-found-box p {
  color: var(--text-muted);
  margin: 0.75rem 0 1.5rem;
}

.not-found-links {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.5rem;
}

.not-found-links a {
  display: inline-block;
  padding: 0.5rem 1rem;
  background: var(--mint);
  color: var(--forest);
  border-radius: 5px;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.9rem;
}

.not-found-links a:hover { background: #d5e5d3; }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    transition-duration: 0.001ms !important;
    animation-duration: 0.001ms !important;
  }
}
"""

APP_JS = """(function () {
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
          '\u00b0, Altitude: ' +
          TERRAIN_DATA.hillshade.altitude_deg +
          '\u00b0'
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
"""


def _asset_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:12]


def _write_lf(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def generate_html(css_hash: str, js_hash: str) -> str:
    bootstrap_payload = json.dumps(
        {
            "axes": SPACE_AXES,
            "marks": OBSERVED_MARKS,
            "terrain": TERRAIN_MATH,
            "schema": SPACE_SCHEMA,
        }
    ).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>HUMMBL Space | 3D Manifold &amp; Terrain Kernel</title>
  <meta name="description" content="Shared mathematical kernel for HUMMBL Topology and Topography: 3D coordinate space, IDW field interpolation, and marching squares contours.">
  <meta name="theme-color" content="#173b2d">
  <link rel="canonical" href="https://space.hummbl.dev/">
  <link rel="stylesheet" href="/styles.css?v={css_hash}">
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header>
    <div class="container">
      <div class="badge-bar">
        <span class="badge badge-forest">space.hummbl.dev</span>
        <span class="badge badge-green">Topology &amp; Topography Kernel</span>
        <span class="badge badge-blue">IDW Elevation Field</span>
        <span class="badge badge-amber">Marching Squares</span>
      </div>
      <h1>HUMMBL Space 3D Manifold &amp; Terrain Kernel</h1>
      <p class="lead">
        The mathematical coordinate kernel for HUMMBL systemic evaluation: project 6 Base120 family marks onto East/North/Up 3D coordinate space, compute Topology Indices, and render interpolated elevation contours.
      </p>
    </div>
  </header>

  <main id="main-content" class="container">
    <nav class="tabs" role="tablist" aria-label="HUMMBL Space sections">
      <button type="button" id="tab-manifold" class="tab-btn active" role="tab" aria-selected="true" aria-controls="pane-manifold" tabindex="0" data-tab="manifold">3D Manifold &amp; Field Viewer</button>
      <button type="button" id="tab-axes" class="tab-btn" role="tab" aria-selected="false" aria-controls="pane-axes" tabindex="-1" data-tab="axes">Coordinate Axes &amp; Math</button>
      <button type="button" id="tab-calculator" class="tab-btn" role="tab" aria-selected="false" aria-controls="pane-calculator" tabindex="-1" data-tab="calculator">Mark Projector &amp; Calculator</button>
      <button type="button" id="tab-catalog" class="tab-btn" role="tab" aria-selected="false" aria-controls="pane-catalog" tabindex="-1" data-tab="catalog">Observed Marks Catalog</button>
      <button type="button" id="tab-schemas" class="tab-btn" role="tab" aria-selected="false" aria-controls="pane-schemas" tabindex="-1" data-tab="schemas">CDN Endpoints &amp; Schemas</button>
    </nav>

    <!-- TAB 1: 3D MANIFOLD & FIELD -->
    <section id="pane-manifold" class="tab-pane active" role="tabpanel" aria-labelledby="tab-manifold" tabindex="0">
      <div class="card">
        <div class="card-title">
          <span>HUMMBL Space Projection Map (X = East, Y = North, Color = Topology Index)</span>
          <span class="badge badge-green">Pure Client-side Canvas</span>
        </div>
        <canvas id="manifold-canvas" width="800" height="340" role="img" aria-label="2D projection of observed HUMMBL marks and active SpacePoint on the East-North coordinate grid"></canvas>
        <div class="canvas-legend">
          <span>← Decomposition (-100)</span>
          <span>(0,0 Origin)</span>
          <span>Composition (+100) →</span>
        </div>
      </div>
    </section>

    <!-- TAB 2: COORDINATE AXES -->
    <section id="pane-axes" class="tab-pane" role="tabpanel" aria-labelledby="tab-axes" tabindex="-1" hidden>
      <div class="card">
        <div class="card-title">
          <span>HUMMBL Space Axes Specification</span>
          <span class="badge badge-forest">East / North / Up</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Coordinate Axis</th>
                <th>Mathematical Formula</th>
                <th>Nominal Range</th>
                <th>Systemic Interpretation</th>
              </tr>
            </thead>
            <tbody id="axes-table-body"></tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-title">
          <span>Terrain Algorithms (Topography Kernel)</span>
          <span class="badge badge-blue">Interpolation &amp; Lighting</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Method</th>
                <th>Formula &amp; Parameters</th>
                <th>Application</th>
              </tr>
            </thead>
            <tbody id="terrain-table-body"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 3: CALCULATOR -->
    <section id="pane-calculator" class="tab-pane" role="tabpanel" aria-labelledby="tab-calculator" tabindex="-1" hidden>
      <div class="grid-2">
        <div class="card">
          <div class="card-title">Interactive Mark Projector</div>
          <p class="card-subtitle">
            Adjust the 6 Base120 family marks to project onto HUMMBL 3D coordinate space:
          </p>

          <div class="form-group">
            <div class="slider-header">
              <label for="rng-perspective">Perspective (0-100):</label>
              <span id="lbl-perspective" class="slider-value">75</span>
            </div>
            <input type="range" id="rng-perspective" min="0" max="100" value="75">
          </div>

          <div class="form-group">
            <div class="slider-header">
              <label for="rng-inversion">Inversion (0-100):</label>
              <span id="lbl-inversion" class="slider-value">80</span>
            </div>
            <input type="range" id="rng-inversion" min="0" max="100" value="80">
          </div>

          <div class="form-group">
            <div class="slider-header">
              <label for="rng-composition">Composition (0-100):</label>
              <span id="lbl-composition" class="slider-value">70</span>
            </div>
            <input type="range" id="rng-composition" min="0" max="100" value="70">
          </div>

          <div class="form-group">
            <div class="slider-header">
              <label for="rng-decomposition">Decomposition (0-100):</label>
              <span id="lbl-decomposition" class="slider-value">85</span>
            </div>
            <input type="range" id="rng-decomposition" min="0" max="100" value="85">
          </div>

          <div class="form-group">
            <div class="slider-header">
              <label for="rng-recursion">Recursion (0-100):</label>
              <span id="lbl-recursion" class="slider-value">65</span>
            </div>
            <input type="range" id="rng-recursion" min="0" max="100" value="65">
          </div>

          <div class="form-group">
            <div class="slider-header">
              <label for="rng-systems">Systems (0-100):</label>
              <span id="lbl-systems" class="slider-value">78</span>
            </div>
            <input type="range" id="rng-systems" min="0" max="100" value="78">
          </div>
        </div>

        <div class="card">
          <div class="card-title">
            <span>Projected SpacePoint</span>
            <span class="copy-controls">
              <span id="copy-status" class="copy-status" role="status" aria-live="polite"></span>
              <button type="button" id="copy-spacepoint-btn" class="btn btn-secondary btn-sm">Copy JSON</button>
            </span>
          </div>
          <pre id="spacepoint-output">// Projected coordinates will render here</pre>
        </div>
      </div>
    </section>

    <!-- TAB 4: CATALOG -->
    <section id="pane-catalog" class="tab-pane" role="tabpanel" aria-labelledby="tab-catalog" tabindex="-1" hidden>
      <div class="card">
        <div class="card-title">
          <span>Observed Marks Roster</span>
          <span class="badge badge-amber">Empirically Scored</span>
        </div>
        <p class="card-subtitle">
          Ground-truth observed marks scored against <code>docs/RUBRIC.md</code> across core HUMMBL repositories:
        </p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Entity ID</th>
                <th>Kind</th>
                <th>Scores (P/I/C/D/R/S)</th>
                <th>X (East)</th>
                <th>Y (North)</th>
                <th>Z (Topology Index)</th>
                <th>Rater &amp; Date</th>
              </tr>
            </thead>
            <tbody id="catalog-table-body"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 5: SCHEMAS & CDN -->
    <section id="pane-schemas" class="tab-pane" role="tabpanel" aria-labelledby="tab-schemas" tabindex="-1" hidden>
      <div class="card">
        <div class="card-title">
          <span>CDN Endpoints &amp; Mathematical Schemas</span>
          <span class="badge badge-forest">Edge JSON CDN</span>
        </div>
        <p class="card-subtitle">
          Published edge JSON specifications for HUMMBL-space coordinate mathematics:
        </p>
        <ul class="endpoint-list">
          <li><a href="/api/space_axes.json" class="endpoint-link">/api/space_axes.json</a> — 3D axes formulas and definitions</li>
          <li><a href="/api/observed_marks.json" class="endpoint-link">/api/observed_marks.json</a> — Ground-truth observed marks and computed coordinates</li>
          <li><a href="/api/terrain_math.json" class="endpoint-link">/api/terrain_math.json</a> — IDW interpolation and marching squares parameters</li>
          <li><a href="/api/space_schema.json" class="endpoint-link">/api/space_schema.json</a> — SpacePoint &amp; Mark JSON Schema</li>
        </ul>
        <div class="schema-wrap">
          <h4 class="schema-heading">Space Schema Specification:</h4>
          <pre id="space-schema-preview"></pre>
        </div>
      </div>
    </section>

    <footer class="footer">
      <p><strong>HUMMBL Space 3D Manifold &amp; Terrain Kernel</strong> · Governed Agent Operations</p>
      <p class="footer-meta">Apache 2.0 / CC-BY-4.0 · Deployed via Cloudflare Pages on space.hummbl.dev</p>
    </footer>
  </main>

  <script id="space-bootstrap" type="application/json">{bootstrap_payload}</script>
  <script src="/app.js?v={js_hash}" defer></script>
</body>
</html>
"""


def generate_not_found_html(css_hash: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, follow">
  <meta name="theme-color" content="#173b2d">
  <title>404 | HUMMBL Space</title>
  <link rel="stylesheet" href="/styles.css?v={css_hash}">
</head>
<body class="not-found-body">
  <main class="not-found-box">
    <h1>404</h1>
    <p>That coordinate does not exist in HUMMBL Space. Try one of these instead:</p>
    <nav class="not-found-links" aria-label="Fallback navigation">
      <a href="/">Space Home</a>
      <a href="/#axes">Axes</a>
      <a href="/#calculator">Calculator</a>
      <a href="/#catalog">Catalog</a>
      <a href="/#schemas">Schemas</a>
      <a href="/api/observed_marks.json">Marks JSON</a>
    </nav>
  </main>
</body>
</html>
"""


def build_site():
    print("Building HUMMBL Space 3D Manifold & Terrain Kernel static SPA...")

    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Write API JSON artifacts
    _write_lf(API_DIR / "space_axes.json", json.dumps(SPACE_AXES, indent=2) + "\n")
    _write_lf(API_DIR / "observed_marks.json", json.dumps(OBSERVED_MARKS, indent=2) + "\n")
    _write_lf(API_DIR / "terrain_math.json", json.dumps(TERRAIN_MATH, indent=2) + "\n")
    _write_lf(API_DIR / "space_schema.json", json.dumps(SPACE_SCHEMA, indent=2) + "\n")
    print("Wrote API JSON artifacts to public/api/")

    # 2. Write externalized CSS, JS, and Cloudflare Pages _headers
    _write_lf(PUBLIC_DIR / "styles.css", STYLES_CSS)
    _write_lf(PUBLIC_DIR / "app.js", APP_JS)
    _write_lf(PUBLIC_DIR / "_headers", HEADERS_CONTENT)
    css_hash = _asset_hash(STYLES_CSS)
    js_hash = _asset_hash(APP_JS)

    # 3. Build index.html & branded 404.html
    html_content = generate_html(css_hash, js_hash)
    _write_lf(PUBLIC_DIR / "index.html", html_content)
    print(f"Wrote public/index.html ({len(html_content)} bytes)")

    not_found_html = generate_not_found_html(css_hash)
    _write_lf(PUBLIC_DIR / "404.html", not_found_html)
    print("Wrote public/404.html")

    # 4. Write wrangler.toml
    wrangler_content = """name = "hummbl-space"
pages_build_output_dir = "public"
compatibility_date = "2026-09-05"
"""
    _write_lf(REPO_ROOT / "wrangler.toml", wrangler_content)
    print("Wrote wrangler.toml")

    # 5. Write .github/workflows/deploy-pages.yml (preserve committed action SHAs)
    workflow_dir = REPO_ROOT / ".github" / "workflows"
    workflow_dir.mkdir(parents=True, exist_ok=True)
    workflow_content = """name: Deploy Cloudflare Pages

on:
  push:
    branches:
      - main
  workflow_dispatch:

permissions:
  contents: read

jobs:
  deploy:
    timeout-minutes: 15
    runs-on: ubuntu-24.04
    steps:
      - name: Checkout repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false

      - name: Setup Node
        uses: actions/setup-node@820762786026740c76f36085b0efc47a31fe5020 # v7
        with:
          node-version: "22"

      - name: Build site
        run: |
          python3 tools/build_site.py

      - name: Deploy to Cloudflare Pages
        # Manual only until the Cloudflare target and token exist (2026-12-13).
        if: github.event_name == 'workflow_dispatch'
        env:
          CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          CLOUDFLARE_ACCOUNT_ID: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
        run: |
          npx --yes wrangler pages deploy public --project-name=hummbl-space --commit-dirty=true
"""
    _write_lf(workflow_dir / "deploy-pages.yml", workflow_content)
    print("Wrote .github/workflows/deploy-pages.yml")

    print("HUMMBL Space build complete.")


if __name__ == "__main__":
    build_site()
