# Website of Sizheng Steven Zhao

The site is at https://rheuzhas.github.io. Every change saved here republishes it, using **Settings > Pages > Source: GitHub Actions**.

## Before you share it

If you have an ORCID, put it in `data/site.json` after `"orcid":`.

## Edit it

| To change | Edit |
| --- | --- |
| Bio, job title, highlights, open calls, profile links | `data/site.json` |
| Papers | `data/publications.csv` (open in Excel, save as **CSV UTF-8**) |
| Calculator names and links to other calculators | `data/tools.json` |
| The calculators | `pages/` for the wording, `static/tools.js` for the maths |
| Photo | Replace `static/images/sizheng-steven-zhao.jpg` (800 x 1000 pixels) |

**Highlights** are PMIDs, or the start of a title for papers without one. The order in the file is the order on the page.

**Papers:** `topics` takes one or more of `axspa` `psa` `ra` `crystal` `oa` `bone` `pmr` `ctd` `pain` `cardiomet` `general`, separated by spaces. Use `status` for "in press" and `link` for a DOI when there is no PMID.

If something is wrong in a file, the publish step stops, names the problem and leaves the live site as it was.

## Get found

Add the site to [Google Search Console](https://search.google.com/search-console) and [Bing Webmaster Tools](https://www.bing.com/webmasters) and submit `sitemap.xml`. Then link to it from your University page, ORCID, Google Scholar and LinkedIn.

The typeface is Schibsted Grotesk, under the SIL Open Font License (`static/fonts/LICENSE.txt`).
