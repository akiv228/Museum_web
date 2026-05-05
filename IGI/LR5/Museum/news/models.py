from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

class News(models.Model):
    title = models.CharField(_("Заголовок"), max_length=200)
    summary = models.CharField(_("Краткое содержание"), max_length=300)
    content = models.TextField(_("Полный текст статьи"))
    image = models.ImageField(_("Картинка"), upload_to="news/", blank=True, null=True)
    published_at = models.DateTimeField(_("Дата публикации"), default=timezone.now)
    author = models.ForeignKey('accounts.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name="news", verbose_name=_("Автор"))

    class Meta:
        verbose_name = _("Новость")
        verbose_name_plural = _("Новости")
        ordering = ["-published_at"]

    def __str__(self) -> str:
        return self.title