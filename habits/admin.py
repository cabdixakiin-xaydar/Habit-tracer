from django.contrib import admin
from .models import Habit, HabitCompletion

@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'frequency', 'created_date')
    list_filter = ('frequency', 'created_date')
    search_fields = ('title', 'user__username')

@admin.register(HabitCompletion)
class HabitCompletionAdmin(admin.ModelAdmin):
    list_display = ('habit', 'date', 'completed')
    list_filter = ('date', 'completed')
    search_fields = ('habit__title',)