from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from core.forms import AnnouncementForm, PageForm, SiteSettingsForm
from core.models import Announcement, Page, SiteSettings
from journal.forms import ArticleForm, IssueForm
from journal.models import Article, Issue
from submissions.models import Submission


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:dashboard_home")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard:dashboard_home")

    return render(request, "dashboard/login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    return redirect("dashboard:login")


@login_required
def dashboard_home(request):
    context = {
        "issue_count": Issue.objects.count(),
        "article_count": Article.objects.count(),
        "pending_submissions": Submission.objects.filter(
            status=Submission.Status.NEW
        ).count(),
        "latest_submissions": Submission.objects.all()[:5],
        "latest_articles": Article.objects.all()[:5],
    }
    return render(request, "dashboard/dashboard_home.html", context)


@login_required
def submission_list(request):
    status = request.GET.get("status")
    submissions = Submission.objects.all()
    if status:
        submissions = submissions.filter(status=status)
    return render(
        request,
        "dashboard/submissions_list.html",
        {"submissions": submissions, "status": status},
    )


@login_required
def submission_detail(request, pk):
    submission = get_object_or_404(Submission, pk=pk)
    if submission.status == Submission.Status.NEW:
        submission.status = Submission.Status.SEEN
        submission.save()

    if request.method == "POST":
        action = request.POST.get("action")
        submission.internal_notes = request.POST.get("internal_notes", "")
        if action == "seen":
            submission.status = Submission.Status.SEEN
            submission.save()
            messages.success(request, "Marked as seen.")
        elif action == "accept":
            submission.status = Submission.Status.ACCEPTED
            submission.save()
            messages.success(request, "Submission accepted. Prefill article draft.")
            return redirect(
                f"{reverse('dashboard:article_create')}?submission={submission.id}"
            )
        elif action == "reject":
            submission.status = Submission.Status.REJECTED
            submission.save()
            messages.info(request, "Submission rejected.")
        else:
            submission.save()

    return render(
        request,
        "dashboard/submission_detail.html",
        {"submission": submission},
    )


@login_required
def article_list(request):
    status = request.GET.get("status")
    articles = Article.objects.select_related("issue").all()
    if status:
        articles = articles.filter(status=status)
    return render(
        request,
        "dashboard/articles_list.html",
        {"articles": articles, "status": status},
    )


@login_required
def article_create(request):
    submission_id = request.GET.get("submission")
    source_submission = None
    initial = {}
    if submission_id:
        source_submission = Submission.objects.filter(pk=submission_id).first()
        if source_submission:
            initial = {
                "title": source_submission.title,
                "authors": source_submission.name,
            }

    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            if source_submission:
                article.from_submission = source_submission
            if article.status == Article.PUBLISHED and not article.publication_date:
                article.publication_date = timezone.now().date()
            article.save()
            messages.success(request, "Article created.")
            return redirect("dashboard:article_list")
    else:
        form = ArticleForm(initial=initial)

    return render(
        request,
        "dashboard/article_form.html",
        {"form": form, "source_submission": source_submission},
    )


@login_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            updated = form.save(commit=False)
            if updated.status == Article.PUBLISHED and not updated.publication_date:
                updated.publication_date = timezone.now().date()
            updated.save()
            messages.success(request, "Article updated.")
            return redirect("dashboard:article_list")
    else:
        form = ArticleForm(instance=article)

    return render(
        request,
        "dashboard/article_form.html",
        {"form": form, "article": article},
    )


@login_required
def issue_list(request):
    issues = Issue.objects.all()
    return render(request, "dashboard/issues_list.html", {"issues": issues})


@login_required
def issue_create(request):
    if request.method == "POST":
        form = IssueForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Issue created.")
            return redirect("dashboard:issue_list")
    else:
        form = IssueForm()

    return render(
        request, "dashboard/issue_form.html", {"form": form, "action": "Create"}
    )


@login_required
def issue_edit(request, pk):
    issue = get_object_or_404(Issue, pk=pk)
    if request.method == "POST":
        form = IssueForm(request.POST, instance=issue)
        if form.is_valid():
            form.save()
            messages.success(request, "Issue updated.")
            return redirect("dashboard:issue_list")
    else:
        form = IssueForm(instance=issue)

    return render(
        request,
        "dashboard/issue_form.html",
        {"form": form, "action": "Edit", "issue": issue},
    )


@login_required
def page_list(request):
    pages = Page.objects.all()
    return render(request, "dashboard/pages_list.html", {"pages": pages})


@login_required
def page_edit(request, slug):
    page, _ = Page.objects.get_or_create(
        slug=slug, defaults={"title": slug.replace("-", " ").title()}
    )
    if request.method == "POST":
        form = PageForm(request.POST, instance=page)
        if form.is_valid():
            form.save()
            messages.success(request, "Page saved.")
            return redirect("dashboard:page_list")
    else:
        form = PageForm(instance=page)

    return render(
        request,
        "dashboard/page_form.html",
        {"form": form, "page": page},
    )


@login_required
def announcement_list(request):
    announcements = Announcement.objects.all()
    return render(
        request,
        "dashboard/announcements_list.html",
        {"announcements": announcements},
    )


@login_required
def announcement_create(request):
    if request.method == "POST":
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Announcement created.")
            return redirect("dashboard:announcement_list")
    else:
        form = AnnouncementForm()
    return render(
        request,
        "dashboard/announcement_form.html",
        {"form": form, "action": "Create"},
    )


@login_required
def announcement_edit(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    if request.method == "POST":
        form = AnnouncementForm(request.POST, instance=announcement)
        if form.is_valid():
            form.save()
            messages.success(request, "Announcement updated.")
            return redirect("dashboard:announcement_list")
    else:
        form = AnnouncementForm(instance=announcement)
    return render(
        request,
        "dashboard/announcement_form.html",
        {"form": form, "announcement": announcement, "action": "Edit"},
    )


@login_required
def settings_view(request):
    settings_obj = SiteSettings.objects.first() or SiteSettings()
    if request.method == "POST":
        form = SiteSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Settings updated.")
            return redirect("dashboard:settings")
    else:
        form = SiteSettingsForm(instance=settings_obj)

    return render(request, "dashboard/settings.html", {"form": form})
