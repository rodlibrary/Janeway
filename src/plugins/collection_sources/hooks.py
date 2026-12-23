from django.template.loader import render_to_string

from plugins.collection_sources import logic


def _render_once(context):
    """
    The sources box, rendered at most once per page.

    Themes differ in which hooks an article page shows: the footer block
    only appears with full text on the page, OLH always shows
    article_content, and clean/material always show the sidebar. The box
    is registered on all three and drawn by whichever comes first.
    """
    article = context.get("article")
    request = context.get("request")
    if not article or not getattr(article, "pk", None):
        return ""
    if (
        request is not None
        and getattr(request, "_collection_sources_done", None) == article.pk
    ):
        return ""
    sources = list(article.collection_sources.all())
    if not sources:
        return ""
    if request is not None:
        request._collection_sources_done = article.pk
    return render_to_string(
        "collection_sources/elements/article_sources.html",
        {
            "sources": sources,
            "heading": logic.heading(),
            "mirador_js": logic.mirador_js_url(),
            "has_viewer": any(s.manifest_url for s in sources),
        },
    )


def article_sources_hook(context):
    """Under the article text (footer block, or OLH's article_content)."""
    return _render_once(context)


def article_sidebar_hook(context):
    """clean and material: only when there is no full text to sit under."""
    if context.get("article_content"):
        return ""
    return _render_once(context)


def nav_hook(context):
    request = context.get("request")
    if not request or not getattr(request, "journal", None):
        return ""
    if not logic.user_can_manage(request):
        return ""
    return render_to_string("collection_sources/elements/nav.html", request=request)
