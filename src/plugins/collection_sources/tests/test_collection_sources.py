import json
from unittest import mock

from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import RequestFactory, TestCase
from django.utils import timezone

from plugins.collection_sources import forms, hooks, logic, views
from plugins.collection_sources.models import CollectionSource
from submission import models as submission_models
from utils.testing import helpers

RECORD = "https://collections.example.edu/catalog/abc123"
MANIFEST = "https://iiif.lib.uni.edu/manifests/0b1c2d3e.json"


class CollectionSourcesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.press = helpers.create_press()
        cls.journal, cls.other_journal = helpers.create_journals()
        cls.published = helpers.create_article(
            cls.journal,
            stage=submission_models.STAGE_PUBLISHED,
            date_published=timezone.now(),
            title="Reading the Prairie",
        )
        cls.draft = helpers.create_article(
            cls.journal, stage=submission_models.STAGE_UNDER_REVIEW
        )
        cls.other = helpers.create_article(
            cls.other_journal,
            stage=submission_models.STAGE_PUBLISHED,
            date_published=timezone.now(),
        )
        cls.editor = helpers.create_editor(cls.journal)
        cls.author = helpers.create_author(cls.journal)
        cls.source = CollectionSource.objects.create(
            article=cls.published,
            title="The Students' Offering, 1910",
            record_url=RECORD,
            manifest_url=MANIFEST,
            note="Figure 2",
        )
        CollectionSource.objects.create(
            article=cls.draft,
            title="Unpublished use",
            record_url="https://collections.example.edu/catalog/zzz",
        )
        CollectionSource.objects.create(
            article=cls.other,
            title="Other journal",
            record_url="https://collections.example.edu/catalog/yyy",
        )
        cls.factory = RequestFactory()

    def _request(self, user, method="get", data=None, journal="default", path="/"):
        request = (
            self.factory.post(path, data or {})
            if method == "post"
            else self.factory.get(path, data or {})
        )
        request.user = user
        request.journal = self.journal if journal == "default" else journal
        request.press = self.press
        request.repository = None
        request.session = {}
        request._messages = FallbackStorage(request)
        return request

    # Model and form

    def test_http_addresses_are_rejected(self):
        source = CollectionSource(
            article=self.published, title="x", record_url="http://example.org/1"
        )
        with self.assertRaises(ValidationError):
            source.full_clean()

    def test_form_rejects_duplicate_item_for_article(self):
        form = forms.CollectionSourceForm(
            {"title": "Again", "record_url": RECORD, "order": 0},
            article=self.published,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("record_url", form.errors)

    # Article page

    def test_hook_lists_sources_with_viewer(self):
        html = hooks.article_sources_hook(
            {"article": self.published, "request": self._request(AnonymousUser())}
        )
        self.assertIn(logic.DEFAULT_HEADING, html)
        self.assertIn(RECORD, html)
        self.assertIn(f'data-manifest="{MANIFEST}"', html)
        self.assertIn("Figure 2", html)
        self.assertIn("mirador@4.3.0", html)

    def test_box_is_drawn_once_per_page(self):
        request = self._request(AnonymousUser())
        context = {"article": self.published, "request": request}
        self.assertIn(RECORD, hooks.article_sources_hook(context))
        self.assertEqual(hooks.article_sources_hook(context), "")
        self.assertEqual(hooks.article_sidebar_hook(context), "")

    def test_sidebar_only_draws_without_full_text(self):
        with_text = {
            "article": self.published,
            "request": self._request(AnonymousUser()),
            "article_content": "<p>Full text</p>",
        }
        self.assertEqual(hooks.article_sidebar_hook(with_text), "")
        without_text = {
            "article": self.published,
            "request": self._request(AnonymousUser()),
        }
        self.assertIn(RECORD, hooks.article_sidebar_hook(without_text))

    def test_hook_is_empty_without_sources(self):
        article = helpers.create_article(self.journal)
        self.assertEqual(
            hooks.article_sources_hook(
                {"article": article, "request": self._request(AnonymousUser())}
            ),
            "",
        )

    def test_no_viewer_script_when_no_manifests(self):
        html = hooks.article_sources_hook(
            {"article": self.other, "request": self._request(AnonymousUser())}
        )
        self.assertNotIn("Mirador", html)

    # Public feed

    def test_feed_lists_published_articles_only(self):
        response = views.feed(self._request(AnonymousUser(), journal=None))
        data = json.loads(response.content)
        titles = sorted(s["title"] for s in data["sources"])
        self.assertEqual(titles, ["Other journal", "The Students' Offering, 1910"])
        entry = next(s for s in data["sources"] if s["record_url"] == RECORD)
        self.assertEqual(entry["manifest_url"], MANIFEST)
        self.assertEqual(entry["article"]["title"], "Reading the Prairie")
        self.assertEqual(entry["article"]["journal_code"], self.journal.code)
        self.assertEqual(response["Access-Control-Allow-Origin"], "*")

    def test_feed_inside_a_journal_lists_that_journal(self):
        response = views.feed(self._request(AnonymousUser()))
        data = json.loads(response.content)
        self.assertEqual(data["count"], 1)

    # Permissions

    def test_anonymous_and_authors_cannot_manage(self):
        response = views.manage_article(
            self._request(AnonymousUser()), article_id=self.published.pk
        )
        self.assertEqual(response.status_code, 302)
        with self.assertRaises(PermissionDenied):
            views.manage_article(
                self._request(
                    self.author, method="post", data={"delete": self.source.pk}
                ),
                article_id=self.published.pk,
            )
        self.assertTrue(CollectionSource.objects.filter(pk=self.source.pk).exists())

    def test_editor_adds_and_removes_a_source(self):
        response = views.manage_article(
            self._request(
                self.editor,
                method="post",
                data={
                    "title": "Campus map, 1925",
                    "record_url": "https://collections.example.edu/catalog/map1925",
                    "manifest_url": "",
                    "note": "",
                    "order": 1,
                },
            ),
            article_id=self.published.pk,
        )
        self.assertEqual(response.status_code, 302)
        added = CollectionSource.objects.get(title="Campus map, 1925")
        self.assertEqual(added.article, self.published)
        views.manage_article(
            self._request(self.editor, method="post", data={"delete": added.pk}),
            article_id=self.published.pk,
        )
        self.assertFalse(CollectionSource.objects.filter(pk=added.pk).exists())

    def test_editor_cannot_manage_another_journals_article(self):
        from django.http import Http404

        with self.assertRaises(Http404):
            views.manage_article(self._request(self.editor), article_id=self.other.pk)

    @mock.patch("plugins.collection_sources.views.render")
    def test_index_counts_sources(self, render):
        render.return_value = "ok"
        views.index(self._request(self.editor))
        articles = {a.pk: a.source_count for a in render.call_args[0][2]["articles"]}
        self.assertEqual(articles[self.published.pk], 1)
