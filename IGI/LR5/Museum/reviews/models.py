from django.db import models
from django.utils.translation import gettext_lazy as _

class Review(models.Model):
    class Rating(models.IntegerChoices):
        ONE = 1, "★"
        TWO = 2, "★★"
        THREE = 3, "★★★"
        FOUR = 4, "★★★★"
        FIVE = 5, "★★★★★"

    visitor = models.ForeignKey('accounts.Visitor', on_delete=models.CASCADE, related_name="reviews", verbose_name=_("Посетитель"))
    rating = models.PositiveSmallIntegerField(_("Оценка"), choices=Rating.choices, default=Rating.FIVE)
    text = models.TextField(_("Текст отзыва"))
    created_at = models.DateTimeField(_("Дата"), auto_now_add=True)

    class Meta:
        verbose_name = _("Отзыв")
        verbose_name_plural = _("Отзывы")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Отзыв ({self.rating}★)"