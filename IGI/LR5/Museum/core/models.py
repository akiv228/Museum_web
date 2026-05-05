from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class CompanyInfo(models.Model):
    name = models.CharField(_("Название музея"), max_length=200)
    logo = models.ImageField(_("Логотип"), upload_to="company/", blank=True, null=True)
    video_url = models.URLField(_("Ссылка на видео"), blank=True)
    history = models.TextField(_("История по годам"))
    requisites = models.TextField(_("Реквизиты"))
    updated_at = models.DateTimeField(_("Дата обновления"), auto_now=True)

    class Meta:
        verbose_name = _("О компании")
        verbose_name_plural = _("О компании")

    def __str__(self) -> str:
        return self.name

class FAQ(models.Model):
    question = models.CharField(_("Вопрос/термин"), max_length=300)
    answer = models.TextField(_("Ответ/определение"))
    added_at = models.DateField(_("Дата добавления"), default=timezone.localdate)

    class Meta:
        verbose_name = _("Термин / FAQ")
        verbose_name_plural = _("Словарь терминов и FAQ")
        ordering = ["question"] 

    def __str__(self) -> str:
        return self.question

class PrivacyPolicy(models.Model):
    title = models.CharField(_("Заголовок"), max_length=200, default=_("Политика конфиденциальности"))
    content = models.TextField(_("Текст"), blank=True)
    updated_at = models.DateTimeField(_("Дата обновления"), auto_now=True)

    class Meta:
        verbose_name = _("Политика конфиденциальности")
        verbose_name_plural = _("Политика конфиденциальности")

    def __str__(self) -> str:
        return self.title

class Vacancy(models.Model):
    title = models.CharField(_("Название вакансии"), max_length=200)
    description = models.TextField(_("Описание"))
    salary = models.DecimalField(
        _("Зарплата, BYN"),
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    is_active = models.BooleanField(_("Активна"), default=True)
    created_at = models.DateTimeField(_("Дата публикации"), auto_now_add=True)

    class Meta:
        verbose_name = _("Вакансия")
        verbose_name_plural = _("Вакансии")
        ordering = ["-created_at"] # cначала новые

    def __str__(self) -> str:
        return self.title