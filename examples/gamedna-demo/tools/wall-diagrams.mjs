// Draws the top-view wall diagrams for the camera scene from the LL-2 results (trial 0 of each build).
//   node tools/wall-diagrams.mjs   (run from examples/gamedna-demo; needs Playwright from the game-dna checkout)
// Scale: 60 px per metre. The house wall is the vertical line; the house is to its left.
import { createRequire } from 'node:module';
import path from 'node:path';
const gd = process.env.GAMEDNA_DIR ?? path.resolve('../../../game-dna');
const { chromium } = createRequire(path.join(gd, 'package.json'))('playwright');

const W = 860, H = 300, WALL = 520, PX = 60, MID = 150;
const ink = '#171310', red = '#D2251D', pale = '#B9B2A8';
const camera = (x, y) => `<g transform="translate(${x},${y})"><rect x="-22" y="-15" width="34" height="30" rx="4" fill="${red}"/><path d="M12 -9 L26 -16 L26 16 L12 9 Z" fill="${red}"/></g>`;
function svg({ camPastWall, playerFromWall, camLabel }) {
  const camX = WALL - camPastWall * PX, plX = WALL + playerFromWall * PX;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs><pattern id="h" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="14" stroke="${pale}" stroke-width="5"/></pattern></defs>
  <rect x="0" y="20" width="${WALL}" height="${H - 40}" fill="url(#h)"/>
  <text x="34" y="64" font-family="Anton" font-size="40" fill="${ink}" letter-spacing="2">HOUSE</text>
  <line x1="${WALL}" y1="14" x2="${WALL}" y2="${H - 14}" stroke="${ink}" stroke-width="10" stroke-linecap="round"/>
  <text x="${WALL + 14}" y="48" font-family="Courier Prime" font-weight="700" font-size="24" fill="${ink}">WALL</text>
  <line x1="${camX + 14}" y1="${MID}" x2="${plX - 22}" y2="${MID}" stroke="${red}" stroke-width="4" stroke-dasharray="10 8"/>
  ${camera(camX, MID)}
  <circle cx="${plX}" cy="${MID}" r="20" fill="${ink}"/>
  <path d="M${plX + 30} ${MID} L${plX + 120} ${MID}" stroke="${ink}" stroke-width="5"/><path d="M${plX + 132} ${MID} L${plX + 114} ${MID - 11} L${plX + 114} ${MID + 11} Z" fill="${ink}"/>
  <text x="${plX + 30}" y="${MID + 50}" font-family="Courier Prime" font-weight="700" font-size="24" fill="${ink}">PLAYER</text>
  <text x="${plX + 30}" y="${MID - 18}" font-family="Courier Prime" font-size="20" fill="${ink}">looks this way</text>
  <text x="${camPastWall > 1 ? camX - 46 : camX - 140}" y="${camPastWall > 1 ? MID + 52 : MID - 26}" font-family="Courier Prime" font-weight="700" font-size="24" fill="${red}">${camLabel}</text>
  ${camPastWall > 1 ? `<line x1="${camX}" y1="${H - 46}" x2="${WALL}" y2="${H - 46}" stroke="${red}" stroke-width="4"/><line x1="${camX}" y1="${H - 58}" x2="${camX}" y2="${H - 34}" stroke="${red}" stroke-width="4"/><line x1="${WALL}" y1="${H - 58}" x2="${WALL}" y2="${H - 34}" stroke="${red}" stroke-width="4"/><rect x="${(camX + WALL) / 2 - 66}" y="${H - 66}" width="132" height="40" fill="#F7F3EB"/><text x="${(camX + WALL) / 2}" y="${H - 34}" text-anchor="middle" font-family="Anton" font-size="34" fill="${red}">${camPastWall} M</text>` : ''}
</svg>`;
}
const jobs = [
  // kiro-lastlight LL-2: deepest 4.59 m past the wall surface; the player stands 0.6 m out, backs up to the wall.
  ['media/wall-kiro.png', svg({ camPastWall: 4.59, playerFromWall: 0.6, camLabel: 'CAMERA' })],
  // dna-lastlight LL-2: deepest 0.1 m past the wall surface.
  ['media/wall-dna.png', svg({ camPastWall: 0.1, playerFromWall: 1.2, camLabel: 'CAMERA' })],
];
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
for (const [out, s] of jobs) {
  await page.setContent(`<html><head><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Anton&family=Courier+Prime:wght@400;700&display=block" rel="stylesheet"><style>html,body{margin:0;background:transparent}</style></head><body>${s}</body></html>`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: out, omitBackground: true });
  console.log(out);
}
await browser.close();
