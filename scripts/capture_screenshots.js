const puppeteer = require('puppeteer');
const path = require('path');
const fs = require('fs');

const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

const OUTPUT_DIR = path.resolve(__dirname, '..', 'assets', 'images');
const HTML_PATH = path.resolve(__dirname, '..', 'mockups.html');

// Map of tab index → filename slug
const STATES = [
  { index: 0, slug: '01-pdf-upload' },
  { index: 1, slug: '02-ai-extraction' },
  { index: 2, slug: '03-compliance-check' },
  { index: 3, slug: '04-dashboard-display' },
  { index: 4, slug: '05-human-approval' },
];

(async () => {
  // Ensure output directory exists
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  console.log(`Output directory: ${OUTPUT_DIR}`);

  // Launch browser
  const browser = await puppeteer.launch({
    headless: 'new',
    defaultViewport: { width: 1280, height: 900 },
  });

  try {
    const page = await browser.newPage();

    // Navigate to the mockups HTML file
    const fileUrl = 'file://' + HTML_PATH;
    console.log(`Loading: ${fileUrl}`);
    await page.goto(fileUrl, { waitUntil: 'networkidle0' });

    // Give Tailwind CSS a moment to fully load via CDN
    await page.waitForSelector('.tab-btn', { timeout: 15000 });

    for (const state of STATES) {
      console.log(`Capturing state ${state.index}: ${state.slug}`);

      // Click the tab to activate the state
      const tabButtons = await page.$$('.tab-btn');
      if (tabButtons[state.index]) {
        await tabButtons[state.index].click();
      } else {
        console.warn(`  Tab button not found for index ${state.index}, skipping.`);
        continue;
      }

      // Wait for the panel to become visible
      await page.waitForSelector(
        `.state-panel[data-state="${state.index}"].active`,
        { timeout: 5000 }
      );

      // Brief additional wait for CSS animations to settle
      await sleep(500);

      // Capture screenshot of the full page
      const outputPath = path.join(OUTPUT_DIR, `${state.slug}.png`);
      await page.screenshot({ path: outputPath, fullPage: true });
      console.log(`  Saved: ${outputPath}`);
    }

    console.log('\nAll screenshots captured successfully.');
  } catch (err) {
    console.error('Error during screenshot capture:', err);
    process.exit(1);
  } finally {
    await browser.close();
  }
})();
