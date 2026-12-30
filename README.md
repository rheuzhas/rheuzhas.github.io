# Website of Sizheng Steven Zhao

## Put it online (free, about 10 minutes)

1. On GitHub, create a **public** repository called `rheuzhas.github.io`, using your exact username. That becomes the web address.
2. Choose **uploading an existing file**. Open this unzipped folder, select everything inside (including `.github`) and drag it in. Choose **Commit changes**.
3. Go to **Settings > Pages** and set **Source** to **GitHub Actions**.
4. Go to **Actions > Publish website > Run workflow**. The first automatic run may show as failed because it started before step 3. That is expected.

Every later change you save on GitHub republishes the site.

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
