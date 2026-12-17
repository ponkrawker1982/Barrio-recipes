# Barrio Recipe Book

Searchable staff recipe book for the bar. The live site is published with GitHub Pages from `index.html`.

The master copy of every recipe is the Google Doc "Barrio Digital Recipe Book". This site is rebuilt from that doc whenever recipes change, so edit the doc, not this repo.

## Rebuilding

`tools/` holds what's needed to regenerate `index.html` from the Google Doc:

- `build_site.py <read_doc.json> ../index.html` takes a Docs API `documents.get` JSON and writes the page.
- `site_template.html` is the page design and code (search, recipe view, **en Español** switch).
- `es_strings.py` has the Spanish translations, keyed by the exact English text. New or changed English lines need a matching entry, and the build prints `MISSING SPANISH` for any that are missing.
- `photos/` holds the drink photos, matched to recipe titles in `build_site.py`.
