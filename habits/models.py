from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Habit(models.Model):
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES, default='daily')
    created_date = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.title

class HabitCompletion(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='completions')
    date = models.DateField(default=timezone.now)
    completed = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['habit', 'date']
    
    def __str__(self):
        return f"{self.habit.title} - {self.date} - {'Completed' if self.completed else 'Not Completed'}"