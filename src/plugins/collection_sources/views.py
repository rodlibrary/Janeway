from django.contrib import messages
from django.db.models import Count
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

from plugins.collection_sources import forms, logic
from plugins.collection_sources.models import CollectionSource
from security.decorators import editor_or_manager
from submission import models as submission_models


@editor_or_manager
def index(request):
    """Articles in this journal and how many collection sources each has."""
    if not request.journal:
        raise Http404("Collection sources are managed per journal.")
    articles = (
        submission_models.Article.objects.filter(journal=request.journal)
        .exclude(stage__in=[submission_models.STAGE_UNSUBMITTED])
        .annotate(source_count=Count("collection_sources"))
        .order_by("-date_published", "-pk")
    )
    return render(
        request,
        "collection_sources/index.html",
        {"articles": articles, "heading": logic.heading()},
    )


@editor_or_manager
@require_http_methods(["GET", "POST"])
def manage_article(request, article_id):
    """Add, edit and remove the sources for one article."""
    if not request.journal:
        raise Http404("Collection sources are managed per journal.")
    article = get_object_or_404(
        submission_models.Article, pk=article_id, journal=request.journal
    )
    edit_id = request.GET.get("edit") or request.POST.get("source_id")
    instance = (
        get_object_or_404(CollectionSource, pk=edit_id, article=article)
        if edit_id
        else None
    )

    if request.method == "POST" and "delete" in request.POST:
        get_object_or_404(
            CollectionSource, pk=request.POST["delete"], article=article
        ).delete()
        messages.success(request, "Source removed.")
        return redirect(request.path)

    form = forms.CollectionSourceForm(
        request.POST or None, instance=instance, article=article
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Source saved.")
        return redirect(request.path)

    return render(
        request,
        "collection_sources/article.html",
        {
            "article": article,
            "sources": article.collection_sources.all(),
            "form": form,
            "editing": instance,
            "heading": logic.heading(),
        },
    )


@require_GET
def feed(request):
    """
    Public JSON list of collection items cited by published articles.

    The Digital Collections ingest reads this to show "Cited in" on item
    pages. Inside a journal it lists that journal; at press level, all.
    """
    sources = logic.published_sources(journal=request.journal)
    response = JsonResponse(
        {
            "generated": timezone.now().isoformat(),
            "count": sources.count(),
            "sources": [logic.feed_entry(s, request) for s in sources],
        }
    )
    response["Access-Control-Allow-Origin"] = "*"
    return response
