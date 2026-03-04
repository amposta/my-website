from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_protect
from .models import Task
from django.utils import timezone
from datetime import timedelta


@csrf_protect
@require_http_methods(["GET", "POST"])
def login_view(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')


@login_required(login_url='login')
def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required(login_url='login')
def home_view(request):
    """Display home page with user's tasks"""
    # Filter support: all / todo / upcoming / completed
    active_filter = request.GET.get('filter', 'all')
    today = timezone.now().date()

    tasks_qs = Task.objects.filter(user=request.user)

    if active_filter == 'todo':
        tasks_qs = tasks_qs.filter(status='pending')
    elif active_filter == 'completed':
        tasks_qs = tasks_qs.filter(status='completed')
    elif active_filter == 'upcoming':
        upcoming_end = today + timedelta(days=7)
        tasks_qs = tasks_qs.filter(due_date__isnull=False, due_date__gte=today, due_date__lte=upcoming_end).exclude(status='completed')

    # Counts for simple UI (only when rendering home)
    counts = {
        'all': Task.objects.filter(user=request.user).count(),
        'todo': Task.objects.filter(user=request.user, status='pending').count(),
        'upcoming': Task.objects.filter(user=request.user, due_date__isnull=False, due_date__gte=today, due_date__lte=today + timedelta(days=7)).exclude(status='completed').count(),
        'completed': Task.objects.filter(user=request.user, status='completed').count(),
    }

    return render(request, 'accounts/home.html', {'user': request.user, 'tasks': tasks_qs, 'active_filter': active_filter, 'counts': counts})


def register_view(request):
    """Handle user registration"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        # Validation
        if not username or not email or not password:
            messages.error(request, 'All fields are required.')
            return render(request, 'accounts/register.html')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/register.html')
        
        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'accounts/register.html')
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        messages.success(request, 'Account created successfully! You can now login.')
        return redirect('login')
    
    return render(request, 'accounts/register.html')


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def create_task_view(request):
    """Create a new task"""
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        due_date = request.POST.get('due_date', '')
        
        # Validation
        if not title:
            messages.error(request, 'Task title is required.')
            return render(request, 'accounts/create_task.html')
        
        if len(title) > 200:
            messages.error(request, 'Task title must be less than 200 characters.')
            return render(request, 'accounts/create_task.html')
        
        # Create task
        priority = request.POST.get('priority', 'medium')
        task = Task.objects.create(
            user=request.user,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date if due_date else None
        )
        
        messages.success(request, f'Task "{title}" created successfully!')
        return redirect('home')
    
    return render(request, 'accounts/create_task.html')


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def update_task_view(request, task_id):
    """Update an existing task"""
    task = get_object_or_404(Task, id=task_id, user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', 'pending')
        priority = request.POST.get('priority', 'medium')
        due_date = request.POST.get('due_date', '')
        
        # Validation
        if not title:
            messages.error(request, 'Task title is required.')
            return render(request, 'accounts/update_task.html', {'task': task})
        
        if len(title) > 200:
            messages.error(request, 'Task title must be less than 200 characters.')
            return render(request, 'accounts/update_task.html', {'task': task})
        
        # Update task
        task.title = title
        task.description = description
        task.status = status
        task.priority = priority
        task.due_date = due_date if due_date else None
        task.save()
        
        messages.success(request, f'Task "{title}" updated successfully!')
        return redirect('home')
    
    return render(request, 'accounts/update_task.html', {'task': task})


@login_required(login_url='login')
@require_http_methods(["POST"])
def delete_task_view(request, task_id):
    """Delete a task"""
    task = get_object_or_404(Task, id=task_id, user=request.user)
    title = task.title
    task.delete()
    messages.success(request, f'Task "{title}" deleted successfully!')
    return redirect('home')
