from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from django.core.exceptions import ValidationError

from .models import Position, Employee, Visitor, validate_adult
from catalog.models import Hall


class AccountsModelsTest(TestCase):
    def setUp(self):
        # создаем базу для тестов
        self.user1 = User.objects.create_user(username='testuser', password='123')
        self.pos = Position.objects.create(title='Экскурсовод', salary=1000)

    def test_visitor_str(self):
        v = Visitor.objects.create(
            user=self.user1, last_name='Иванов', first_name='Иван',
            birth_date='2000-01-01', phone='+375 (29) 111-22-33'
        )
        self.assertEqual(str(v), 'Иванов Иван')

    def test_employee_full_name_and_str(self):
        e = Employee.objects.create(
            user=self.user1, last_name='Петров', first_name='Петр', middle_name='Петрович',
            birth_date='1990-05-05', phone='+375 (29) 222-33-44', position=self.pos
        )
        # проверка проперти
        self.assertEqual(e.full_name, 'Петров Петр Петрович')
        # проверка __str__
        self.assertEqual(str(e), 'Петров Петр Петрович — Экскурсовод')

    def test_age_validator_error(self):
        kid_date = timezone.localdate() - timedelta(days=10*365) # типа 10 лет
        with self.assertRaises(ValidationError):
            validate_adult(kid_date)


class AccountsViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.visitor_user = User.objects.create_user(username='visitor', password='password123')
        self.visitor = Visitor.objects.create(
            user=self.visitor_user, last_name='Смирнов', first_name='Алексей',
            birth_date='1995-01-01', phone='+375 (29) 000-00-00'
        )

        self.admin = User.objects.create_superuser(username='admin', password='adminpassword')
        
        # должность для тестов админки
        self.pos = Position.objects.create(title='Охранник', salary=600)

    def test_contacts_list_view(self):
        response = self.client.get('/accounts/contacts/')
        self.assertEqual(response.status_code, 200)
        
        # с параметром поиска
        response2 = self.client.get(reverse('accounts:contacts') + '?q=Петров&floor=1')
        self.assertEqual(response2.status_code, 200)

    def test_register_get(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_profile_redirect_anonymous(self):
        # неавторизованного должно кидать на логин
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_visitor_access(self):
        self.client.login(username='visitor', password='password123')
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        # проверяем что юзается нужный шаблон
        self.assertTemplateUsed(response, 'accounts/profile_visitor.html')


class AdminEmployeeCrudTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(username='admin', password='adminpassword')
        self.pos = Position.objects.create(title='Смотритель', salary=700)
        self.hall = Hall.objects.create(number=1, name='Зал 1', floor=1, area=100)

    def test_employee_list_access(self):
        # без админки не пустит
        response = self.client.get(reverse('accounts:employee-list'))
        self.assertEqual(response.status_code, 302)

        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(reverse('accounts:employee-list'))
        self.assertEqual(response.status_code, 200)

    def test_create_employee_post(self):
        self.client.login(username='admin', password='adminpassword')
        
        data = {
            'username': 'new_emp',
            'password': '123',
            'email': 'emp@mail.com',
            'last_name': 'Новый',
            'first_name': 'Сотрудник',
            'middle_name': 'Тестович', 
            'birth_date': '1990-01-01',
            'phone': '+375 (29) 123-45-67',
            'hired_at': '2023-01-01',
            'position': self.pos.id,
            'hall': self.hall.id,
            'duties': 'Тестовые обязанности'
        }
        
        response = self.client.post(reverse('accounts:employee-create'), data)
        # редирект при успехе
        self.assertEqual(response.status_code, 302) 
        
        # проверяем что юзер и сотрудник создались
        self.assertTrue(User.objects.filter(username='new_emp').exists())
        self.assertTrue(Employee.objects.filter(last_name='Новый').exists())

    def test_delete_employee(self):
        self.client.login(username='admin', password='adminpassword')
        
        # создаем жертву
        u = User.objects.create_user(username='todelete', password='123')
        e = Employee.objects.create(
            user=u, last_name='Удаляемый', first_name='Тест',
            birth_date='1980-01-01', phone='+375 (29) 000-00-00', position=self.pos
        )

        response = self.client.post(reverse('accounts:employee-delete', args=[e.id]))
        self.assertEqual(response.status_code, 302)
        
        # проверяем что рил удалилось (и юзер тоже каскадом)
        self.assertFalse(Employee.objects.filter(id=e.id).exists())
        self.assertFalse(User.objects.filter(username='todelete').exists())