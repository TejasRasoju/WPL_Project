from django.contrib import admin
from .models import Profile, Job, Application


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'location', 'company_name', 'created_at']
    list_filter = ['role']
    search_fields = ['user__username', 'user__email', 'company_name']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'recruiter', 'job_type', 'is_active', 'created_at', 'application_count']
    list_filter = ['job_type', 'experience_level', 'is_active']
    search_fields = ['title', 'company', 'location']
    list_editable = ['is_active']
    date_hierarchy = 'created_at'

    def application_count(self, obj):
        return obj.application_count()
    application_count.short_description = 'Applications'


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'status', 'applied_at']
    list_filter = ['status']
    search_fields = ['applicant__username', 'job__title']
    list_editable = ['status']
    date_hierarchy = 'applied_at'
