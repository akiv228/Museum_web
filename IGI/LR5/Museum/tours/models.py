from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

class Excursion(models.Model):
    code = models.CharField(_("Код экскурсии"), max_length=20, unique=True)
    name = models.CharField(_("Наименование"), max_length=200)
    guide = models.ForeignKey('accounts.Employee', on_delete=models.PROTECT, related_name="excursions", verbose_name=_("Экскурсовод"))
    exhibition = models.ForeignKey('catalog.Exhibition', on_delete=models.SET_NULL, null=True, blank=True, related_name="excursions", verbose_name=_("Выставка"))
    date_held = models.DateTimeField(_("Дата и время проведения"))
    group_size = models.PositiveSmallIntegerField(_("Количество людей в группе"), validators=[MinValueValidator(1), MaxValueValidator(100)])
    price = models.DecimalField(_("Стоимость, BYN"), max_digits=7, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        verbose_name = _("Экскурсия")
        verbose_name_plural = _("Экскурсии")
        ordering = ["-date_held"]

    def __str__(self) -> str:
        return f"{self.code}: {self.name} ({self.date_held:%d/%m/%Y})"