from django import forms

from plugins.collection_sources.models import CollectionSource


class CollectionSourceForm(forms.ModelForm):
    class Meta:
        model = CollectionSource
        fields = ["title", "record_url", "manifest_url", "note", "order"]
        labels = {
            "record_url": "Digital Collections page",
            "manifest_url": "IIIF manifest",
        }

    def __init__(self, *args, article=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.article = article

    def clean_record_url(self):
        url = self.cleaned_data["record_url"]
        duplicate = CollectionSource.objects.filter(
            article=self.article, record_url=url
        ).exclude(pk=self.instance.pk)
        if self.article and duplicate.exists():
            raise forms.ValidationError("This item is already listed for the article.")
        return url

    def save(self, commit=True):
        source = super().save(commit=False)
        source.article = self.article
        if commit:
            source.save()
        return source
