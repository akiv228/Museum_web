from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


class Excursion(models.Model):
    code = models.CharField(_("Код экскурсии"), max_length=20, unique=True)
    name = models.CharField(_("Название"), max_length=200)
    description = models.TextField(_("Описание"), blank=True)
    guide = models.ForeignKey('accounts.Employee', on_delete=models.PROTECT, related_name="excursions", verbose_name=_("Экскурсовод"))
    exhibition = models.ForeignKey('catalog.Exhibition', on_delete=models.SET_NULL, null=True, blank=True, related_name="excursions", verbose_name=_("Выставка"))
    group_size = models.PositiveSmallIntegerField(_("Макс. человек в группе"), validators=[MinValueValidator(1), MaxValueValidator(100)])
    price = models.DecimalField(_("Единая цена за экскурсию, BYN"), max_digits=7, decimal_places=2, validators=[MinValueValidator(0)], default=30.00)

    class Meta:
        verbose_name = _("Экскурсия")
        verbose_name_plural = _("Экскурсии")
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.code}: {self.name}"