from django import forms

from core.models import Announcement, Page, SiteSettings


def _style_fields(form_instance):
    for field in form_instance.fields.values():
        base_class = "w-full rounded border border-slate-300 p-2"
        if getattr(field.widget, "input_type", "") == "checkbox":
            field.widget.attrs["class"] = "h-4 w-4 text-blue-600"
        else:
            existing = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{base_class} {existing}".strip()


class PageForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_fields(self)

    class Meta:
        model = Page
        fields = ["title", "slug", "body", "status"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 8}),
        }


class AnnouncementForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_fields(self)

    class Meta:
        model = Announcement
        fields = [
            "title",
            "summary",
            "body",
            "publish_date",
            "show_on_home",
            "is_active",
        ]
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
            "body": forms.Textarea(attrs={"rows": 6}),
            "publish_date": forms.DateInput(attrs={"type": "date"}),
        }


class SiteSettingsForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_fields(self)

    class Meta:
        model = SiteSettings
        fields = [
            "journal_name",
            "contact_email",
            "contact_phone",
            "contact_address",
            "logo",
            "call_for_papers",
        ]
        widgets = {
            "contact_address": forms.Textarea(attrs={"rows": 3}),
            "call_for_papers": forms.Textarea(attrs={"rows": 4}),
        }
