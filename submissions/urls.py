from django.urls import path

from submissions import views

app_name = "submissions"

urlpatterns = [
    path("submit-article/", views.submit_article, name="submit_article"),
]
