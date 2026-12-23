from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.db import models


def validate_https(value):
    if urlparse(value).scheme != "https":
        raise ValidationError("Use an https:// address.")


class CollectionSource(models.Model):
    """A Digital Collections item (and optionally its IIIF manifest) cited by an article."""

    article = models.ForeignKey(
        "submission.Article",
        on_delete=models.CASCADE,
        related_name="collection_sources",
    )
    title = models.CharField(
        max_length=300,
        help_text="The item's title as readers should see it.",
    )
    record_url = models.URLField(
        max_length=500,
        validators=[validate_https],
        help_text="The item's page in Digital Collections, e.g. https://<Digital Collections address>/catalog/<id>",
    )
    manifest_url = models.URLField(
        max_length=500,
        blank=True,
        validators=[validate_https],
        help_text="Optional. The item's IIIF manifest, e.g. https://iiif.lib.uni.edu/manifests/<uuid>.json (shown on its Digital Collections page). "
        "Adds a zoomable image viewer to the article.",
    )
    note = models.CharField(
        max_length=300,
        blank=True,
        help_text="Optional. Where the article uses it, e.g. 'Figure 2' or 'discussed in section 3'.",
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Lower numbers come first."
    )

    class Meta:
        ordering = ("order", "pk")
        constraints = [
            models.UniqueConstraint(
                fields=["article", "record_url"],
                name="collection_source_unique_per_article",
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.article_id})"
