import logging
from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect, HttpResponseNotFound
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db.models import Q

from .forms import VisitorRegistrationForm
from .models import Visitor, Employee, Position
from catalog.models import Hall
from tickets.models import Ticket

logger = logging.getLogger(__name__)


def logout_view(request):
    logger.info(f"Пользователь {request.user.username} вышел из системы.")
    logout(request)
    return redirect('core:home')


def contacts_list(request):
    query = request.GET.get('q', '')
    floor = request.GET.get('floor', '')
    sort_by = request.GET.get('sort', 'last_name')

    logger.debug(f"Запрос списка контактов: query='{query}', floor='{floor}', sort='{sort_by}'")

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

    logger.info(f"Список контактов успешно загружен (Найдено: {employees.count()}).")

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
            logger.info(f"Успешная регистрация нового посетителя: {visitor.user.username}")
            login(request, visitor.user) 
            return redirect('core:home')
        else:
            logger.warning(f"Ошибка регистрации посетителя. Данные невалидны: {form.errors.as_json()}")
    else:
        logger.debug("Открыта страница регистрации посетителя.")
        form = VisitorRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile_view(request):
    logger.info(f"Пользователь {request.user.username} (ID: {request.user.id}) открыл профиль.")
    
    if hasattr(request.user, 'visitor'):
        now = timezone.now() 
        cancel_threshold = now + timedelta(days=1)
        
        tickets = Ticket.objects.filter(visitor=request.user.visitor).select_related('excursion', 'exhibition', 'exposition')
        
        for t in tickets:
            if t.visit_date:
                t.can_be_cancelled = t.visit_date > cancel_threshold
            else:
                t.can_be_cancelled = False

        return render(request, 'accounts/profile_visitor.html', {'tickets': tickets})
    
    elif hasattr(request.user, 'employee'):
        employee = request.user.employee
        curated_exhibits = employee.curated_exhibits.select_related('hall', 'art_type').all()

        now = timezone.now()
        upcoming_tours = Ticket.objects.filter(
            excursion__guide=employee,
            visit_date__gte=now 
        ).select_related('excursion', 'visitor').order_by('visit_date')

        context = {
            'employee': employee,
            'curated_exhibits': curated_exhibits,
            'upcoming_tours': upcoming_tours,
        }
        return render(request, 'accounts/profile_employee.html', context)
    
    logger.info(f"Пользователь {request.user.username} не является ни посетителем, ни сотрудником (Админ).")
    return render(request, 'core/home.html')


@user_passes_test(lambda u: u.is_superuser)
def employee_detail_admin(request, pk):
    logger.debug(f"Админ {request.user.username} запросил детали сотрудника ID: {pk}")
    employee = get_object_or_404(Employee.objects.select_related('position', 'hall', 'user'), pk=pk)
    
    curated_exhibits = employee.curated_exhibits.select_related('hall', 'art_type').all()
    tours = Ticket.objects.filter(excursion__guide=employee).select_related('excursion', 'visitor').order_by('-visit_date')
    
    logger.info(f"Детальная страница сотрудника {employee.full_name} успешно загружена.")
    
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

    logger.debug(f"Админ {request.user.username} запрашивает список сотрудников (q='{query}', floor='{floor}').")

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

    logger.info(f"Список сотрудников загружен. Найдено записей: {employees.count()}.")

    return render(request, 'accounts/employee_list_admin.html', {
        'employees': employees,
        'query': query,
        'floor': floor,
        'sort_by': sort_by
    })


@user_passes_test(lambda u: u.is_superuser)
def employee_create_admin(request):
    if request.method == "POST":
        logger.info(f"Админ {request.user.username} инициировал создание нового сотрудника.")
        try:
            username = request.POST.get("username")
            password = request.POST.get("password")
            email = request.POST.get("email", "")
            birth_date_str = request.POST.get("birth_date")
            hired_at_str = request.POST.get("hired_at")
            
            positions = Position.objects.all()
            halls = Hall.objects.all()

            if User.objects.filter(username=username).exists():
                logger.warning(f"Ошибка валидации: логин '{username}' уже занят.")
                return render(request, "accounts/employee_form_admin.html", {
                    "error": "Пользователь с таким логином уже существует!",
                    "positions": positions, "halls": halls
                })

            today = timezone.localdate()

            if birth_date_str:
                birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
                age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
                if age < 18:
                    logger.warning(f"Ошибка валидации: возраст сотрудника меньше 18 лет ({age}).")
                    return render(request, "accounts/employee_form_admin.html", {
                        "error": "Сотрудник должен быть совершеннолетним (не младше 18 лет)!",
                        "positions": positions, "halls": halls
                    })

            if hired_at_str:
                hired_at = datetime.strptime(hired_at_str, "%Y-%m-%d").date()
                if hired_at > today:
                    logger.warning(f"Ошибка валидации: дата найма '{hired_at_str}' из будущего.")
                    return render(request, "accounts/employee_form_admin.html", {
                        "error": "Дата найма не может быть в будущем (не позже сегодняшнего дня)!",
                        "positions": positions, "halls": halls
                    })

            user = User.objects.create_user(username=username, password=password, email=email)
            logger.debug(f"Создан системный пользователь {username}.")

            employee = Employee()
            employee.user = user
            employee.last_name = request.POST.get("last_name")
            employee.first_name = request.POST.get("first_name")
            employee.middle_name = request.POST.get("middle_name")
            employee.birth_date = birth_date_str
            employee.phone = request.POST.get("phone")
            employee.email = email
            employee.hired_at = hired_at_str
            employee.duties = request.POST.get("duties")

            employee.position = Position.objects.get(id=request.POST.get("position"))
            hall_id = request.POST.get("hall")
            if hall_id:
                employee.hall = Hall.objects.get(id=hall_id)

            if "photo" in request.FILES:
                employee.photo = request.FILES["photo"]

            employee.save()
            logger.info(f"Сотрудник {employee.full_name} успешно сохранен в базу (ID: {employee.id}).")
            messages.success(request, "Сотрудник успешно добавлен!")
            return HttpResponseRedirect("/accounts/employees-list/")
            
        except Exception as e:
            logger.error(f"Критическая ошибка при создании сотрудника: {e}", exc_info=True)
            return HttpResponseNotFound(f"<h2>Ошибка при сохранении: {e}</h2>")
    else:
        logger.debug(f"Админ {request.user.username} открыл форму добавления сотрудника.")
        positions = Position.objects.all()
        halls = Hall.objects.all()
        return render(request, "accounts/employee_form_admin.html", {"positions": positions, "halls": halls})


@user_passes_test(lambda u: u.is_superuser)
def employee_edit_admin(request, pk):
    try:
        employee = Employee.objects.get(id=pk)
        positions = Position.objects.all()
        halls = Hall.objects.all()

        if request.method == "POST":
            logger.info(f"Админ {request.user.username} отправил форму редактирования сотрудника ID: {pk}.")
            user = employee.user
            new_username = request.POST.get("username")
            birth_date_str = request.POST.get("birth_date")
            hired_at_str = request.POST.get("hired_at")
            
            if User.objects.filter(username=new_username).exclude(id=user.id).exists():
                logger.warning(f"Ошибка при обновлении: логин '{new_username}' занят другим пользователем.")
                return render(request, "accounts/employee_form_admin.html", {
                    "error": "Этот логин уже занят другим сотрудником!",
                    "employee": employee, "positions": positions, "halls": halls
                })

            today = timezone.localdate()

            if birth_date_str:
                birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
                age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
                if age < 18:
                    logger.warning(f"Ошибка при обновлении: возраст меньше 18 ({age}).")
                    return render(request, "accounts/employee_form_admin.html", {
                        "error": "Сотрудник должен быть совершеннолетним (не младше 18 лет)!",
                        "employee": employee, "positions": positions, "halls": halls
                    })

            if hired_at_str:
                hired_at = datetime.strptime(hired_at_str, "%Y-%m-%d").date()
                if hired_at > today:
                    logger.warning(f"Ошибка при обновлении: дата найма '{hired_at_str}' в будущем.")
                    return render(request, "accounts/employee_form_admin.html", {
                        "error": "Дата найма не может быть в будущем (не позже сегодняшнего дня)!",
                        "employee": employee, "positions": positions, "halls": halls
                    })

            user.username = new_username
            user.email = request.POST.get("email", "")
            new_password = request.POST.get("password")
            if new_password:
                user.set_password(new_password)
                logger.debug(f"Пароль для пользователя {new_username} был изменен.")
            user.save()

            employee.last_name = request.POST.get("last_name")
            employee.first_name = request.POST.get("first_name")
            employee.middle_name = request.POST.get("middle_name")
            employee.birth_date = birth_date_str
            employee.phone = request.POST.get("phone")
            employee.email = user.email
            employee.hired_at = hired_at_str
            employee.duties = request.POST.get("duties")

            employee.position = Position.objects.get(id=request.POST.get("position"))
            hall_id = request.POST.get("hall")
            employee.hall = Hall.objects.get(id=hall_id) if hall_id else None

            if "photo" in request.FILES:
                employee.photo = request.FILES["photo"]
                logger.debug(f"Новое фото загружено для сотрудника ID: {pk}.")

            employee.save()
            logger.info(f"Данные сотрудника {employee.full_name} успешно обновлены админом {request.user.username}.")
            messages.success(request, "Данные сотрудника обновлены!")
            return HttpResponseRedirect(f"/accounts/employee/{employee.id}/")

        else:
            logger.debug(f"Админ {request.user.username} открыл форму редактирования сотрудника ID: {pk}.")
            return render(request, "accounts/employee_form_admin.html", {
                "employee": employee, 
                "positions": positions, 
                "halls": halls
            })

    except Employee.DoesNotExist:
        logger.error(f"Попытка редактирования несуществующего сотрудника (ID: {pk}).")
        return HttpResponseNotFound("<h2>Сотрудник не найден</h2>")
    

@user_passes_test(lambda u: u.is_superuser)
def employee_delete_admin(request, pk):
    try:
        employee = Employee.objects.get(id=pk)
        if request.method == "POST":
            emp_name = employee.full_name
            user = employee.user
            user.delete()  
            logger.info(f"Админ {request.user.username} безвозвратно удалил сотрудника '{emp_name}' (ID: {pk}).")
            messages.success(request, "Сотрудник удален!")
            return HttpResponseRedirect("/accounts/employees-list/")
        else:
            logger.debug(f"Админ {request.user.username} открыл страницу подтверждения удаления сотрудника ID: {pk}.")
            return render(request, "accounts/employee_confirm_delete.html", {"employee": employee})
    except Employee.DoesNotExist:
        logger.error(f"Попытка удаления несуществующего сотрудника (ID: {pk}).")
        return HttpResponseNotFound("<h2>Сотрудник не найден</h2>")