"""Shared logic for the Collection Sources plugin."""

from django.conf import settings

from plugins.collection_sources.models import CollectionSource
from submission import models as submission_models

DEFAULT_HEADING = "Sources in Rod Library Digital Collections"
# Mirador is loaded only when a reader opens a viewer. Pinned so an
# upstream release can't change article pages without a code change.
DEFAULT_MIRADOR_JS = "https://cdn.jsdelivr.net/npm/mirador@4.3.0/dist/mirador.min.js"


def heading():
    return getattr(settings, "COLLECTION_SOURCES_HEADING", DEFAULT_HEADING)


def mirador_js_url():
    return getattr(settings, "COLLECTION_SOURCES_MIRADOR_JS", DEFAULT_MIRADOR_JS)


def user_can_manage(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return False
    if user.is_staff:
        return True
    journal = getattr(request, "journal", None)
    return bool(
        journal and (user.is_editor(request) or user.is_journal_manager(journal))
    )


def published_sources(journal=None):
    """Sources on published articles only, for the public feed."""
    sources = CollectionSource.objects.filter(
        article__stage=submission_models.STAGE_PUBLISHED,
        article__date_published__isnull=False,
    ).select_related("article", "article__journal")
    if journal:
        sources = sources.filter(article__journal=journal)
    return sources.order_by("article__journal__code", "article_id", "order", "pk")


def feed_entry(source, request):
    article = source.article
    return {
        "record_url": source.record_url,
        "manifest_url": source.manifest_url or None,
        "title": source.title,
        "note": source.note or None,
        "article": {
            "id": article.pk,
            "title": article.title,
            "url": article.url,
            "doi": article.get_doi() or None,
            "journal": article.journal.name,
            "journal_code": article.journal.code,
            "date_published": (
                article.date_published.date().isoformat()
                if article.date_published
                else None
            ),
        },
    }
