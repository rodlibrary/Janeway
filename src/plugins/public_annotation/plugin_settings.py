from utils import plugins
from utils.install import update_settings

PLUGIN_NAME = "public_annotation"
DISPLAY_NAME = "Public Annotation"
DESCRIPTION = "Lets readers highlight and comment on article pages with Hypothesis."
AUTHOR = "Rod Library, University of Northern Iowa"
VERSION = "1.0"
SHORT_NAME = "public_annotation"
MANAGER_URL = "public_annotation_index"
JANEWAY_VERSION = "1.8.0"


class PublicAnnotationPlugin(plugins.Plugin):
    plugin_name = PLUGIN_NAME
    display_name = DISPLAY_NAME
    description = DESCRIPTION
    author = AUTHOR
    short_name = SHORT_NAME
    version = VERSION
    janeway_version = JANEWAY_VERSION
    manager_url = MANAGER_URL


def install():
    PublicAnnotationPlugin.install()
    update_settings(file_path="plugins/public_annotation/install/settings.json")


def hook_registry():
    return {
        "article_js_block": {
            "module": "plugins.public_annotation.hooks",
            "function": "embed_hook",
        },
    }
