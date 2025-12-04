from django import forms

from journal.models import Article, Issue


class IssueForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            base_class = "w-full rounded border border-slate-300 p-2"
            if getattr(field.widget, "input_type", "") == "checkbox":
                field.widget.attrs["class"] = "h-4 w-4 text-blue-600"
            else:
                existing = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"{base_class} {existing}".strip()

    class Meta:
        model = Issue
        fields = [
            "journal",
            "volume",
            "number",
            "year",
            "title",
            "slug",
            "publication_date",
            "description",
            "status",
        ]
        widgets = {
            "publication_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class ArticleForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            base_class = "w-full rounded border border-slate-300 p-2"
            if getattr(field.widget, "input_type", "") == "checkbox":
                field.widget.attrs["class"] = "h-4 w-4 text-blue-600"
            else:
                existing = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"{base_class} {existing}".strip()

    class Meta:
        model = Article
        fields = [
            "issue",
            "title",
            "slug",
            "authors",
            "affiliations",
            "abstract",
            "keywords",
            "category",
            "pdf",
            "status",
            "publication_date",
        ]
        widgets = {
            "abstract": forms.Textarea(attrs={"rows": 5}),
            "publication_date": forms.DateInput(attrs={"type": "date"}),
        }
