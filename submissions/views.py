from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from core.models import SiteSettings
from submissions.forms import SubmissionForm


def submit_article(request):
    if request.method == "POST":
        form = SubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save()

            settings_obj = SiteSettings.objects.first()
            admin_email = (
                settings_obj.contact_email
                if settings_obj
                else getattr(settings, "DEFAULT_FROM_EMAIL", "")
            )

            if admin_email:
                subject = f"New submission: {submission.title}"
                body = (
                    f"{submission.name} submitted a manuscript.\n\n"
                    f"Title: {submission.title}\n"
                    f"Email: {submission.email}\n"
                    f"Affiliation: {submission.affiliation}\n\n"
                    f"Message:\n{submission.message}"
                )
                try:
                    send_mail(subject, body, admin_email, [admin_email])
                except Exception:
                    # Fail silently; console backend will swallow during dev.
                    pass

            messages.success(
                request,
                "Thank you! Your manuscript has been submitted. We will be in touch soon.",
            )
            return redirect("submissions:submit_article")
    else:
        form = SubmissionForm()

    return render(
        request,
        "submissions/submit_article.html",
        {
            "form": form,
        },
    )
