from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Journal(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    issn = models.CharField(max_length=32, blank=True)

    def __str__(self) -> str:
        return self.name


class Issue(models.Model):
    DRAFT = "draft"
    PUBLISHED = "published"
    STATUS_CHOICES = [
        (DRAFT, "Draft"),
        (PUBLISHED, "Published"),
    ]

    journal = models.ForeignKey(
        Journal, related_name="issues", on_delete=models.CASCADE, null=True, blank=True
    )
    volume = models.PositiveIntegerField()
    number = models.PositiveIntegerField()
    year = models.PositiveIntegerField()
    title = models.CharField(max_length=255, blank=True)
    slug = models.SlugField(unique=True, blank=True)
    publication_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-year", "-volume", "-number"]
        unique_together = ("volume", "number", "year")

    def __str__(self) -> str:
        return f"Vol {self.volume}, No {self.number} ({self.year})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"vol-{self.volume}-no-{self.number}-{self.year}")
        super().save(*args, **kwargs)


class Article(models.Model):
    DRAFT = "draft"
    PUBLISHED = "published"
    STATUS_CHOICES = [
        (DRAFT, "Draft"),
        (PUBLISHED, "Published"),
    ]

    issue = models.ForeignKey(
        Issue, related_name="articles", on_delete=models.SET_NULL, null=True, blank=True
    )
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    authors = models.CharField(max_length=255)
    affiliations = models.CharField(max_length=255, blank=True)
    abstract = models.TextField(blank=True)
    keywords = models.CharField(max_length=255, blank=True)
    category = models.CharField(max_length=150, blank=True)
    pdf = models.FileField(upload_to="articles/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=DRAFT)
    publication_date = models.DateField(null=True, blank=True)
    view_count = models.PositiveIntegerField(default=0)
    from_submission = models.ForeignKey(
        "submissions.Submission",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-publication_date", "-created_at"]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.status == self.PUBLISHED and not self.publication_date:
            self.publication_date = timezone.now().date()
        super().save(*args, **kwargs)

    @property
    def is_published(self) -> bool:
        return self.status == self.PUBLISHED
