import logging
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)


class PromoCode(models.Model):
    code = models.CharField(_("Код"), max_length=30, unique=True)
    discount_percent = models.PositiveSmallIntegerField(_("Скидка, %"), validators=[MinValueValidator(1), MaxValueValidator(90)])
    valid_from = models.DateField(_("Действует с"))
    valid_to = models.DateField(_("Действует до"))
    is_archived = models.BooleanField(_("В архиве"), default=False)

    class Meta:
        verbose_name = _("Промокод")
        verbose_name_plural = _("Промокоды")
        ordering = ["-valid_to"]

    def clean(self) -> None:
        super().clean()
        if self.valid_to and self.valid_from and self.valid_to < self.valid_from:
            logger.warning(f"Ошибка валидации промокода '{self.code}': дата окончания {self.valid_to} раньше даты начала {self.valid_from}")
            raise ValidationError(_("Дата окончания не может быть раньше даты начала действия."))

    @property
    def is_active(self) -> bool:
        today = timezone.localdate()
        return not self.is_archived and self.valid_from <= today <= self.valid_to

    def __str__(self) -> str:
        return f"{self.code} (-{self.discount_percent}%)"


class Ticket(models.Model):
    class DayType(models.TextChoices):
        WEEKDAY = "WD", _("Будний день")
        WEEKEND = "WE", _("Выходной день")

    class AgeGroup(models.TextChoices):
        CHILD = "CH", _("Ребенок")
        ADULT = "AD", _("Взрослый")

    visitor = models.ForeignKey('accounts.Visitor', on_delete=models.CASCADE, related_name="tickets", verbose_name=_("Посетитель"))
    excursion = models.ForeignKey('tours.Excursion', on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets", verbose_name=_("Экскурсия"))
    exposition = models.ForeignKey('catalog.Exposition', on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets", verbose_name=_("Экспозиция (Постоянная)"))
    exhibition = models.ForeignKey('catalog.Exhibition', on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets", verbose_name=_("Выставка"))
    age_group = models.CharField(_("Возрастная категория"), max_length=2, choices=AgeGroup.choices, default=AgeGroup.ADULT)
    visit_date = models.DateTimeField(_("Дата и время посещения"), null=True, blank=True)
    day_type = models.CharField(_("Тип дня"), max_length=2, choices=DayType.choices, default=DayType.WEEKDAY)
    price = models.DecimalField(_("Цена, BYN"), max_digits=7, decimal_places=2, validators=[MinValueValidator(0)])
    promo_code = models.ForeignKey(PromoCode, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets", verbose_name=_("Промокод"))
    purchased_at = models.DateTimeField(_("Дата покупки"), auto_now_add=True)

    class Meta:
        verbose_name = _("Билет")
        verbose_name_plural = _("Билеты")
        ordering = ["-purchased_at"]

    def clean(self):
        targets = [self.excursion, self.exhibition, self.exposition]
        filled_targets = [t for t in targets if t is not None]
        
        if len(filled_targets) == 0:
            raise ValidationError("Выберите назначение билета (Экспозицию, Выставку ИЛИ Экскурсию).")
        if len(filled_targets) > 1:
            raise ValidationError("Билет не может быть одновременно на несколько разных мероприятий.")

    def __str__(self) -> str:
        if self.excursion:
            return f"Билет #{self.pk} на Экскурсию"
        elif self.exhibition:
            return f"Билет #{self.pk} на Выставку"
        return f"Билет #{self.pk} на Экспозицию"