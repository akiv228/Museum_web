import logging
from django.shortcuts import render, get_object_or_404
from .models import News

logger = logging.getLogger(__name__)

def news_list(request):
    news_all = News.objects.all()
    logger.info(f"Запрошен список новостей, загружено {news_all.count()} записей")
    return render(request, "news/list.html", {"news_all": news_all})

def news_detail(request, pk):
    article = get_object_or_404(News, pk=pk)
    logger.info(f"Просмотр новости ID={pk}: '{article.title}'")
    return render(request, "news/detail.html", {"article": article})