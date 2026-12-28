# Recipe Box

A kitchen recipe site for GitHub Pages. Each recipe has a **List** view (tap ingredients to check them off, tap a step to mark where you are) and a **Chart** view in the Cooking for Engineers style. Each recipe also links to a full-page PDF and a 4×6 recipe card PDF.

## Put it on GitHub Pages
1. Create a new repository (for example `recipe-box`) and upload everything in this folder, keeping the `pdf/` folder.
2. In the repository, go to **Settings → Pages**. Under "Build and deployment", choose **Deploy from a branch**, then `main` and `/ (root)`. Save.
3. After a minute the site is live at `https://<your-username>.github.io/recipe-box/`.

On an iPad or iPhone, open the site in Safari and use **Share → Add to Home Screen** to get an app icon. Use **Keep awake** while you cook so the screen stays on.

## Files
- `index.html`: the site (no outside libraries).
- `recipes.js`: all of the recipe data.
- `img/`: optional recipe photos named `<id>.jpg`; they show on the site and on the full-page PDF.
- `pdf/`: `<id>.pdf` (full page) and `<id>-card-4x6.pdf` (recipe card) for each recipe.
- `tools/`: `recipes.json` and `make_pdfs.py`, which rebuild the PDFs from the data (`python3 make_pdfs.py ../pdf`; needs `reportlab` and `pypdf`).

## Adding a recipe
Add an entry to `recipes.js` (and `tools/recipes.json`). Chart operations are `[text, firstRow, lastRow, firstCol, lastCol]`. Rows are the ingredient rows in order of use, and columns count from 1 left to right. Each ingredient cell stretches right until its first operation.

To put a recipe under the **Main ingredient** filter, give it a `main` list, for example `"main": ["Ground beef"]`. Proteins are listed first, in the order set by `PROTEIN_ORDER` in `index.html`.
