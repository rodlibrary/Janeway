"""Settings and Hypothesis configuration for the Public Annotation plugin."""

from utils import setting_handler
from utils.models import Plugin

HIGHLIGHT_CHOICES = {
    "whenSidebarOpen": "Only when the reader opens the annotation sidebar",
    "always": "Always, as soon as the page loads",
}

# UNI Panther Purple, matching rodlibrary.css.
ACCENT = "#500778"


def get_plugin():
    return Plugin.objects.get(name="public_annotation")


def get_settings(journal):
    """Returns {"enabled": bool, "show_highlights": str} for a journal."""
    plugin = get_plugin()
    enabled = setting_handler.get_plugin_setting(
        plugin, "enable_hypothesis", journal
    ).value
    highlights = setting_handler.get_plugin_setting(
        plugin, "hypothesis_show_highlights", journal
    ).value
    if highlights not in HIGHLIGHT_CHOICES:
        highlights = "whenSidebarOpen"
    return {"enabled": enabled in (True, "on"), "show_highlights": highlights}


def save_settings(journal, enabled, show_highlights):
    plugin = get_plugin()
    if show_highlights not in HIGHLIGHT_CHOICES:
        show_highlights = "whenSidebarOpen"
    setting_handler.save_plugin_setting(
        plugin, "enable_hypothesis", "on" if enabled else "", journal
    )
    setting_handler.save_plugin_setting(
        plugin, "hypothesis_show_highlights", show_highlights, journal
    )


def hypothesis_config(show_highlights):
    """Client configuration read by Hypothesis's embed.js."""
    return {
        "showHighlights": show_highlights,
        "branding": {
            "accentColor": ACCENT,
            "ctaBackgroundColor": ACCENT,
        },
    }
