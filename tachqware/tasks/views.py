from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from .models import Task
from .forms import TaskForm, SignUpForm

def signup(request):
    if request.user.is_authenticated:
        return redirect('task_list')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created. Welcome!')
            return redirect('task_list')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def task_list(request):
    status = request.GET.get('status', 'ALL')  # ALL, PENDING, COMPLETED, OVERDUE
    q = request.GET.get('q', '').strip()
    tasks = Task.objects.filter(owner=request.user)

    if status == 'PENDING':
        tasks = tasks.filter(status='PENDING')
    elif status == 'COMPLETED':
        tasks = tasks.filter(status='COMPLETED')
    elif status == 'OVERDUE':
        tasks = [t for t in tasks if t.is_overdue()]  # list to allow is_overdue()
    if q:
        tasks = tasks.filter(Q(title__icontains=q) | Q(description__icontains=q))

    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'status': status,
        'q': q,
    })

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            messages.success(request, 'Task created.')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create Task'})

@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated.')
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task'})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted.')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

@login_required
def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.status = 'COMPLETED'
    task.save()
    messages.success(request, 'Task marked as completed.')
    return redirect('task_list')
