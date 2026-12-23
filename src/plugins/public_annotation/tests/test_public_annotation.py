import json
from unittest import mock

from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory, TestCase

from plugins.public_annotation import hooks, logic, plugin_settings, views
from utils.testing import helpers


class PublicAnnotationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.press = helpers.create_press()
        cls.journal, cls.other_journal = helpers.create_journals()
        plugin_settings.install()
        cls.editor = helpers.create_editor(cls.journal)
        cls.author = helpers.create_author(cls.journal)
        cls.factory = RequestFactory()

    def _request(self, user, method="get", data=None, journal=None):
        path = "/plugins/public-annotation/"
        request = (
            self.factory.post(path, data or {})
            if method == "post"
            else self.factory.get(path)
        )
        request.user = user
        request.journal = journal or self.journal
        request.press = self.press
        request.repository = None
        request.session = {}
        request._messages = FallbackStorage(request)
        return request

    # Settings and hook

    def test_off_by_default(self):
        self.assertFalse(logic.get_settings(self.journal)["enabled"])
        context = {"request": self._request(AnonymousUser())}
        self.assertEqual(hooks.embed_hook(context), "")

    def test_hook_embeds_hypothesis_with_config_when_on(self):
        logic.save_settings(self.journal, enabled=True, show_highlights="always")
        html = hooks.embed_hook({"request": self._request(AnonymousUser())})
        self.assertIn('<script src="https://hypothes.is/embed.js" async>', html)
        config = json.loads(
            html.split('class="js-hypothesis-config">')[1].split("</script>")[0]
        )
        self.assertEqual(config["showHighlights"], "always")
        self.assertEqual(config["branding"]["accentColor"], logic.ACCENT)

    def test_setting_is_per_journal(self):
        logic.save_settings(self.journal, enabled=True, show_highlights="always")
        request = self._request(AnonymousUser(), journal=self.other_journal)
        self.assertEqual(hooks.embed_hook({"request": request}), "")

    def test_unknown_highlight_value_falls_back(self):
        logic.save_settings(self.journal, enabled=True, show_highlights="<script>")
        self.assertEqual(
            logic.get_settings(self.journal)["show_highlights"], "whenSidebarOpen"
        )

    # Permissions: the upstream annotators plugin had none

    def test_anonymous_visitor_cannot_change_settings(self):
        logic.save_settings(self.journal, enabled=True, show_highlights="always")
        request = self._request(AnonymousUser(), method="post", data={})
        response = views.index(request)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
        self.assertTrue(logic.get_settings(self.journal)["enabled"])

    def test_author_cannot_change_settings(self):
        logic.save_settings(self.journal, enabled=True, show_highlights="always")
        request = self._request(self.author, method="post", data={})
        with self.assertRaises(PermissionDenied):
            views.index(request)
        self.assertTrue(logic.get_settings(self.journal)["enabled"])

    def test_editor_can_turn_it_on(self):
        request = self._request(
            self.editor,
            method="post",
            data={"enable_hypothesis": "on", "show_highlights": "always"},
        )
        response = views.index(request)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            logic.get_settings(self.journal),
            {"enabled": True, "show_highlights": "always"},
        )

    @mock.patch("plugins.public_annotation.views.render")
    def test_editor_sees_settings_page(self, render):
        render.return_value = "ok"
        views.index(self._request(self.editor))
        context = render.call_args[0][2]
        self.assertFalse(context["settings"]["enabled"])
