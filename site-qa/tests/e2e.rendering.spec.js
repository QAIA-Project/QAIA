// Genere depuis ../qaia-journey/testbooks/US-SITE-001/rendering-and-excerpts.feature
const { test, expect } = require('@playwright/test');
const AxeBuilder = require('@axe-core/playwright').default;
const fs = require('fs');
const path = require('path');

const REPO = path.resolve(__dirname, '..', '..');
const PAGES = ['/', '/compare.html', '/walkthrough.html', '/try.html', '/demo/'];
const WIDTHS = [375, 1280];

for (const target of PAGES) {
  test(`@QAIA-US-SITE-001-015 @AC8 "${target}" fits a 375 px wide screen`, async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto(target);
    // `body{overflow-x:hidden}` coupe ce qui depasse sans le rendre atteignable : c'est la largeur
    // du contenu qui compte, pas la presence d'une barre de defilement.
    const width = await page.evaluate(() => document.documentElement.scrollWidth);
    expect(width, 'largeur du contenu, en pixels').toBeLessThanOrEqual(375);
    // Une barre de hauteur fixe poussait la premiere ligne de liens au-dessus de l'ecran, ou aucun
    // defilement ne va la chercher : la largeur seule ne le voit pas.
    const outside = await page.locator('header a').evaluateAll((links) => links.filter((l) => {
      const box = l.getBoundingClientRect();
      return box.top < 0 || box.left < 0 || box.right > 375;
    }).map((l) => l.textContent.trim()));
    expect(outside, 'liens de navigation hors de l\'ecran').toEqual([]);
  });
}

for (const target of PAGES) {
  for (const width of WIDTHS) {
    test(`@QAIA-US-SITE-001-016 @AC8 "${target}" at ${width} px has no serious accessibility finding`,
      async ({ page }) => {
        await page.setViewportSize({ width, height: 812 });
        await page.goto(target);
        const { violations } = await new AxeBuilder({ page }).analyze();
        const serious = violations
          .filter((v) => ['serious', 'critical'].includes(v.impact))
          .map((v) => `${v.id} : ${v.nodes.map((n) => n.target.join(' ')).join(', ')}`);
        expect(serious).toEqual([]);
        // Le repere `main` et l'ordre des titres sont « moderate » pour axe : exiges par AC8,
        // donc nommes ici plutot que perdus sous le seuil de gravite.
        const structure = violations
          .filter((v) => ['landmark-one-main', 'heading-order'].includes(v.id)).map((v) => v.id);
        expect(structure).toEqual([]);
      });
  }
}

// `[...]` signale une coupure : chaque morceau doit se trouver dans la source, dans l'ordre.
const flat = (text) => text.replace(/\s+/g, ' ').trim();

for (const target of ['/', '/walkthrough.html']) {
  test(`@QAIA-US-SITE-001-017 @AC4 every excerpt of "${target}" is identical to its source`,
    async ({ page }) => {
      await page.goto(target);
      const blocks = await page.locator('pre:not([data-kind="commands"])').evaluateAll((all) =>
        all.map((el) => ({ source: el.dataset.source || null, text: el.textContent })));
      expect(blocks.length, 'la page montre des extraits').toBeGreaterThan(1);
      const wrong = [];
      for (const { source, text } of blocks) {
        const file = source && path.join(REPO, source);
        if (!file || !fs.existsSync(file)) {
          wrong.push(`source absente ou introuvable (${source}) : ${flat(text).slice(0, 80)}`);
          continue;
        }
        const origin = flat(fs.readFileSync(file, 'utf8'));
        let from = 0;
        for (const piece of text.split('[...]').map(flat).filter(Boolean)) {
          const at = origin.indexOf(piece, from);
          if (at < 0) wrong.push(`${source} ne contient pas : ${piece}`);
          else from = at + piece.length;
        }
      }
      expect(wrong).toEqual([]);
    });
}
