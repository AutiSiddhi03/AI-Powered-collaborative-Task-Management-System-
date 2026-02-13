from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Todo,Comment
from .forms import RegisterForm, TodoForm 
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.db.models import Q
from .forms import CommentForm
import json
from ai_module.services.priority_predictor import predict_priority
from ai_module.services.risk_predictor import predict_delay_risk
from ai_module.services.productivity_analyzer import generate_user_insights



@login_required
def home(request):
    now = timezone.now()
    next_24_hours = now + timedelta(hours=24)

    todos = (
        Todo.objects.filter(
            Q(user=request.user) | Q(assigned_to=request.user)
        ).distinct().order_by('status', 'due_date', '-created_at')
    )

    upcoming = Todo.objects.filter(
        due_date__isnull=False,
        due_date__lte=next_24_hours,
        status__in=['TODO', 'PROGRESS', 'REVIEW']
    )

    return render(request, "tasks/home.html", {
        "todos": todos,
        "upcoming": upcoming
    })

def login_user(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid credentials.")
    return render(request, "tasks/login.html")

def logout_user(request):
    logout(request)
    return redirect("login")


@login_required
def add_todo(request):
    if request.method == "POST":
        form = TodoForm(request.POST , request.FILES)
        if form.is_valid():
            todo = form.save(commit=False)
            todo.user = request.user
            todo.save()
            return redirect("home")
    else:
        form = TodoForm()
    return render(request, "tasks/todo_form.html", {"form": form})

@login_required
def edit_todo(request, id):
    todo = get_object_or_404(
        Todo,
        Q(id=id) & (Q(user=request.user) | Q(assigned_to=request.user))
    )

    if request.method == "POST":
        form = TodoForm(request.POST, request.FILES, instance=todo)
        if form.is_valid():
            task = form.save(commit=False)

            # ✅ Handle Completed Checkbox
            if form.cleaned_data.get("completed"):
                task.status = "completed"
                if not task.completed_at:
                    task.completed_at = timezone.now()
            else:
                # If unchecked, move back to pending (or keep your workflow logic)
                task.status = "pending"
                task.completed_at = None

            task.save()

            # 🧠 Recalculate AI risk when task updated
            try:
                task.risk_level = predict_delay_risk(task)
                task.save()
            except:
                pass

            return redirect("task_detail", id=task.id)
    else:
        form = TodoForm(
            instance=todo,
            initial={
                "completed": todo.status == "completed"
            }
        )

    return render(request, "tasks/todo_form.html", {"form": form})

@login_required
def delete_todo(request, id):
    todo = get_object_or_404(
    Todo,
    Q(id=id) & (Q(user=request.user) | Q(assigned_to=request.user))
    )
    todo.delete()
    return redirect("home")

@login_required
def toggle_task(request, id):
    todo = get_object_or_404(Todo, id=id, user=request.user)
    todo.status = not todo.status
    todo.save()
    return redirect('home')

def task_detail(request, id):
    task = get_object_or_404(Todo, id=id)

    comments = task.comments.all().order_by('-created_at')

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.user = request.user
            comment.save()
            return redirect('task_detail', id=task.id)
    else:
        form = CommentForm()

    context = {
        'task': task,
        'comments': comments,
        'form': form
    }
    return render(request, 'tasks/task_detail.html', context)

@login_required
def change_status(request, id, new_status):
    todo = get_object_or_404(Todo, id=id, user=request.user)
    todo.status = new_status
    todo.save()
    return redirect('home')

def register_user(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            messages.success(request, "Registration successful. Please log in.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "tasks/register.html", {"form": form})

from django.db.models import Count
from django.db.models.functions import TruncDate
import json

@login_required
def analytics_dashboard(request):
    user_tasks = Todo.objects.filter(user=request.user)

    # 📊 Tasks by Priority
    priority_data = user_tasks.values('priority').annotate(count=Count('id'))
    priority_labels = [item['priority'] for item in priority_data]
    priority_counts = [item['count'] for item in priority_data]

    # 📊 Tasks by Status
    status_data = user_tasks.values('status').annotate(count=Count('id'))
    status_labels = [item['status'] for item in status_data]
    status_counts = [item['count'] for item in status_data]

    # 📊 Tasks Created Per Day
    date_data = (
        user_tasks
        .annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    date_labels = [str(item['day']) for item in date_data]
    date_counts = [item['count'] for item in date_data]

    context = {
        'priority_labels': json.dumps(priority_labels),
        'priority_counts': json.dumps(priority_counts),
        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_counts),
        'date_labels': json.dumps(date_labels),
        'date_counts': json.dumps(date_counts),
    }

    return render(request, "tasks/analytics.html", context)

from ai_module.services.priority_predictor import predict_priority
from ai_module.services.risk_predictor import predict_delay_risk

@login_required
def create_task(request):
    if request.method == "POST":
        form = TodoForm(request.POST, request.FILES)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user

             # 🧠 If checkbox ticked → mark completed
            if form.cleaned_data.get("completed"):
                task.status = "completed"
                task.completed_at = timezone.now()
            else:
                task.status = "pending"

            # 🧠 AI Priority Suggestion
            if not task.priority:
                try:
                    task.priority = predict_priority(
                        task.title,
                        task.description,
                        task.due_date
                    )
                except:
                    task.priority = "Medium"  # fallback

            task.save()

            # 🧠 AI Risk Prediction
            try:
                risk = predict_delay_risk(task)
                task.risk_level = risk  # Make sure this field exists in model
                task.save()
            except:
                pass  # don't crash task creation

            return redirect("home")
    else:
        form = TodoForm()

    return render(request, "tasks/task_form.html", {"form": form})

@login_required
def dashboard(request):
    todos = Todo.objects.filter(user=request.user).order_by('-created_at')
    completed_count = todos.filter(status="completed").count()
    pending_count = todos.filter(status="pending").count()
    insights = generate_user_insights(request.user)

    return render(request, "tasks/dashboard.html", {
        "todos": todos,
        "completed_count": completed_count,
        "pending_count": pending_count,
        "insights": insights
    })