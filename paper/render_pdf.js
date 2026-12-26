// Print paper/build/manuscript.html to paper/manuscript.pdf with the pre-installed Chromium.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const file = 'file://' + path.resolve(__dirname, 'build', 'manuscript.html');
  await page.goto(file, { waitUntil: 'networkidle' });
  await page.pdf({
    path: path.resolve(__dirname, 'manuscript.pdf'), format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;font-size:8pt;color:#666;text-align:center;"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    margin: { top: '20mm', bottom: '20mm', left: '18mm', right: '18mm' },
  });
  await browser.close();
})();
