from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def recruiter_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        try:
            if request.user.profile.is_recruiter():
                return view_func(request, *args, **kwargs)
        except Exception:
            pass
        messages.error(request, 'This page is for recruiters only.')
        return redirect('home')
    return wrapper


def job_seeker_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        try:
            if request.user.profile.is_job_seeker():
                return view_func(request, *args, **kwargs)
        except Exception:
            pass
        messages.error(request, 'This page is for job seekers only.')
        return redirect('home')
    return wrapper
