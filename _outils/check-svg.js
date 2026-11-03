#!/usr/bin/env node
// Double vérification des schémas SVG du vault.
//
//   node _outils/check-svg.js                     # tous les **/assets/*.svg
//   node _outils/check-svg.js chemin/a.svg ...    # fichiers précis
//   node _outils/check-svg.js --png <dossier>     # + un rendu PNG par schéma, pour l'œil
//
// Chaque SVG est rendu dans Chromium (Playwright) et analysé dans le navigateur, avec les
// vraies métriques de police. Défauts détectés :
//   - espaces de début ou multiples, supprimés au rendu (indentation perdue) ;
//   - texte hors du canevas ;
//   - deux textes qui se chevauchent ;
//   - texte à cheval sur le bord d'un cadre (déborde de sa boîte) ;
//   - texte collé au bord intérieur de sa boîte (marge < 4) ;
//   - icône (<use>) qui touche un texte ;
//   - trait ou flèche qui traverse un texte, ou une boîte qui n'est ni son départ ni son arrivée ;
//   - trait, flèche ou texte masqué par une forme pleine dessinée APRÈS lui ;
//   - flèche qui s'enfonce dans la boîte qu'elle vise ;
//   - référence cassée (url(#id) ou href="#id" sans cible).
// Code de sortie 1 s'il reste un défaut.

const fs = require('fs');
const path = require('path');
// playwright installé localement ou globalement (npm i -g playwright)
function loadPlaywright() {
  try { return require('playwright'); } catch (e) {
    const root = require('child_process').execSync('npm root -g').toString().trim();
    return require(require('path').join(root, 'playwright'));
  }
}
const { chromium } = loadPlaywright();

function listSvgs(dir) {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.')) continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...listSvgs(p));
    else if (e.name.endsWith('.svg') && path.basename(dir) === 'assets') out.push(p);
  }
  return out.sort();
}

// Exécuté dans la page : renvoie la liste des défauts.
function analyse() {
  const root = document.documentElement;
  const issues = [];
  const rootInv = root.getScreenCTM().inverse();
  const vb = root.viewBox.baseVal;
  const W = vb && vb.width ? vb.width : root.width.baseVal.value;
  const H = vb && vb.height ? vb.height : root.height.baseVal.value;

  const toRoot = (el, x, y) => {
    const p = new DOMPoint(x, y).matrixTransform(el.getScreenCTM());
    return p.matrixTransform(rootInv);
  };
  const boxOf = (el) => {
    const b = el.getBBox();
    const pts = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]]
      .map(([x, y]) => toRoot(el, x, y));
    const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
    return { x1: Math.min(...xs), y1: Math.min(...ys), x2: Math.max(...xs), y2: Math.max(...ys) };
  };
  const inter = (a, b) => {
    const w = Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1);
    const h = Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1);
    return w > 0 && h > 0 ? { w, h } : null;
  };
  const shrink = (b, m) => ({ x1: b.x1 + m, y1: b.y1 + m, x2: b.x2 - m, y2: b.y2 - m });
  const inBox = (p, b) => p.x > b.x1 && p.x < b.x2 && p.y > b.y1 && p.y < b.y2;
  const contains = (outer, inner, tol) =>
    inner.x1 >= outer.x1 - tol && inner.y1 >= outer.y1 - tol && inner.x2 <= outer.x2 + tol && inner.y2 <= outer.y2 + tol;
  const label = (el) => {
    if (el.tagName === 'text') return `texte « ${el.textContent.trim().slice(0, 50)} »`;
    const attrs = ['x', 'y', 'x1', 'y1', 'cx', 'cy', 'd', 'points', 'href']
      .filter((a) => el.getAttribute(a) !== null)
      .map((a) => `${a}=${String(el.getAttribute(a)).slice(0, 30)}`);
    return `<${el.tagName} ${attrs.join(' ')}>`;
  };

  // Références cassées
  const ids = new Set([...document.querySelectorAll('[id]')].map((e) => e.id));
  for (const el of document.querySelectorAll('*')) {
    for (const a of el.getAttributeNames()) {
      const v = el.getAttribute(a);
      for (const m of v.matchAll(/url\(#([^)]+)\)/g)) if (!ids.has(m[1])) issues.push(`référence cassée url(#${m[1]}) sur ${label(el)}`);
      if ((a === 'href' || a === 'xlink:href') && v.startsWith('#') && !ids.has(v.slice(1))) issues.push(`référence cassée ${v}`);
    }
  }

  // Éléments dessinés (hors defs, markers, title), dans l'ordre du document
  const drawn = [...document.querySelectorAll('text, rect, circle, ellipse, line, path, polygon, polyline, use')]
    .filter((el) => !el.closest('defs, marker, title, symbol'));
  const order = new Map(drawn.map((el, i) => [el, i]));

  const isFilled = (el) => {
    const cs = getComputedStyle(el);
    if (cs.fill === 'none' || cs.visibility === 'hidden' || cs.display === 'none') return false;
    const rgba = cs.fill.match(/rgba\(.*,\s*([\d.]+)\)/);
    if (rgba && parseFloat(rgba[1]) < 0.99) return false;
    let op = 1;
    for (let n = el; n && n !== root.parentNode; n = n.parentNode) {
      if (n.nodeType !== 1) break;
      const s = getComputedStyle(n);
      op *= parseFloat(s.opacity || '1');
      if (n === el) op *= parseFloat(s.fillOpacity || '1');
    }
    return op > 0.99;
  };

  const texts = drawn.filter((e) => e.tagName === 'text' && e.textContent.trim());
  const textBoxes = texts.map((t) => ({ el: t, b: boxOf(t) }));
  const uses = drawn.filter((e) => e.tagName === 'use').map((u) => ({ el: u, b: boxOf(u) }));
  const strokes = drawn.filter((e) => ['line', 'path', 'polyline'].includes(e.tagName) && getComputedStyle(e).stroke !== 'none');
  const shapes = drawn.filter((e) => ['rect', 'circle', 'ellipse', 'polygon', 'path'].includes(e.tagName));
  const fullCanvas = (b) => b.x1 <= 1 && b.y1 <= 1 && b.x2 >= W - 1 && b.y2 >= H - 1;
  const filledShapes = shapes.filter(isFilled).map((el) => ({ el, b: boxOf(el) })).filter((s) => !fullCanvas(s.b));

  // Point strictement à l'intérieur d'une forme pleine (marge m, en unités du schéma)
  const strictlyInside = (shape, p, m) => {
    const inv = shape.getScreenCTM().inverse();
    const rootCTM = root.getScreenCTM();
    return [[0, 0], [m, 0], [-m, 0], [0, m], [0, -m]].every(([dx, dy]) => {
      const q = new DOMPoint(p.x + dx, p.y + dy).matrixTransform(rootCTM).matrixTransform(inv);
      return shape.isPointInFill(q);
    });
  };

  // Points échantillonnés le long d'un trait, en coordonnées racine
  const samples = (el) => {
    const len = el.getTotalLength();
    const n = Math.max(2, Math.ceil(len / 2));
    const pts = [];
    for (let i = 0; i <= n; i++) {
      const p = el.getPointAtLength((len * i) / n);
      pts.push(toRoot(el, p.x, p.y));
    }
    return pts;
  };

  // 0. Espaces de début ou multiples, supprimés au rendu (sauf white-space: pre / xml:space)
  for (const t of texts) {
    const raw = t.textContent;
    const keep = /pre/.test(getComputedStyle(t).whiteSpace) || t.closest('[*|space="preserve"]');
    if (!keep && /^ |  /.test(raw)) issues.push(`${label(t)} : espaces de début ou multiples ignorés au rendu (utiliser &#160;)`);
  }

  // 1. Texte hors canevas
  for (const { el, b } of textBoxes)
    if (b.x1 < -0.5 || b.y1 < -0.5 || b.x2 > W + 0.5 || b.y2 > H + 0.5) issues.push(`${label(el)} sort du canevas`);

  // 2. Textes qui se chevauchent
  for (let i = 0; i < textBoxes.length; i++)
    for (let j = i + 1; j < textBoxes.length; j++) {
      const r = inter(shrink(textBoxes[i].b, 0.5), shrink(textBoxes[j].b, 0.5));
      if (r && r.w > 1 && r.h > 2) issues.push(`${label(textBoxes[i].el)} chevauche ${label(textBoxes[j].el)}`);
    }

  // 3. Texte à cheval sur le bord d'un cadre (rect)
  for (const { el, b } of textBoxes)
    for (const s of filledShapes.concat(shapes.filter((x) => x.tagName === 'rect' && !isFilled(x)).map((el2) => ({ el: el2, b: boxOf(el2) })))) {
      if (s.el.tagName !== 'rect') continue;
      const r = inter(b, s.b);
      if (!(r && r.w > 1.5 && r.h > 1.5 && !contains(s.b, b, 1.5) && !contains(b, s.b, 0))) continue;
      // Pastille volontairement posée sur le bord : le texte tient dans une forme pleine dessinée après le cadre
      const badge = filledShapes.some((o) => o.el !== s.el && order.get(o.el) > order.get(s.el) && contains(o.b, b, 1.5));
      if (!badge) issues.push(`${label(el)} déborde du cadre ${label(s.el)}`);
    }

  // 3 bis. Texte collé au bord intérieur de sa boîte (moins de 4 unités de marge horizontale)
  for (const { el, b } of textBoxes) {
    const holders = filledShapes.filter((s) => s.el.tagName === 'rect' && contains(s.b, b, 0));
    if (!holders.length) continue;
    const box = holders.reduce((m, s) => ((s.b.x2 - s.b.x1) * (s.b.y2 - s.b.y1) < (m.b.x2 - m.b.x1) * (m.b.y2 - m.b.y1) ? s : m));
    const gap = Math.min(b.x1 - box.b.x1, box.b.x2 - b.x2);
    if (gap < 4) issues.push(`${label(el)} collé au bord de ${label(box.el)} (marge ${gap.toFixed(1)})`);
  }

  // 4. Icône sur un texte
  for (const u of uses)
    for (const t of textBoxes) {
      const r = inter(u.b, t.b);
      if (r && r.w > 0.5 && r.h > 0.5) issues.push(`icône ${label(u.el)} touche ${label(t.el)}`);
    }

  for (const st of strokes) {
    const pts = samples(st);
    // 5. Trait qui traverse un texte
    for (const t of textBoxes) {
      const zone = shrink(t.b, 1.5);
      if (pts.some((p) => inBox(p, zone))) issues.push(`${label(st)} traverse ${label(t.el)}`);
    }
    // 6. Trait masqué par une forme pleine dessinée après lui
    for (const s of filledShapes) {
      if (order.get(s.el) <= order.get(st)) continue;
      if (pts.some((p) => inBox(p, shrink(s.b, 1)) && strictlyInside(s.el, p, 1)))
        issues.push(`${label(st)} masqué en partie par ${label(s.el)}, dessiné après`);
    }
    // 6 bis. Trait qui passe à travers une boîte « feuille » qui n'est ni son départ ni son arrivée
    {
      const start = pts[0], end = pts[pts.length - 1];
      const near = (p, b, m) => p.x > b.x1 - m && p.x < b.x2 + m && p.y > b.y1 - m && p.y < b.y2 + m;
      for (const s of filledShapes) {
        if (s.el.tagName !== 'rect') continue;
        const isContainer = filledShapes.some((o) => o !== s && contains(s.b, o.b, 0) && !contains(o.b, s.b, 0));
        if (isContainer || near(start, s.b, 4) || near(end, s.b, 4)) continue;
        if (pts.some((p) => inBox(p, shrink(s.b, 2)))) issues.push(`${label(st)} passe à travers ${label(s.el)}`);
      }
    }

    // 7. Flèche qui s'enfonce dans la boîte visée (boîte « feuille », sans autre forme dedans)
    if (st.getAttribute('marker-end')) {
      const end = pts[pts.length - 1], start = pts[0];
      for (const s of filledShapes) {
        if (s.el.tagName !== 'rect') continue;
        const isContainer = filledShapes.some((o) => o !== s && o.el.tagName === 'rect' && contains(s.b, o.b, 0) && !contains(o.b, s.b, 0));
        if (isContainer) continue;
        if (inBox(end, shrink(s.b, 3)) && !inBox(start, s.b)) issues.push(`${label(st)} s'enfonce dans ${label(s.el)}`);
      }
    }
  }

  // 8. Texte masqué par une forme pleine dessinée après lui
  for (const { el, b } of textBoxes) {
    const c = { x: (b.x1 + b.x2) / 2, y: (b.y1 + b.y2) / 2 };
    for (const s of filledShapes)
      if (order.get(s.el) > order.get(el) && inBox(c, s.b) && strictlyInside(s.el, c, 0.5))
        issues.push(`${label(el)} masqué par ${label(s.el)}, dessiné après`);
  }

  return [...new Set(issues)];
}

(async () => {
  const args = process.argv.slice(2);
  let pngDir = null;
  const i = args.indexOf('--png');
  if (i >= 0) { pngDir = args[i + 1]; args.splice(i, 2); fs.mkdirSync(pngDir, { recursive: true }); }
  const files = args.length ? args : listSvgs(path.resolve(__dirname, '..'));
  const browser = await chromium.launch();
  const page = await browser.newPage();
  let total = 0;
  for (const f of files) {
    const svg = fs.readFileSync(f, 'utf8');
    const m = svg.match(/<svg[^>]*\swidth="([\d.]+)"[^>]*\sheight="([\d.]+)"/);
    await page.setViewportSize({ width: Math.ceil(m ? +m[1] : 1000), height: Math.ceil(m ? +m[2] : 800) });
    await page.goto('file://' + path.resolve(f));
    const issues = await page.evaluate(analyse);
    if (pngDir) await page.screenshot({ path: path.join(pngDir, path.basename(f, '.svg') + '.png') });
    console.log(`${issues.length ? '✗' : '✓'} ${path.relative(process.cwd(), f)}${issues.length ? ` — ${issues.length} défaut(s)` : ''}`);
    for (const s of issues) console.log(`    - ${s}`);
    total += issues.length;
  }
  await browser.close();
  console.log(total ? `\n${total} défaut(s) à corriger.` : '\nAucun défaut détecté.');
  process.exit(total ? 1 : 0);
})();
