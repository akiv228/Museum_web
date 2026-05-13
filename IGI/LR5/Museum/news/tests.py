from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

from accounts.models import Employee, Position
from news.models import News


class NewsViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.pos = Position.objects.create(title='Пресс-секретарь', salary=1500)
        
        self.employee_user = User.objects.create_user(username='journalist', password='journalist123')
        self.employee = Employee.objects.create(
            user=self.employee_user,
            last_name='Петров',
            first_name='Иван',
            birth_date=timezone.localdate() - timedelta(days=7300),
            phone='+375 (29) 999-88-77',
            position=self.pos
        )
        
        self.news1 = News.objects.create(
            title='Открытие новой выставки',
            summary='В музее открылась выставка современного искусства',
            content='Подробное описание выставки и её экспонатов...',
            author=self.employee
        )
        
        self.news2 = News.objects.create(
            title='Ночная экскурсия',
            summary='Приглашаем на ночную экскурсию по музею',
            content='Мероприятие состоится в следующую субботу...',
            author=self.employee
        )

    def test_news_list_get(self):
        response = self.client.get(reverse('news:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'news/list.html')
        self.assertContains(response, 'Открытие новой выставки')
        self.assertContains(response, 'Ночная экскурсия')
        self.assertEqual(len(response.context['news_all']), 2)

    def test_news_detail_get(self):
        response = self.client.get(reverse('news:detail', args=[self.news1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'news/detail.html')
        self.assertContains(response, 'Открытие новой выставки')
        self.assertContains(response, 'Подробное описание выставки')

    def test_news_detail_404(self):
        response = self.client.get(reverse('news:detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_news_list_empty(self):
        News.objects.all().delete()
        response = self.client.get(reverse('news:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Новостей пока нет.')
        self.assertEqual(len(response.context['news_all']), 0)

    def test_news_detail_shows_author(self):
        response = self.client.get(reverse('news:detail', args=[self.news1.pk]))
        self.assertContains(response, 'Петров Иван')
