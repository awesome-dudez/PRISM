from django.db import models


class Submission(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        SEEN = "seen", "Seen"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    name = models.CharField(max_length=200)
    email = models.EmailField()
    affiliation = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=255)
    discipline = models.CharField(max_length=150, blank=True)
    message = models.TextField(blank=True)
    file = models.FileField(upload_to="submissions/")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NEW
    )
    internal_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} by {self.name}"
