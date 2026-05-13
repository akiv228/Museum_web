from django.test import TestCase, Client, RequestFactory
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.cache import cache
from unittest.mock import patch, Mock
from datetime import date

from core.models import CompanyInfo, FAQ, Vacancy, PrivacyPolicy
from core.context_processors import common_data
from core.middleware import RequestLoggingMiddleware, TimezoneMiddleware
from core.api_utils import get_exchange_rates, get_met_masterpiece
from accounts.models import Visitor, Employee, Position
from catalog.models import Hall, Exhibit, ArtType
from tickets.models import Ticket
from tours.models import Excursion



class CoreViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='12345')
        
        self.company_info = CompanyInfo.objects.create(
            name="Тестовый музей",
            history="История",
            requisites="Реквизиты"
        )
        self.faq_item = FAQ.objects.create(
            question="Что такое?",
            answer="Ответ"
        )
        self.vacancy_item = Vacancy.objects.create(
            title="Тестировщик",
            description="Описание",
            salary=1000,
            is_active=True
        )
        self.privacy_policy = PrivacyPolicy.objects.create(
            title="Политика",
            content="Контент"
        )
        
        self.admin = User.objects.create_superuser(username='admin', password='admin123')
        
        self.hall = Hall.objects.create(number=1, name="Зал 1", floor=1, area=100)
        self.art_type = ArtType.objects.create(name="Живопись")
        
        self.employee_user = User.objects.create_user(username='emp_user', password='emp123')
        self.position = Position.objects.create(title="Смотритель", salary=500)
        self.employee = Employee.objects.create(
            user=self.employee_user,
            last_name="Иванов",
            first_name="Иван",
            birth_date=date(1990, 1, 1),
            phone="+375 (29) 111-22-33",
            position=self.position
        )
        
        self.exhibit = Exhibit.objects.create(
            name="Тестовый экспонат",
            art_type=self.art_type,
            hall=self.hall,
            curator=self.employee,
            received_at=date(2025, 1, 1)
        )
        
        self.visitor_user = User.objects.create_user(username='visitor', password='visitor123')
        self.visitor = Visitor.objects.create(
            user=self.visitor_user,
            last_name="Петров",
            first_name="Петр",
            birth_date=date(1995, 5, 5),
            phone="+375 (29) 444-55-66"
        )
        
        self.excursion = Excursion.objects.create(
            code="TEST-001",
            name="Тестовая экскурсия",
            guide=self.employee,
            group_size=10,
            price=50
        )
        
        self.ticket = Ticket.objects.create(
            visitor=self.visitor,
            excursion=self.excursion,
            visit_date=date(2026, 6, 1),
            price=50
        )

    def test_home_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/home.html')
    
        self.client.login(username='visitor', password='visitor123')
        response2 = self.client.get(reverse('core:home'))
        self.assertEqual(response2.status_code, 200)

    def test_about_page(self):
        response = self.client.get(reverse('core:about'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(CompanyInfo.objects.count(), 1)
        self.assertContains(response, "Тестовый музей")

    def test_faq_page(self):
        response = self.client.get(reverse('core:faq'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(FAQ.objects.count(), 1)
        self.assertContains(response, "Что такое?")

    def test_vacancies_page(self):
        response = self.client.get(reverse('core:vacancies'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Vacancy.objects.filter(is_active=True).count(), 1)
        self.assertContains(response, "Тестировщик")
        self.assertContains(response, "1000")

    def test_privacy_page(self):
        response = self.client.get(reverse('core:privacy'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Политика")

    def test_analytics_redirect_for_non_admin(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.get(reverse('core:analytics'))
        self.assertEqual(response.status_code, 302)  
        
    def test_analytics_for_admin(self):
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('core:analytics'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/analytics.html')
        
    def test_analytics_with_filters(self):
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('core:analytics') + '?search_q=тест&recent_only=on&floor_num=1&season=summer')
        self.assertEqual(response.status_code, 200)


class CoreContextProcessorsTest(TestCase):
    def test_common_data_returns_context(self):
        request = Mock()
        context = common_data(request)
        
        self.assertIn('current_date_local', context)
        self.assertIn('user_timezone', context)
        self.assertIn('text_calendar', context)
        self.assertTrue(isinstance(context['text_calendar'], str))
        self.assertTrue(len(context['text_calendar']) > 0)


class CoreMiddlewareTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        
    def test_request_logging_middleware(self):
        request = self.factory.get('/')
        request.user = Mock()
        request.user.is_authenticated = False
        
        middleware = RequestLoggingMiddleware(lambda req: Mock(status_code=200))
        response = middleware(request)
        self.assertIsNotNone(response)
        
    def test_timezone_middleware_with_cookie(self):
        request = self.factory.get('/')
        request.COOKIES = {'django_timezone': 'Europe/Moscow'}
        
        middleware = TimezoneMiddleware(lambda req: Mock())
        response = middleware(request)
        self.assertIsNotNone(response)
        
    def test_timezone_middleware_without_cookie(self):
        request = self.factory.get('/')
        request.COOKIES = {}
        
        middleware = TimezoneMiddleware(lambda req: Mock())
        response = middleware(request)
        self.assertIsNotNone(response)
        
    def test_timezone_middleware_with_invalid_timezone(self):
        request = self.factory.get('/')
        request.COOKIES = {'django_timezone': 'Invalid/Zone'}
        
        middleware = TimezoneMiddleware(lambda req: Mock())
        response = middleware(request)
        self.assertIsNotNone(response)


class CoreApiUtilsTest(TestCase):
    def setUp(self):
        cache.clear()
        
    @patch('core.api_utils.requests.get')
    def test_get_exchange_rates_success(self, mock_get):
        mock_usd = Mock()
        mock_usd.json.return_value = {'Cur_OfficialRate': 3.2}
        mock_eur = Mock()
        mock_eur.json.return_value = {'Cur_OfficialRate': 3.5}
        
        mock_get.side_effect = [mock_usd, mock_eur]
        
        rates = get_exchange_rates()
        
        self.assertIn('USD', rates)
        self.assertIn('EUR', rates)
        self.assertEqual(float(rates['USD']), 3.2)
        self.assertEqual(float(rates['EUR']), 3.5)
        
    @patch('core.api_utils.requests.get')
    def test_get_exchange_rates_fallback_on_error(self, mock_get):
        mock_get.side_effect = Exception("Network error")
        
        rates = get_exchange_rates()
        
        self.assertIn('USD', rates)
        self.assertIn('EUR', rates)
        self.assertTrue(float(rates['USD']) > 0)
        
    @patch('core.api_utils.requests.get')
    def test_get_met_masterpiece_success(self, mock_get):
        mock_search = Mock()
        mock_search.json.return_value = {'objectIDs': [123, 456, 789]}
        
        mock_object = Mock()
        mock_object.json.return_value = {
            'title': 'Мона Лиза',
            'artistDisplayName': 'Леонардо да Винчи',
            'primaryImageSmall': 'http://example.com/image.jpg',
            'objectDate': '1503-1506',
            'objectURL': 'http://example.com'
        }
        
        mock_get.side_effect = [mock_search, mock_object]
        
        result = get_met_masterpiece()
        
        self.assertIsNotNone(result)
        self.assertEqual(result['title'], 'Мона Лиза')
        self.assertEqual(result['artist'], 'Леонардо да Винчи')
        
    @patch('core.api_utils.requests.get')
    def test_get_met_masterpiece_no_images(self, mock_get):
        mock_search = Mock()
        mock_search.json.return_value = {'objectIDs': []}
        
        mock_get.return_value = mock_search
        
        result = get_met_masterpiece()
        self.assertIsNone(result)
        
    @patch('core.api_utils.requests.get')
    def test_get_met_masterpiece_network_error(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        result = get_met_masterpiece()
        self.assertIsNone(result)
        
    def test_exchange_rates_caching(self):
        with patch('core.api_utils.requests.get') as mock_get:
            mock_usd = Mock()
            mock_usd.json.return_value = {'Cur_OfficialRate': 3.2}
            mock_eur = Mock()
            mock_eur.json.return_value = {'Cur_OfficialRate': 3.5}
            mock_get.side_effect = [mock_usd, mock_eur]
            
            rates1 = get_exchange_rates()
            mock_get.reset_mock()
            
            rates2 = get_exchange_rates()
            mock_get.assert_not_called()
            self.assertEqual(rates1, rates2)
