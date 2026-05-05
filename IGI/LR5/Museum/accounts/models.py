from datetime import date
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


PHONE_REGEX = RegexValidator(
    regex=r"^\+375 \((25|29|33|44)\) \d{3}-\d{2}-\d{2}$",
    message=_("Телефон должен быть в формате +375 (29) XXX-XX-XX (допустимые коды: 25, 29, 33, 44)."),
)

def validate_adult(birth_date: date) -> None:
    if birth_date is None:
        return
    today = timezone.localdate()
    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    if age < 18:
        raise ValidationError(_("Возраст должен быть не менее 18 лет (сейчас: %(age)d)."), params={"age": age})



class Position(models.Model):
    title = models.CharField(_("Название должности"), max_length=100, unique=True)
    salary = models.DecimalField(
        _("Базовая ставка, BYN"), max_digits=8, decimal_places=2, validators=[MinValueValidator(0)]
    )
    description = models.TextField(_("Описание обязанностей"), blank=True)

    class Meta:
        verbose_name = _("Должность")
        verbose_name_plural = _("Должности")
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title

class Employee(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="employee", verbose_name=_("Учётная запись")
    )
    last_name = models.CharField(_("Фамилия"), max_length=50)
    first_name = models.CharField(_("Имя"), max_length=50)
    middle_name = models.CharField(_("Отчество"), max_length=50, blank=True)
    birth_date = models.DateField(_("Дата рождения"), validators=[validate_adult])
    phone = models.CharField(_("Телефон"), max_length=20, validators=[PHONE_REGEX])
    email = models.EmailField(_("E-mail"), blank=True)
    position = models.ForeignKey(Position, on_delete=models.PROTECT, related_name="employees", verbose_name=_("Должность"))
    
    hall = models.ForeignKey(
        'catalog.Hall',  
        on_delete=models.SET_NULL, null=True, blank=True, related_name="employees", verbose_name=_("Закреплённый зал")
    )
    hired_at = models.DateField(_("Дата приёма на работу"), default=timezone.localdate)

    class Meta:
        verbose_name = _("Сотрудник")
        verbose_name_plural = _("Сотрудники")
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self) -> str:
        return " ".join(p for p in [self.last_name, self.first_name, self.middle_name] if p)

    def __str__(self) -> str:
        return f"{self.full_name} — {self.position}"

class Visitor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="visitor", verbose_name=_("Учётная запись")
    )
    last_name = models.CharField(_("Фамилия"), max_length=50)
    first_name = models.CharField(_("Имя"), max_length=50)
    birth_date = models.DateField(_("Дата рождения"), validators=[validate_adult])
    phone = models.CharField(_("Телефон"), max_length=20, validators=[PHONE_REGEX], blank=True)

    class Meta:
        verbose_name = _("Посетитель")
        verbose_name_plural = _("Посетители")
        ordering = ["last_name", "first_name"]

    def __str__(self) -> str:
        return f"{self.last_name} {self.first_name}"

class Contact(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name="contact_card", verbose_name=_("Сотрудник"))
    photo = models.ImageField(_("Фото"), upload_to="contacts/", blank=True, null=True)
    duties = models.TextField(_("Выполняемые работы"))
    phone = models.CharField(_("Телефон"), max_length=20, validators=[PHONE_REGEX])
    email = models.EmailField(_("E-mail"))

    class Meta:
        verbose_name = _("Контакт")
        verbose_name_plural = _("Контакты")

    def __str__(self) -> str:
        return f"Контакт: {self.employee.full_name}"