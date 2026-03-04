from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Task

# Default User model admin is automatically registered
# You can customize it if needed

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'due_date', 'created_at')
    list_filter = ('status', 'created_at', 'due_date')
    search_fields = ('title', 'description', 'user__username')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Task Details', {'fields': ('user', 'title', 'description')}),
        ('Status & Dates', {'fields': ('status', 'due_date')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
