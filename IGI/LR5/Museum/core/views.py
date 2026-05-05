from django.shortcuts import render
from .models import CompanyInfo, FAQ, Vacancy, PrivacyPolicy
from news.models import News  


def home(request):
    latest_news = News.objects.first() 
    return render(request, "core/home.html", {"news": latest_news})

def about(request):
    info = CompanyInfo.objects.first()
    return render(request, "core/about.html", {"info": info})

def faq_list(request):
    faqs = FAQ.objects.all()
    return render(request, "core/faq.html", {"faqs": faqs})

def vacancies_list(request):
    vacs = Vacancy.objects.filter(is_active=True)
    return render(request, "core/vacancies.html", {"vacancies": vacs})

def privacy_policy(request):
    policy = PrivacyPolicy.objects.first()
    return render(request, "core/privacy.html", {"policy": policy})