from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta, date
from decimal import Decimal

from .models import PromoCode, Ticket
from .forms import TicketBuyForm
from tours.models import Excursion
from catalog.models import Exhibition, ArtType, Hall
from accounts.models import Visitor, Employee, Position


class TicketsViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.visitor_user = User.objects.create_user(username='visitor', password='pass123')
        self.visitor = Visitor.objects.create(
            user=self.visitor_user,
            last_name='Тестов',
            first_name='Посетитель',
            birth_date=date(1990, 1, 1),
            phone='+375 (29) 111-22-33'
        )
        
        self.pos = Position.objects.create(title='Экскурсовод', salary=1000)
        self.guide = Employee.objects.create(
            user=User.objects.create_user(username='guide', password='123'),
            last_name='Гид',
            first_name='Тест',
            birth_date=date(1980, 1, 1),
            phone='+375 (29) 222-33-44',
            position=self.pos
        )
        
        self.excursion = Excursion.objects.create(
            code='EXC001',
            name='Тестовая экскурсия',
            guide=self.guide,
            group_size=10,
            price=Decimal('50.00')
        )
        
        art = ArtType.objects.create(name='Живопись')
        hall = Hall.objects.create(number=1, name='Зал 1', floor=1, area=100)
        self.exhibition = Exhibition.objects.create(
            title='Тестовая выставка',
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            price_adult=Decimal('15.00'),
            price_child=Decimal('8.00')
        )
        self.exhibition.halls.add(hall)
        
        self.promo = PromoCode.objects.create(
            code='TEST10',
            discount_percent=10,
            valid_from=date.today() - timedelta(days=1),
            valid_to=date.today() + timedelta(days=30)
        )

    def test_promos_view(self):
        response = self.client.get(reverse('tickets:promos'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TEST10')

    def test_buy_ticket_redirect_if_not_visitor(self):
        self.client.login(username='guide', password='123')
        response = self.client.get(reverse('tickets:buy'))
        self.assertEqual(response.status_code, 302)

    def test_buy_ticket_exhibition_get(self):
        self.client.login(username='visitor', password='pass123')
        response = self.client.get(reverse('tickets:buy') + '?type=exh&id=' + str(self.exhibition.id))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.exhibition.title)

    def test_buy_ticket_excursion_get(self):
        self.client.login(username='visitor', password='pass123')
        response = self.client.get(reverse('tickets:buy') + '?type=exc&id=' + str(self.excursion.id))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.excursion.name)

    def test_buy_ticket_invalid_type(self):
        self.client.login(username='visitor', password='pass123')
        response = self.client.get(reverse('tickets:buy') + '?type=xxx&id=1')
        self.assertEqual(response.status_code, 302)

    def test_buy_exhibition_ticket_post_success(self):
        self.client.login(username='visitor', password='pass123')
        tomorrow = date.today() + timedelta(days=1)
        
        response = self.client.post(reverse('tickets:buy') + '?type=exh&id=' + str(self.exhibition.id), {
            'age_group': 'AD',
            'visit_date': tomorrow.strftime('%Y-%m-%d'),
            'promo': ''
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Ticket.objects.filter(visitor=self.visitor).exists())

    def test_buy_excursion_ticket_post_success(self):
        self.client.login(username='visitor', password='pass123')
        tomorrow = date.today() + timedelta(days=1)
        
        response = self.client.post(reverse('tickets:buy') + '?type=exc&id=' + str(self.excursion.id), {
            'visit_date': tomorrow.strftime('%Y-%m-%d'),
            'promo': ''
        })
        
        self.assertEqual(response.status_code, 302)
        ticket = Ticket.objects.filter(visitor=self.visitor).first()
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.excursion, self.excursion)

    def test_buy_ticket_with_promo(self):
        self.client.login(username='visitor', password='pass123')
        tomorrow = date.today() + timedelta(days=1)
        
        response = self.client.post(reverse('tickets:buy') + '?type=exc&id=' + str(self.excursion.id), {
            'visit_date': tomorrow.strftime('%Y-%m-%d'),
            'promo': 'TEST10'
        })
        
        self.assertEqual(response.status_code, 302)
        ticket = Ticket.objects.filter(visitor=self.visitor).first()
        expected_price = Decimal('50.00') * Decimal('0.9')
        self.assertEqual(ticket.price, expected_price)
        self.assertEqual(ticket.promo_code, self.promo)

    def test_buy_ticket_past_date_error(self):
        self.client.login(username='visitor', password='pass123')
        yesterday = date.today() - timedelta(days=1)
        
        response = self.client.post(reverse('tickets:buy') + '?type=exc&id=' + str(self.excursion.id), {
            'visit_date': yesterday.strftime('%Y-%m-%d'),
            'promo': ''
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Нельзя выбрать прошедшую дату')

    def test_buy_ticket_invalid_promo_error(self):
        self.client.login(username='visitor', password='pass123')
        tomorrow = date.today() + timedelta(days=1)
        
        response = self.client.post(reverse('tickets:buy') + '?type=exc&id=' + str(self.excursion.id), {
            'visit_date': tomorrow.strftime('%Y-%m-%d'),
            'promo': 'INVALIDCODE'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Промокод недействителен')

    def test_buy_ticket_weekend_price_increase(self):
        self.client.login(username='visitor', password='pass123')
        saturday = date.today()
        while saturday.weekday() != 5:
            saturday += timedelta(days=1)
        
        response = self.client.post(reverse('tickets:buy') + '?type=exc&id=' + str(self.excursion.id), {
            'visit_date': saturday.strftime('%Y-%m-%d'),
            'promo': ''
        })
        
        ticket = Ticket.objects.filter(visitor=self.visitor).first()
        expected_price = Decimal('50.00') * Decimal('1.15')
        self.assertEqual(ticket.price, expected_price)

    def test_cancel_ticket_success(self):
        self.client.login(username='visitor', password='pass123')
        future_date = date.today() + timedelta(days=5)
        
        ticket = Ticket.objects.create(
            visitor=self.visitor,
            excursion=self.excursion,
            visit_date=future_date,
            price=Decimal('50.00')
        )
        
        response = self.client.post(reverse('tickets:cancel', args=[ticket.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Ticket.objects.filter(id=ticket.id).exists())

    def test_cancel_ticket_too_late(self):
        self.client.login(username='visitor', password='pass123')
        tomorrow = date.today() + timedelta(days=1)
        
        ticket = Ticket.objects.create(
            visitor=self.visitor,
            excursion=self.excursion,
            visit_date=tomorrow,
            price=Decimal('50.00')
        )
        
        response = self.client.post(reverse('tickets:cancel', args=[ticket.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Ticket.objects.filter(id=ticket.id).exists())


class TicketsFormTest(TestCase):
    def test_ticket_buy_form_excursion_no_age_group(self):
        form = TicketBuyForm(is_excursion=True)
        self.assertNotIn('age_group', form.fields)

    def test_ticket_buy_form_exhibition_has_age_group(self):
        form = TicketBuyForm(is_excursion=False)
        self.assertIn('age_group', form.fields)

    def test_ticket_buy_form_valid_data(self):
        form = TicketBuyForm({
            'visit_date': date.today() + timedelta(days=1),
            'promo': ''
        }, is_excursion=True)
        self.assertTrue(form.is_valid())

    def test_ticket_buy_form_missing_date(self):
        form = TicketBuyForm({
            'promo': ''
        }, is_excursion=True)
        self.assertFalse(form.is_valid())
