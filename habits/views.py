from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from datetime import date, timedelta
from .models import Habit, HabitCompletion
from .forms import SignUpForm, HabitForm

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            login(request, user)
            return redirect('habits:dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

# Add this method to the Habit model
@login_required
def dashboard(request):
    today = timezone.now().date()
    habits = Habit.objects.filter(user=request.user)
    
    # Get or create completion records for today
    for habit in habits:
        completion, created = HabitCompletion.objects.get_or_create(habit=habit, date=today)
        # Calculate streak for each habit
        habit.streak = calculate_streak(habit)
    
    today_habits = HabitCompletion.objects.filter(
        habit__user=request.user, 
        date=today
    ).select_related('habit')
    
    # Add streak to each completion object
    for completion in today_habits:
        completion.habit.streak = calculate_streak(completion.habit)
    
    # Stats for today
    total_habits_today = today_habits.count()
    completed_today = today_habits.filter(completed=True).count()
    pending_today = total_habits_today - completed_today

    context = {
        'today_habits': today_habits,
        'today': today,
        'total_habits_today': total_habits_today,
        'completed_today': completed_today,
        'pending_today': pending_today,
    }
    return render(request, 'habits/dashboard.html', context)

@login_required
def create_habit(request):
    if request.method == 'POST':
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            return redirect('habits:dashboard')
    else:
        form = HabitForm()
    return render(request, 'habits/create_habit.html', {'form': form})

@login_required
def toggle_completion(request, completion_id):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        completion = get_object_or_404(HabitCompletion, id=completion_id, habit__user=request.user)
        completion.completed = not completion.completed
        completion.save()
        
        # Calculate streak
        streak = calculate_streak(completion.habit)
        # Calculate updated counts for today
        today = timezone.now().date()
        today_habits = HabitCompletion.objects.filter(habit__user=request.user, date=today)
        completed_today = today_habits.filter(completed=True).count()
        pending_today = today_habits.count() - completed_today
        
        return JsonResponse({
            'status': 'success', 
            'completed': completion.completed,
            'streak': streak,
            'completed_today': completed_today,
            'pending_today': pending_today
        })
    return JsonResponse({'status': 'error'})

def calculate_streak(habit):
    # Calculate current streak for a habit
    completions = HabitCompletion.objects.filter(
        habit=habit, 
        completed=True
    ).order_by('-date')
    
    if not completions:
        return 0
    
    streak = 0
    current_date = timezone.now().date()
    
    # Check if today is completed
    today_completion = completions.filter(date=current_date).first()
    if today_completion:
        streak += 1
        current_date -= timedelta(days=1)
    else:
        return 0  # If today isn't completed, streak is 0
    
    # Check consecutive previous days
    for completion in completions:
        if completion.date == current_date:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break
    
    return streak

@login_required
def history(request, habit_id=None):
    habit = None
    if habit_id:
        habit = get_object_or_404(Habit, id=habit_id, user=request.user)
    
    habits = Habit.objects.filter(user=request.user)
    
    # Get completions for the last 30 days
    start_date = timezone.now().date() - timedelta(days=30)
    completions = HabitCompletion.objects.filter(
        habit__user=request.user,
        date__gte=start_date
    ).select_related('habit')
    
    if habit:
        completions = completions.filter(habit=habit)
    
    # Organize completions by date
    history_data = {}
    for completion in completions:
        if completion.date not in history_data:
            history_data[completion.date] = []
        history_data[completion.date].append(completion)
    
    context = {
        'habits': habits,
        'selected_habit': habit,
        'history_data': history_data,
    }
    return render(request, 'habits/history.html', context)