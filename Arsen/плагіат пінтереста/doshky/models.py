from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Board(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="boards",
    )
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=90, blank=True)
    description = models.TextField(blank=True, max_length=500)
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "slug"], name="unique_board_slug_per_owner"
            )
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True) or "board"
            slug, n = base, 1
            while Board.objects.filter(owner=self.owner, slug=slug).exists():
                n += 1
                slug = f"{base}-{n}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Save(models.Model):
    """Один пін, збережений на одну дошку одним користувачем."""
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name="saves")
    pin = models.ForeignKey("pins.Pin", on_delete=models.CASCADE, related_name="saves")
    saved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saves",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["board", "pin"], name="unique_pin_per_board"
            )
        ]

    def __str__(self):
        return f"{self.pin} → {self.board}"
