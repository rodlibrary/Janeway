# Collection Sources

A Janeway plugin by Rod Library that links articles to the items in Rod Library Digital Collections they cite. It covers steps 1b and 3 of the digital humanities roadmap.

- **On the article page:** a "Sources in Rod Library Digital Collections" box lists each item, linked to its Digital Collections page. Items with a IIIF manifest get a **View images** button that opens a zoomable viewer ([Mirador](https://projectmirador.org/)) inside the article.
- **For Digital Collections:** a public JSON feed lists every item cited by a published article. The Blacklight ingest reads it to show "Cited in" on item pages.

| Article page (OLH theme) | Editor's page |
|---|---|
| ![Sources box with the viewer open](../../../docs/mockups/collection-sources/olh-sources-viewer.png) | ![Managing an article's sources](../../../docs/mockups/collection-sources/collection-sources-manage.png) |

The screenshots use a generated test image, not a real collection item.

## Adding sources to an article

1. Go to **Collection Sources** in the back-office menu (`/<journal>/plugins/collection-sources/`). Editors, journal managers and staff can open it.
2. Choose **Manage** next to the article.
3. For each item, enter its title, its Digital Collections page and, if it has images, its IIIF manifest address (shown on the item's Digital Collections page, under `https://iiif.lib.uni.edu/manifests/`). Add a note such as "Figure 2" if it helps readers.

Addresses must start with `https://`. An item can be listed once per article.

## Where the box appears

The box appears once on each article page, in every theme:

- under the article text when the full text is on the page;
- otherwise in the OLH theme's main column, or the clean and material themes' sidebar.

Mirador loads only when a reader first opens a viewer, so pages without images, or readers who don't open them, don't download it.

## The feed

- All journals: `https://<site>/plugins/collection-sources/feed.json`
- One journal: `https://<site>/<journal>/plugins/collection-sources/feed.json`

It lists sources on published articles only, with each item's `record_url`, `manifest_url`, `title`, `note`, and the article's title, address, DOI, journal and publication date. Other sites may read it (CORS is open), because it contains only published, public information.

## Settings

Optional, in `settings.py`:

| Setting | Default |
|---|---|
| `COLLECTION_SOURCES_HEADING` | `Sources in Rod Library Digital Collections` |
| `COLLECTION_SOURCES_MIRADOR_JS` | `https://cdn.jsdelivr.net/npm/mirador@4.3.0/dist/mirador.min.js` (pinned version) |

To serve Mirador from your own server instead of jsDelivr, copy `mirador.min.js` into the static files and point `COLLECTION_SOURCES_MIRADOR_JS` at it.

## Install and test

```bash
python3 src/manage.py install_plugins
python3 src/manage.py migrate collection_sources
python3 src/manage.py test plugins.collection_sources.tests.test_collection_sources
```
