from utils import plugins

PLUGIN_NAME = "collection_sources"
DISPLAY_NAME = "Collection Sources"
DESCRIPTION = (
    "Links articles to the Digital Collections items they cite, with an "
    "in-page IIIF image viewer and a public feed for the catalogue."
)
AUTHOR = "Rod Library, University of Northern Iowa"
VERSION = "1.0"
SHORT_NAME = "collection_sources"
MANAGER_URL = "collection_sources_index"
JANEWAY_VERSION = "1.8.0"


class CollectionSourcesPlugin(plugins.Plugin):
    plugin_name = PLUGIN_NAME
    display_name = DISPLAY_NAME
    description = DESCRIPTION
    author = AUTHOR
    short_name = SHORT_NAME
    version = VERSION
    janeway_version = JANEWAY_VERSION
    manager_url = MANAGER_URL


def install():
    CollectionSourcesPlugin.install()


def hook_registry():
    return {
        "article_footer_block": {
            "module": "plugins.collection_sources.hooks",
            "function": "article_sources_hook",
        },
        "article_content": {
            "module": "plugins.collection_sources.hooks",
            "function": "article_sources_hook",
        },
        "article_sidebar": {
            "module": "plugins.collection_sources.hooks",
            "function": "article_sidebar_hook",
        },
        "additional_nav": {
            "module": "plugins.collection_sources.hooks",
            "function": "nav_hook",
        },
    }
