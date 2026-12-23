# OK Caddie

Map of golf courses in Japan for visiting golfers, with guides. English, Korean and Japanese. Live at [okcaddie.net](https://okcaddie.net).

This README is the only development document for the site.

## Stack

Flask, Jinja, vanilla JavaScript, Google Maps. No database for content: Markdown is compiled to JSON. Runs on Cloud Run with Python 3.10.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python script/build_data.py
gunicorn --bind 127.0.0.1:8080 app:app
```

Open http://localhost:8080. The map needs `GOOGLE_MAPS_JS_API_KEY`; other pages work without it.

## Test

```bash
python script/build_data.py && pytest -q
python script/validate_frontmatter.py
python script/validate_hreflang.py
```

Two tests fail on `main` as of 2026-12-23: `test_fixed_golf_etiquette_en_passes` and `test_course_ko_keeps_gora_and_one_partner_box`.

## Layout

```text
app/
  __init__.py            app factory
  config.py              constants, featured courses, GORA search names
  routes/                pages, courses, guides, assets, internal
  content/               <id>_en.md, <id>_ko.md, <id>_ja.md
  content/guides/        guide articles
  data_loader.py         loads the built JSON
  course_content.py  guide_content.py  view_helpers.py
  sitemap.py  hreflang_validate.py  frontmatter_validate.py
  gora_overseas.py       overseas courses from the GORA catalog
  a8_affiliate.py  agoda_partners.py  amazon_affiliate.py
  reactions.py           like button
  family_sites.py        links between the OK sites
  static/  templates/
script/                  build, writing, images, checks
visitkit/                anonymous visit log
tests/
```

## Pages

| Path | Content |
|---|---|
| `/` | Map, filters, list |
| `/courses` | All courses |
| `/course/<id>` | Course page |
| `/guide`, `/guide/<id>` | Guides |
| `/compare` | Compare saved courses |
| `/booking/<id>`, `/travel/<type>/<id>`, `/go/<banner>` | Outgoing booking and partner links |
| `/api/courses` | Map data |
| `/api/reactions/<slug>` | Like counts |
| `/social/<slug>.jpg`, `/card/<id>` | Share images and cards |
| `/sitemap.xml` | Index of the hub, course and guide sitemaps |
| `/robots.txt`, `/ads.txt` | Crawlers |

## Content format

```yaml
---
lang: en
title: Abashiri Lakeside Golf
lat: '43.9544'
lng: '144.1556'
address: Abashiri, Hokkaido
categories: Value for Money, Lake View, Scenic
date: '2026-09-01'
booking: /booking/abashiri_lakeside_golf_en
thumbnail: /static/images/abashiri_lakeside_golf.jpg
summary: ...
seo_title: ...          # optional
seo_description: ...    # optional
youtube_id: ...         # optional
country: ...            # overseas courses only
gora_cid: ...           # overseas courses only
---
```

Course ids use `_`; guide ids use `-`. GORA finds a course only by its Japanese name, so add it to `GORA_SEARCH_NAMES` in `app/config.py` when the search returns nothing.

## Editing rules

- Markdown in `app/content` is the source. Run `python script/build_data.py` after editing it.
- Do not change `date`. Change `updated` only when the body really changed.
- Do not change URLs, canonical, robots or hreflang without a redirect plan.
- Keep language versions of a page in step.
- Do not invent prices, opening hours, visits or authors. Link to the official source instead.
- Never commit `.env`, key files, databases or logs. Check `git status` before every commit.

## Settings

Put local values in `.env`.

| Name | Use |
|---|---|
| `GOOGLE_MAPS_JS_API_KEY` | Browser map |
| `GOOGLE_PLACES_API_KEY` or `GOOGLE_PLACES_API_KEY_SECRET_ID` | Photo script. It reads Secret Manager first |
| `GCP_PROJECT_ID` or `GOOGLE_CLOUD_PROJECT` | Project that holds the secret |
| `AFFILIATE_OKCADDIE_ENABLED` | Affiliate boxes on or off |
| `AGODA_PARTNERS_CID`, `AMAZON_JP_TAG` | Affiliate accounts |
| `INTERNAL_DASHBOARD_TOKEN` | Opens `/internal/index-status` |
| `STORE_BACKEND`, `FIRESTORE_COLLECTION`, `FIRESTORE_PROJECT` | Visit log storage (SQLite locally, Firestore in production) |
| `VISITLOG_SECRET` or `SESSION_SECRET` | Signs visit-log requests |
| `REACTIONS_COLLECTION` | Firestore collection for the like button |
| `SITE_URL`, `PORT` | Canonical base URL, server port (8080) |

## Scripts

| Script | Use |
|---|---|
| `build_data.py` | Markdown to JSON and sitemaps |
| `course_generator.py`, `guide_generator.py` | Write new pages |
| `write_gora_overseas.py` | Overseas course pages |
| `fetch_images.py`, `optimize_images.py` | Photos |
| `clean_duplicates.py`, `expand_short_courses.py` | Content repairs |
| `gsc_reindex_pipeline.py` | Index check and sitemap resubmission |
| `smoke_test.py` | Checks the live site |

The writing scripts import `site_llm` from a shared folder next to the repository. It is not part of this repository, so a plain clone can run, build and test the site but cannot generate articles.

## Deploy

Merging to `main` does not deploy. A deploy uploads the local folder with Cloud Build:

```bash
./deploy.sh --deploy-only
python script/smoke_test.py https://okcaddie.net
```

The build makes the image and updates Cloud Run. It does not run the tests, so run them first. Secrets come from Secret Manager. `Dockerfile` and `cloudbuild.yaml` are kept out of this repository by `.gitignore`, so deploy from the maintainer's folder, on an up-to-date `main` with no unfinished files. Do not use `--with-git`: it adds every file in the folder.

## After a deploy

1. Open `/`, `/courses`, one course, one guide, `/sitemap.xml` and `/robots.txt`.
2. Resubmit the sitemap in Search Console.
3. Once a week, look at pages that are crawled but not indexed, 404s and slow pages.

Do not use the Indexing API; it is not for this type of page.

## License

All rights reserved.
