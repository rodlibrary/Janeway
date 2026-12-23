from django.urls import re_path

from plugins.collection_sources import views

urlpatterns = [
    re_path(r"^$", views.index, name="collection_sources_index"),
    re_path(
        r"^article/(?P<article_id>\d+)/$",
        views.manage_article,
        name="collection_sources_article",
    ),
    re_path(r"^feed\.json$", views.feed, name="collection_sources_feed"),
]
