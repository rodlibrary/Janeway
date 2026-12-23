from django.urls import re_path

from plugins.public_annotation import views

urlpatterns = [
    re_path(r"^$", views.index, name="public_annotation_index"),
]
