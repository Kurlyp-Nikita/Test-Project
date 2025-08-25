from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Count


class Source(models.Model):
    SOURCE_TYPES = [
        ('movie', 'Фильм'),
        ('book', 'Книга'),
        ('other', 'Другое'),
    ]

    name = models.CharField(max_length=255, unique=True)
    type = models.CharField(max_length=20, choices=SOURCE_TYPES, default='other')

    class Meta:
        ordering = ['name']

    def __str__(self) -> str:
        return f"{self.name}"


class Quote(models.Model):
    text = models.TextField(unique=True)
    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name='quotes')
    weight = models.PositiveIntegerField(default=1)

    views = models.PositiveIntegerField(default=0)
    likes = models.IntegerField(default=0)
    dislikes = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['weight']),
            models.Index(fields=['-likes']),
        ]
        ordering = ['-likes', '-created_at']

    def clean(self):
        if self.weight < 1:
            raise ValidationError({'weight': 'Вес должен быть положительным.'})
        if self.source_id:
            existing_count = Quote.objects.filter(source=self.source).exclude(pk=self.pk).count()
            if existing_count >= 3:
                raise ValidationError('У источника не может быть более 3 цитат одновременно.')

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def score(self) -> int:
        return self.likes - self.dislikes

    def __str__(self) -> str:
        return f"{self.text[:60]}..."
