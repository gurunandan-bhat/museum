# Step 1 — Inventory of the existing site

Source: https://museumhousesofgoa.com (crawled 2026-12-06)

## Page tree (as the navigation presents it)

The menu groups pages by **museum floor**. On disk, every page sits flat in the site root.

```
museumhousesofgoa.com/
├── index.html                                  Home
├── about.html                                  About
│
├── [First Floor]  (menu label only — no page)
│   ├── chronology-of-world-architecture.html
│   ├── encounter-with-the-outside-world.html
│   ├── historic-pictorial-records-of-goa.html
│   ├── glimpses-of-goa.html
│   ├── the-deshprabhu-house.html
│   ├── the-godinho-jacques-house.html
│   ├── the-loyola-furtado-house.html
│   ├── the-miranda-house.html
│   ├── the-silva-house.html
│   ├── the-costa-house.html
│   └── the-kelekar-house.html
│
├── [Second Floor]  (menu label only — no page)
│   ├── climate-and-architecture.html
│   ├── material-and-construction.html
│   ├── china-mosaic-flooring.html
│   ├── frescoes-and-wall-paintings.html
│   ├── the-interior.html
│   ├── oyster-shell.html
│   ├── railings.html
│   ├── false-ceiling.html
│   ├── columns.html
│   ├── indo-portuguese-furniture.html
│   └── eaves-board.html
│
├── [Attic Floor]  (menu label only — no page)
│   ├── goan-houses-early-views.html
│   ├── helder-carita.html
│   ├── casa-de-sobrado.html
│   ├── the-balcao.html
│   ├── houses-and-their-setting.html
│   ├── tulsi-vrindavan-and-crosses.html
│   ├── raj-angan.html
│   └── machila.html
│
├── getting-there.html                          menu label: "Location"
├── comments.html                               Visitor's comments
├── contact.html                                Contact
│
└── images/                                     ONE flat folder, 521 files (mostly .webp)
```

35 HTML pages in total: 5 utility pages, 11 on the First Floor, 11 on the Second Floor, and 8 on the Attic Floor.

## Findings that matter for the redesign

1. **Flat structure.** All 35 pages and all 521 images sit in two flat folders. The floor grouping exists only in the menu markup, which is copied by hand into every page.
2. **Unclear image names.** Images are named with numbers or short codes (`1.webp`…`115.webp`, `cm1…`, `caa6…`, `bal1…`). You can't tell which page an image belongs to without searching the HTML. Apart from the logo, favicon and `museum-1…5.webp`, each image appears on exactly one page, so the images can be split into per-page folders cleanly.
3. **Google AMP.** Every page is an AMP page (`cdn.ampproject.org` scripts, `<amp-img>` tags). AMP is effectively obsolete; Hugo templates can drop it and use plain HTML and CSS.
4. **Broken links.** These are all in `the-godinho-jacques-house.html`, and all return 404:
   - `first-floor-level.html`, `second-floor-level.html`, `attic-floor-level.html`: there are no floor landing pages
   - `contact-bling-and-bloom.html`: it looks like leftover template or web-designer content
5. **Dead mobile subdomain.** Every page links to `m.museumhousesofgoa.com`, which does not respond.
6. **Inconsistent titles.** Some pages use "… - Houses of Goa Museum", some use only the page name, and one is in ALL CAPS. Hugo can generate titles from a single pattern.
7. **Navigation copied by hand.** Every page has a ~150-line menu block. Hugo will generate it from one menu definition.
8. **External dependencies.** Google Fonts, Font Awesome, the AMP CDN, Facebook/Instagram links, a Google Maps embed (on `getting-there.html`), and a `webmobiletech.com` credit link.

## Content-type observations (input for the new IA)

- **Houses** (7): Deshprabhu, Godinho-Jacques, Loyola-Furtado, Miranda, Silva, Costa, Kelekar. These are the same kind of page and suit a Hugo section with shared front matter.
- **Architectural elements** (Second Floor): flooring, frescoes, railings, columns, ceilings, eaves, furniture and so on.
- **History and context** (First Floor and Attic): chronology, pictorial records, early views, house types (Casa de Sobrado, Balcão), and features of the setting (Tulsi Vrindavan, Raj Angan, Machila).
- **Visitor information**: about, location, contact, comments.
