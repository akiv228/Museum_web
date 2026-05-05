from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Review
from .forms import ReviewForm

def review_list(request):
    reviews = Review.objects.select_related('visitor').all()

    form = None
    if request.user.is_authenticated and hasattr(request.user, 'visitor'):
        if request.method == 'POST':
            form = ReviewForm(request.POST)
            if form.is_valid():
                new_review = form.save(commit=False)
                new_review.visitor = request.user.visitor
                new_review.save()
                return redirect('reviews:list')
        else:
            form = ReviewForm()

    return render(request, "reviews/list.html", {"reviews": reviews, "form": form})