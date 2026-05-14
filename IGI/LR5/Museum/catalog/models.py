from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _
import logging

logger = logging.getLogger(__name__)

class ArtType(models.Model):
    name = models.CharField(_("Название"), max_length=100, unique=True)
    description = models.TextField(_("Описание"), blank=True)

    class Meta:
        verbose_name = _("Вид искусства")
        verbose_name_plural = _("Виды искусства")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

class Hall(models.Model):
    number = models.PositiveSmallIntegerField(_("Номер зала"), unique=True, validators=[MinValueValidator(1), MaxValueValidator(999)])
    name = models.CharField(_("Название"), max_length=150)
    floor = models.PositiveSmallIntegerField(_("Этаж"), validators=[MinValueValidator(1), MaxValueValidator(10)])
    area = models.DecimalField(_("Площадь, м²"), max_digits=7, decimal_places=2, validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = _("Зал")
        verbose_name_plural = _("Залы")
        ordering = ["floor", "number"]

    def __str__(self) -> str:
        return f"№{self.number} — {self.name} (этаж {self.floor})"

class Exhibit(models.Model):
    name = models.CharField(_("Название"), max_length=200)
    art_type = models.ForeignKey(ArtType, on_delete=models.PROTECT, related_name="exhibits", verbose_name=_("Вид искусства"))
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name="exhibits", verbose_name=_("Зал размещения"))
    curator = models.ForeignKey('accounts.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name="curated_exhibits", verbose_name=_("Смотрящий сотрудник"))
    author = models.CharField(_("Автор"), max_length=150, blank=True)
    description = models.TextField(_("Описание"), blank=True)
    photo = models.ImageField(_("Фотография"), upload_to="exhibits/", blank=True, null=True)
    received_at = models.DateField(_("Дата поступления в музей"))
    created_year = models.IntegerField(_("Год создания"), validators=[MinValueValidator(-3000), MaxValueValidator(2100)], null=True, blank=True)

    class Meta:
        verbose_name = _("Экспонат")
        verbose_name_plural = _("Экспонаты")
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.art_type})"

class Exhibition(models.Model):
    title = models.CharField(_("Название выставки"), max_length=200)
    description = models.TextField(_("Описание"), blank=True)
    start_date = models.DateField(_("Дата начала"))
    end_date = models.DateField(_("Дата окончания"))
    exhibits = models.ManyToManyField(Exhibit, related_name="exhibitions", verbose_name=_("Экспонаты"))
    halls = models.ManyToManyField(Hall, related_name="exhibitions", verbose_name=_("Залы"))

    price_adult = models.DecimalField(_("Цена входа (Взрослый), BYN"), max_digits=7, decimal_places=2, default=10.00)
    price_child = models.DecimalField(_("Цена входа (Детский), BYN"), max_digits=7, decimal_places=2, default=5.00)

    class Meta:
        verbose_name = _("Выставка")
        verbose_name_plural = _("Выставки")
        ordering = ["-start_date"]

    def clean(self) -> None:
        super().clean()
        if self.end_date < self.start_date:
            logger.warning(f"Ошибка валидации выставки '{self.title}': дата окончания {self.end_date} раньше даты начала {self.start_date}")
            raise ValidationError(_("Дата окончания не может быть раньше даты начала."))
        logger.debug(f"Выставка '{self.title}' успешно прошла валидацию")
        
    def __str__(self) -> str:
        return self.title
    

class Exposition(models.Model):
    title = models.CharField(_("Название экспозиции (Постоянная)"), max_length=200)
    description = models.TextField(_("Описание"), blank=True)
    exhibits = models.ManyToManyField(Exhibit, related_name="expositions", verbose_name=_("Экспонаты"))
    halls = models.ManyToManyField(Hall, related_name="expositions", verbose_name=_("Залы"))

    price_adult = models.DecimalField(_("Цена входа (Взрослый), BYN"), max_digits=7, decimal_places=2, default=10.00)
    price_child = models.DecimalField(_("Цена входа (Детский), BYN"), max_digits=7, decimal_places=2, default=5.00)

    class Meta:
        verbose_name = _("Экспозиция")
        verbose_name_plural = _("Экспозиции (Постоянные)")
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title