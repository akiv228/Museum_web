from django.shortcuts import render
from django.db.models import Q
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.views.generic import DetailView
from .models import Exhibit, Hall, Exhibition 


@login_required
def exhibit_list(request):
    if not (hasattr(request.user, 'employee') or request.user.is_superuser):
        raise PermissionDenied("Доступ к каталогу экспонатов разрешен только персоналу музея.")

    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'name') 

    exhibits = Exhibit.objects.select_related('art_type', 'hall', 'curator').all()

    if query:
        exhibits = exhibits.filter(
            Q(name__icontains=query) |         
            Q(author__icontains=query) |       
            Q(art_type__name__icontains=query)  
        )

    valid_sort_fields = ['name', '-name', 'received_at', '-received_at', 'created_year', '-created_year']
    if sort_by in valid_sort_fields:
        exhibits = exhibits.order_by(sort_by)

    context = {
        'exhibits': exhibits,
        'query': query,
        'sort_by': sort_by,
    }
    return render(request, 'catalog/exhibits.html', context)


def hall_list(request):
    halls = Hall.objects.prefetch_related('exhibits').all()
    is_staff = request.user.is_authenticated and (hasattr(request.user, 'employee') or request.user.is_superuser)
    
    return render(request, 'catalog/halls.html', {
        'halls': halls,
        'is_staff': is_staff
    })


def exhibition_list(request):
    exhibitions = Exhibition.objects.prefetch_related('exhibits').all()
    
    is_visitor = request.user.is_authenticated and hasattr(request.user, 'visitor')
    is_staff = request.user.is_authenticated and (hasattr(request.user, 'employee') or request.user.is_superuser)
    
    return render(request, 'catalog/exhibitions.html', {
        'exhibitions': exhibitions,
        'is_visitor': is_visitor,
        'is_staff': is_staff
    })

class ExhibitDetailView(UserPassesTestMixin, DetailView):
    model = Exhibit
    template_name = 'catalog/exhibit_detail.html'
    context_object_name = 'exhibit'

    def test_func(self):
        return self.request.user.is_authenticated and (hasattr(self.request.user, 'employee') or self.request.user.is_superuser)


class HallDetailView(UserPassesTestMixin, DetailView):
    model = Hall
    template_name = 'catalog/hall_detail.html'
    context_object_name = 'hall'

    def test_func(self):
        return self.request.user.is_authenticated and (hasattr(self.request.user, 'employee') or self.request.user.is_superuser)


class ExhibitionDetailView(UserPassesTestMixin, DetailView):
    model = Exhibition
    template_name = 'catalog/exhibition_detail.html'
    context_object_name = 'exhibition'

    def test_func(self):
        return self.request.user.is_authenticated and (hasattr(self.request.user, 'employee') or self.request.user.is_superuser)