from datetime import timedelta

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db.models import Q

from .forms import EmployeeAdminForm
from .forms import VisitorRegistrationForm
from tickets.models import Ticket
from .models import Employee


def contacts_list(request):
    query = request.GET.get('q', '')
    floor = request.GET.get('floor', '')
    sort_by = request.GET.get('sort', 'last_name')

    employees = Employee.objects.select_related('position', 'hall').all()

    if query:
        employees = employees.filter(
            Q(last_name__icontains=query) |
            Q(first_name__icontains=query) |
            Q(position__title__icontains=query)
        )
    
    if floor and floor.isdigit():
        employees = employees.filter(curated_exhibits__hall__floor=int(floor)).distinct()

    valid_sorts = ['last_name', '-last_name', 'position__title', '-position__title']
    if sort_by in valid_sorts:
        employees = employees.order_by(sort_by)

    context = {
        'employees': employees,
        'query': query,
        'floor': floor,
        'sort_by': sort_by
    }
    return render(request, "accounts/contacts.html", context)


def register_visitor(request):
    if request.method == 'POST':
        form = VisitorRegistrationForm(request.POST)
        if form.is_valid():
            visitor = form.save()
            login(request, visitor.user) 
            return redirect('core:home')
    else:
        form = VisitorRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile_view(request):
    if hasattr(request.user, 'visitor'):
        today = timezone.localdate()
        cancel_threshold = today + timedelta(days=1)
        
        tickets = Ticket.objects.filter(visitor=request.user.visitor).select_related('excursion', 'exhibition')
        
        for t in tickets:
            t.can_be_cancelled = t.visit_date > cancel_threshold

        return render(request, 'accounts/profile_visitor.html', {'tickets': tickets})
    elif hasattr(request.user, 'employee'):
        employee = request.user.employee
        curated_exhibits = employee.curated_exhibits.select_related('hall', 'art_type').all()

        today = timezone.localdate()
        upcoming_tours = Ticket.objects.filter(
            excursion__guide=employee,
            visit_date__gte=today
        ).select_related('excursion', 'visitor').order_by('visit_date')

        context = {
            'employee': employee,
            'curated_exhibits': curated_exhibits,
            'upcoming_tours': upcoming_tours,
        }
        return render(request, 'accounts/profile_employee.html', context)
    
    return render(request, 'core/home.html')


@user_passes_test(lambda u: u.is_superuser)
def employee_detail_admin(request, pk):
    employee = get_object_or_404(Employee.objects.select_related('position', 'hall', 'user'), pk=pk)
    
    curated_exhibits = employee.curated_exhibits.select_related('hall', 'art_type').all()
    tours = Ticket.objects.filter(excursion__guide=employee).select_related('excursion', 'visitor').order_by('-visit_date')
    
    return render(request, 'accounts/employee_detail_admin.html', {
        'employee': employee,
        'curated_exhibits': curated_exhibits,
        'tours': tours,
    })

@user_passes_test(lambda u: u.is_superuser)
def employee_list_admin(request):
    query = request.GET.get('q', '')
    floor = request.GET.get('floor', '')
    sort_by = request.GET.get('sort', 'last_name')

    employees = Employee.objects.select_related('position', 'hall').all()

    if query:
        employees = employees.filter(
            Q(last_name__icontains=query) |
            Q(first_name__icontains=query) |
            Q(position__title__icontains=query)
        )
    
    if floor and floor.isdigit():
        employees = employees.filter(hall__floor=int(floor))

    valid_sorts = ['last_name', '-last_name', 'position__title', '-position__title']
    if sort_by in valid_sorts:
        employees = employees.order_by(sort_by)

    return render(request, 'accounts/employee_list_admin.html', {
        'employees': employees,
        'query': query,
        'floor': floor,
        'sort_by': sort_by
    })

@user_passes_test(lambda u: u.is_superuser)
def employee_create_admin(request):
    if request.method == 'POST':
        form = EmployeeAdminForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Сотрудник успешно добавлен.")
            return redirect('accounts:employee-list')
    else:
        form = EmployeeAdminForm()
    return render(request, 'accounts/employee_form_admin.html', {'form': form, 'title': 'Добавление сотрудника'})

@user_passes_test(lambda u: u.is_superuser)
def employee_edit_admin(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeAdminForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, "Данные сотрудника обновлены.")
            return redirect('accounts:employee-detail', pk=pk)
    else:
        form = EmployeeAdminForm(instance=employee)
    return render(request, 'accounts/employee_form_admin.html', {'form': form, 'title': 'Редактирование сотрудника', 'employee': employee})

@user_passes_test(lambda u: u.is_superuser)
def employee_delete_admin(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        user = employee.user
        employee.delete()
        user.delete() 
        messages.success(request, "Сотрудник и его учетная запись удалены.")
        return redirect('accounts:employee-list')
    return render(request, 'accounts/employee_confirm_delete.html', {'employee': employee})