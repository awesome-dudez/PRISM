from pathlib import Path

from django import forms

from submissions.models import Submission

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}


class SubmissionForm(forms.ModelForm):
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
        model = Submission
        fields = [
            "name",
            "email",
            "affiliation",
            "title",
            "discipline",
            "message",
            "file",
        ]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_file(self):
        uploaded = self.cleaned_data.get("file")
        if not uploaded:
            return uploaded

        extension = Path(uploaded.name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError("Please upload a PDF or Word document.")

        if uploaded.size > 10 * 1024 * 1024:
            raise forms.ValidationError("File too large (10 MB limit).")
        return uploaded
