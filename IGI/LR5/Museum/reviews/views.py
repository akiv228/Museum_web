import logging
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Review
from .forms import ReviewForm

logger = logging.getLogger(__name__)

def review_list(request):
    reviews = Review.objects.select_related('visitor').all()
    logger.info(f"Страница отзывов загружена, отзывов на странице: {reviews.count()}")

    form = None
    if request.user.is_authenticated and hasattr(request.user, 'visitor'):
        if request.method == 'POST':
            form = ReviewForm(request.POST)
            if form.is_valid():
                try:
                    new_review = form.save(commit=False)
                    new_review.visitor = request.user.visitor
                    new_review.save()
                    logger.info(f"Пользователь {request.user.username} успешно оставил отзыв с оценкой {new_review.rating}★")
                    messages.success(request, "Спасибо за ваш отзыв!")
                    return redirect('reviews:list')
                except Exception as e:
                    logger.error(f"Ошибка при сохранении отзыва от {request.user.username}: {e}", exc_info=True)
                    messages.error(request, "Произошла ошибка при сохранении отзыва")
            else:
                logger.warning(f"Невалидная форма отзыва от {request.user.username}: {form.errors}")
                messages.error(request, "Пожалуйста, исправьте ошибки в форме")
        else:
            form = ReviewForm()
    elif request.user.is_authenticated and not hasattr(request.user, 'visitor'):
        logger.warning(f"Аутентифицированный пользователь {request.user.username} не является посетителем и не может оставить отзыв")
    elif request.method == 'POST':
        logger.warning(f"Неаутентифицированная попытка отправить отзыв")

    return render(request, "reviews/list.html", {"reviews": reviews, "form": form})