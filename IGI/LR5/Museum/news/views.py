from django.shortcuts import render, get_object_or_404
from .models import News

def news_list(request):
    news_all = News.objects.all()
    return render(request, "news/list.html", {"news_all": news_all})

def news_detail(request, pk):
    article = get_object_or_404(News, pk=pk)
    return render(request, "news/detail.html", {"article": article})