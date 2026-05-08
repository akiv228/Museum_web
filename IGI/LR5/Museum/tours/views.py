from django.shortcuts import render
from .models import Excursion

def excursion_list(request):
    excursions = Excursion.objects.select_related('guide', 'exhibition').all()
    
    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    
    return render(request, "tours/excursions.html", {
        "excursions": excursions,
        "is_visitor": is_visitor 
    })