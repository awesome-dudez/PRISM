from django.db.models import F
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from core.models import Announcement, Page
from journal.models import Article, Issue


def home(request):
    latest_issue = (
        Issue.objects.filter(status=Issue.PUBLISHED)
        .order_by("-publication_date", "-year", "-volume")
        .first()
    )
    about_page = Page.objects.filter(slug="about", status=Page.PUBLISHED).first()
    editorial_page = Page.objects.filter(
        slug__in=["editorial-board", "editorial_board"], status=Page.PUBLISHED
    ).first()
    latest_articles = (
        Article.objects.filter(status=Article.PUBLISHED)
        .order_by("-publication_date", "-created_at")[:4]
    )
    announcements = Announcement.objects.filter(is_active=True, show_on_home=True)[
        :3
    ]

    return render(
        request,
        "public/home.html",
        {
            "latest_issue": latest_issue,
            "latest_articles": latest_articles,
            "announcements": announcements,
            "about_page": about_page,
            "editorial_page": editorial_page,
        },
    )


def issue_list(request):
    issues = Issue.objects.filter(status=Issue.PUBLISHED).order_by(
        "-year", "-volume", "-number"
    )
    return render(request, "public/issues_list.html", {"issues": issues})


def issue_detail(request, year, slug):
    issue = get_object_or_404(Issue, year=year, slug=slug, status=Issue.PUBLISHED)
    articles = issue.articles.filter(status=Article.PUBLISHED).order_by("title")
    return render(
        request,
        "public/issue_detail.html",
        {
            "issue": issue,
            "articles": articles,
        },
    )


def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, status=Article.PUBLISHED)
    Article.objects.filter(pk=article.pk).update(view_count=F("view_count") + 1)
    return render(request, "public/article_detail.html", {"article": article})


def page_detail(request, slug=None):
    """
    Render a CMS page. For the common /about/ route, auto-create a placeholder
    page if it does not yet exist to avoid 404 on fresh installs.
    """
    if not slug:
        slug = "about"

    page = Page.objects.filter(slug=slug, status=Page.PUBLISHED).first()
    if not page and slug == "about":
        page = Page.objects.create(
            slug="about",
            title="About",
            body="Update this About page content in the admin.",
            status=Page.PUBLISHED,
        )

    if not page:
        raise Http404("Page not found")

    return render(request, "public/page_detail.html", {"page": page})
