from django.urls import path

from public import views

app_name = "public"

urlpatterns = [
    path("", views.home, name="home"),
    path("issues/", views.issue_list, name="issue_list"),
    path("issues/<int:year>/<slug:slug>/", views.issue_detail, name="issue_detail"),
    path("articles/<slug:slug>/", views.article_detail, name="article_detail"),
    path("pages/<slug:slug>/", views.page_detail, name="page_detail"),
    path("about/", views.page_detail, {"slug": "about"}, name="about_page"),
]
