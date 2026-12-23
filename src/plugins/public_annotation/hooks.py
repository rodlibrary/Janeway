import json

from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

from plugins.public_annotation import logic


def embed_hook(context):
    """Adds Hypothesis to article pages of journals that have turned it on."""
    request = context.get("request")
    journal = getattr(request, "journal", None)
    if not journal:
        return ""
    settings = logic.get_settings(journal)
    if not settings["enabled"]:
        return ""
    return render_to_string(
        "public_annotation/embed.html",
        {
            # Every value comes from a fixed list in logic.py, never from input.
            "config_json": mark_safe(
                json.dumps(logic.hypothesis_config(settings["show_highlights"]))
            )
        },
    )
