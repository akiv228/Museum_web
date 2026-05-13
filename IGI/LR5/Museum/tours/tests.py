from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.cache import cache
from decimal import Decimal

from .models import Excursion
from accounts.models import Employee, Position
from catalog.models import Exhibition, Hall, ArtType


class ToursViewsTest(TestCase):
    def setUp(self):
        cache.clear()
        
        self.client = Client()
        
        self.user_guide = User.objects.create_user(username='guide', password='guidepass')
        self.pos = Position.objects.create(title='Гид', salary=1000)
        self.guide = Employee.objects.create(
            user=self.user_guide,
            last_name='Петров',
            first_name='Петр',
            birth_date='1985-05-05',
            phone='+375 (29) 222-33-44',
            position=self.pos
        )
        
        self.visitor_user = User.objects.create_user(username='visitor', password='vispass')
        self.visitor = Employee.objects.create(
            user=self.visitor_user,
            last_name='Сидоров',
            first_name='Сидр',
            birth_date='1995-03-03',
            phone='+375 (29) 333-44-55',
            position=self.pos
        )
        
        self.admin = User.objects.create_superuser(username='admin', password='adminpass')
        
        self.exc1 = Excursion.objects.create(
            code='TOUR01',
            name='Историческая экскурсия',
            description='Про историю',
            guide=self.guide,
            group_size=10,
            price=30.00
        )
        
        self.exc2 = Excursion.objects.create(
            code='TOUR02',
            name='Арт-тур',
            description='Про искусство',
            guide=self.guide,
            group_size=20,
            price=55.00
        )

    def test_excursion_list_get(self):
        response = self.client.get('/tours/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tours/excursions.html')
        self.assertEqual(len(response.context['excursions']), 2)

    def test_excursion_list_search_by_name(self):
        response = self.client.get('/tours/?q=Историческая')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['excursions']), 1)
        self.assertEqual(response.context['excursions'][0].code, 'TOUR01')

    def test_excursion_list_search_by_guide(self):
        response = self.client.get('/tours/?q=Петров')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['excursions']), 2)

    def test_excursion_list_sort_by_name_asc(self):
        response = self.client.get('/tours/?sort=name')
        self.assertEqual(response.status_code, 200)
        names = [e.name for e in response.context['excursions']]
        self.assertEqual(names, ['Арт-тур', 'Историческая экскурсия'])

    def test_excursion_list_sort_by_price_desc(self):
        response = self.client.get('/tours/?sort=-price')
        self.assertEqual(response.status_code, 200)
        prices = [float(e.price) for e in response.context['excursions']]
        self.assertEqual(prices, [55.0, 30.0])

    def test_excursion_list_empty_search(self):
        response = self.client.get('/tours/?q=несуществующая')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['excursions']), 0)

    def test_excursion_list_superuser_context(self):
        self.client.login(username='admin', password='adminpass')
        response = self.client.get('/tours/')
        self.assertTrue(response.context['is_superuser'])
        self.assertFalse(response.context['is_visitor'])

    def test_excursion_list_anonymous_context(self):
        response = self.client.get('/tours/')
        self.assertFalse(response.context['is_visitor'])
        self.assertFalse(response.context['is_superuser'])
