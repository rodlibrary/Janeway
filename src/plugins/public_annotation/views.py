from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from plugins.public_annotation import logic
from security.decorators import editor_or_manager


@editor_or_manager
@require_http_methods(["GET", "POST"])
def index(request):
    """Per-journal settings, for editors, journal managers and staff only."""
    if not request.journal:
        raise Http404("Public annotation is set per journal.")

    if request.method == "POST":
        logic.save_settings(
            request.journal,
            enabled=request.POST.get("enable_hypothesis") == "on",
            show_highlights=request.POST.get("show_highlights", ""),
        )
        messages.success(request, "Public annotation settings saved.")
        return redirect(request.path)

    context = {
        "settings": logic.get_settings(request.journal),
        "highlight_choices": logic.HIGHLIGHT_CHOICES,
    }
    return render(request, "public_annotation/index.html", context)
