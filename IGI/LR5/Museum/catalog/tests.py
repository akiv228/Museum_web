from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone

from .models import ArtType, Hall, Exhibit, Exhibition
from accounts.models import Employee, Position, Visitor


class CatalogViewsAccessTest(TestCase):    
    def setUp(self):
        self.client = Client()
        
        self.regular_user = User.objects.create_user(username='user', password='123')
        self.visitor = Visitor.objects.create(
            user=self.regular_user,
            last_name='Петров',
            first_name='Петр',
            birth_date='1990-01-01',
            phone='+375 (29) 111-22-33'
        )
       
        self.emp_user = User.objects.create_user(username='emp', password='123')
        self.position = Position.objects.create(title='Сотрудник', salary=1000)
        self.employee = Employee.objects.create(
            user=self.emp_user,
            last_name='Сидоров',
            first_name='Сидр',
            birth_date='1985-05-05',
            phone='+375 (29) 333-44-55',
            position=self.position
        )
    
        self.admin_user = User.objects.create_superuser(username='admin', password='123')
        self.art_type = ArtType.objects.create(name='Скульптура')
        self.hall = Hall.objects.create(number=2, name='Зал скульптуры', floor=1, area=200)
        self.exhibit = Exhibit.objects.create(
            name='Венера Милосская',
            art_type=self.art_type,
            hall=self.hall,
            received_at='2024-01-01'
        )

    def test_hall_list_public_access(self):
        response = self.client.get('/catalog/halls/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalog/halls.html')

    def test_exhibition_list_public_access(self):
        response = self.client.get('/catalog/exhibitions/')
        self.assertEqual(response.status_code, 200)

    def test_exhibit_list_staff_only(self):
        response = self.client.get('/catalog/exhibits/')
        self.assertEqual(response.status_code, 302)  
        
        self.client.login(username='user', password='123')
        response = self.client.get('/catalog/exhibits/')
        self.assertEqual(response.status_code, 403)
        
        self.client.login(username='emp', password='123')
        response = self.client.get('/catalog/exhibits/')
        self.assertEqual(response.status_code, 200)

    def test_exhibit_detail_staff_only(self):
        url = f'/catalog/exhibit/{self.exhibit.id}/'
        
        self.client.login(username='user', password='123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)
        
        self.client.login(username='emp', password='123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_hall_detail_staff_only(self):
        url = f'/catalog/hall/{self.hall.id}/'
        
        self.client.login(username='user', password='123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)
        
        self.client.login(username='emp', password='123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)


class CatalogViewsFunctionalityTest(TestCase):  
    def setUp(self):
        self.client = Client()
        
        self.user = User.objects.create_user(username='staff', password='123')
        self.position = Position.objects.create(title='Куратор', salary=1200)
        self.employee = Employee.objects.create(
            user=self.user,
            last_name='Кураторов',
            first_name='Куратор',
            birth_date='1980-01-01',
            phone='+375 (29) 999-88-77',
            position=self.position
        )
        self.client.login(username='staff', password='123')
        
        self.art_type = ArtType.objects.create(name='Графика')
        self.hall = Hall.objects.create(number=3, name='Графический зал', floor=2, area=120)
        
        self.exhibit1 = Exhibit.objects.create(
            name='Черный квадрат',
            art_type=self.art_type,
            hall=self.hall,
            curator=self.employee,
            author='Казимир Малевич',
            received_at='2024-06-01',
            created_year=1915
        )
        
        self.exhibit2 = Exhibit.objects.create(
            name='Аленушка',
            art_type=self.art_type,
            hall=self.hall,
            author='Виктор Васнецов',
            received_at='2023-01-15',
            created_year=1881
        )
        
        self.exhibition = Exhibition.objects.create(
            title='Авангард',
            start_date='2024-10-01',
            end_date='2024-12-31',
            price_adult=20,
            price_child=10
        )

    def test_exhibit_list_search(self):
        response = self.client.get('/catalog/exhibits/?q=квадрат')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Черный квадрат')
        self.assertNotContains(response, 'Аленушка')

    def test_exhibit_list_sorting(self):
        response = self.client.get('/catalog/exhibits/?sort=-received_at')
        self.assertEqual(response.status_code, 200)
        exhibits = response.context['exhibits']
        self.assertEqual(exhibits[0].name, 'Черный квадрат')

    def test_hall_list_search(self):
        """поиск залов по названию"""
        response = self.client.get('/catalog/halls/?q=Графический')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Графический зал')

    def test_hall_list_sort_by_floor(self):
        Hall.objects.create(number=1, name='Первый зал', floor=1, area=100)
        
        response = self.client.get('/catalog/halls/?sort=floor')
        halls = response.context['halls']
        self.assertEqual(halls[0].floor, 1)

    def test_exhibition_list_with_rates(self):
        self.client.logout()
        visitor_user = User.objects.create_user(username='visitor_user', password='123')
        Visitor.objects.create(
            user=visitor_user,
            last_name='Тестов',
            first_name='Тест',
            birth_date='1990-01-01',
            phone='+375 (29) 111-22-33'
        )
        self.client.login(username='visitor_user', password='123')
        
        response = self.client.get('/catalog/exhibitions/')
        self.assertEqual(response.status_code, 200)


class CatalogCRUDTest(TestCase):  
    def setUp(self):
        self.client = Client()
    
        self.admin = User.objects.create_superuser(username='admin', password='123')
    
        self.emp_user = User.objects.create_user(username='emp', password='123')
        self.position = Position.objects.create(title='Куратор', salary=1000)
        self.employee = Employee.objects.create(
            user=self.emp_user,
            last_name='Петров',
            first_name='Петр',
            birth_date='1985-05-05',
            phone='+375 (29) 555-66-77',
            position=self.position
        )
        
        self.art_type = ArtType.objects.create(name='Иконопись')
        self.hall = Hall.objects.create(number=5, name='Зал икон', floor=3, area=80)
        
        self.exhibit = Exhibit.objects.create(
            name='Троица',
            art_type=self.art_type,
            hall=self.hall,
            curator=self.employee,
            author='Андрей Рублев',
            received_at='2024-03-01'
        )

    def test_create_exhibit_as_employee(self):
        self.client.login(username='emp', password='123')
        
        today = timezone.localdate().isoformat()
        data = {
            'name': 'Новый экспонат',
            'art_type': self.art_type.id,
            'hall': self.hall.id,
            'author': 'Тестовый автор',
            'description': 'Описание',
            'received_at': today,
            'created_year': 2024,
        }
        
        response = self.client.post('/catalog/exhibit/add/', data)
        self.assertEqual(response.status_code, 302)
        
        new_exhibit = Exhibit.objects.filter(name='Новый экспонат').first()
        self.assertIsNotNone(new_exhibit)
        self.assertEqual(new_exhibit.curator, self.employee)

    def test_edit_exhibit_as_curator(self):
        self.client.login(username='emp', password='123')
        
        url = f'/catalog/exhibit/{self.exhibit.id}/edit/'
        data = {
            'name': 'Троица (отредактировано)',
            'art_type': self.art_type.id,
            'hall': self.hall.id,
            'author': 'Андрей Рублев',
            'received_at': '2024-03-01',
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        
        self.exhibit.refresh_from_db()
        self.assertEqual(self.exhibit.name, 'Троица (отредактировано)')

    def test_edit_other_employee_exhibit_forbidden(self):
        other_user = User.objects.create_user(username='other_emp', password='123')
        other_employee = Employee.objects.create(
            user=other_user,
            last_name='Другой',
            first_name='Куратор',
            birth_date='1990-01-01',
            phone='+375 (29) 777-88-99',
            position=self.position
        )
        
        other_exhibit = Exhibit.objects.create(
            name='Чужой экспонат',
            art_type=self.art_type,
            hall=self.hall,
            curator=other_employee,
            received_at='2024-01-01'
        )
        
        self.client.login(username='emp', password='123')
        url = f'/catalog/exhibit/{other_exhibit.id}/edit/'
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

    def test_delete_exhibit_as_admin(self):
        self.client.login(username='admin', password='123')
        url = f'/catalog/exhibit/{self.exhibit.id}/delete/'
        
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        
        self.assertFalse(Exhibit.objects.filter(id=self.exhibit.id).exists())

    def test_delete_exhibit_as_employee_forbidden(self):
        self.client.login(username='emp', password='123')
        url = f'/catalog/exhibit/{self.exhibit.id}/delete/'
        
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Exhibit.objects.filter(id=self.exhibit.id).exists())

    def test_exhibit_form_initial_curator(self):
        self.client.login(username='emp', password='123')
        response = self.client.get('/catalog/exhibit/add/')
        
        self.assertEqual(response.status_code, 200)


