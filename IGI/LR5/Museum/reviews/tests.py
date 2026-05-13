from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

from accounts.models import Visitor, Employee, Position
from reviews.models import Review
from reviews.forms import ReviewForm


class ReviewsViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.visitor_user = User.objects.create_user(username='testvisitor', password='visitor123')
        self.visitor = Visitor.objects.create(
            user=self.visitor_user,
            last_name='Тестов',
            first_name='Посетитель',
            birth_date=timezone.localdate() - timedelta(days=7300),
            phone='+375 (29) 111-22-33'
        )
        
        self.non_visitor_user = User.objects.create_user(username='staffuser', password='staff123')
        
        self.admin_user = User.objects.create_superuser(username='admin', password='admin123')
        
        self.pos = Position.objects.create(title='Тестовая должность', salary=1000)
        
        self.employee_user = User.objects.create_user(username='employee', password='emp123')
        self.employee = Employee.objects.create(
            user=self.employee_user,
            last_name='Сотрудников',
            first_name='Тест',
            birth_date=timezone.localdate() - timedelta(days=7300),
            phone='+375 (29) 333-44-55',
            position=self.pos
        )
        
        self.review1 = Review.objects.create(
            visitor=self.visitor,
            rating=5,
            text='Отличный музей! Очень понравилось.'
        )
        self.review2 = Review.objects.create(
            visitor=self.visitor,
            rating=4,
            text='Хорошо, но можно лучше.'
        )

    def test_review_list_get(self):
        response = self.client.get(reverse('reviews:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'reviews/list.html')
        self.assertContains(response, 'Отличный музей!')
        self.assertContains(response, 'Хорошо, но можно лучше.')
        self.assertEqual(len(response.context['reviews']), 2)


    def test_review_list_employee_no_form(self):
        self.client.login(username='employee', password='emp123')
        response = self.client.get(reverse('reviews:list'))
        self.assertIsNone(response.context['form'])

    def test_review_post_invalid_data(self):
        self.client.login(username='testvisitor', password='visitor123')
        
        data = {'rating': '', 'text': ''}
        response = self.client.post(reverse('reviews:list'), data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'reviews/list.html')
        self.assertEqual(Review.objects.count(), 2)
        self.assertTrue(response.context['form'].errors)

    def test_review_post_anonymous_redirect(self):
        data = {'rating': 5, 'text': 'Попытка анонима'}
        response = self.client.post(reverse('reviews:list'), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Review.objects.count(), 2)

    def test_review_post_employee_cannot_review(self):
        self.client.login(username='employee', password='emp123')
        
        data = {'rating': 5, 'text': 'Попытка сотрудника'}
        response = self.client.post(reverse('reviews:list'), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Review.objects.count(), 2)

    def test_review_list_empty(self):
        Review.objects.all().delete()
        response = self.client.get(reverse('reviews:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Отзывов пока нет.')
        self.assertEqual(len(response.context['reviews']), 0)

    def test_review_form_context_for_visitor(self):
        self.client.login(username='testvisitor', password='visitor123')
        response = self.client.get(reverse('reviews:list'))
        self.assertIn('form', response.context)
        self.assertEqual(response.context['form'].__class__.__name__, 'ReviewForm')

    def test_multiple_reviews_display(self):
        Review.objects.create(visitor=self.visitor, rating=3, text='Норм')
        Review.objects.create(visitor=self.visitor, rating=2, text='Так себе')
        
        response = self.client.get(reverse('reviews:list'))
        self.assertEqual(len(response.context['reviews']), 4)
        self.assertContains(response, 'Норм')
        self.assertContains(response, 'Так себе')