from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden

from .models import Profile, Job, Application
from .forms import RegisterForm, ProfileUpdateForm, JobForm, ApplicationForm, JobSearchForm
from .decorators import recruiter_required, job_seeker_required


# ─────────────────────────────────────────────
# PUBLIC VIEWS
# ─────────────────────────────────────────────

def home(request):
    """Home page with featured jobs and stats."""
    recent_jobs = Job.objects.filter(is_active=True)[:6]
    total_jobs = Job.objects.filter(is_active=True).count()
    total_companies = Job.objects.values('company').distinct().count()
    total_users = Profile.objects.filter(role='job_seeker').count()
    context = {
        'recent_jobs': recent_jobs,
        'total_jobs': total_jobs,
        'total_companies': total_companies,
        'total_users': total_users,
    }
    return render(request, 'core/home.html', context)


def job_list(request):
    """List all active jobs with search & filter."""
    form = JobSearchForm(request.GET)
    jobs = Job.objects.filter(is_active=True)

    if form.is_valid():
        q = form.cleaned_data.get('q')
        location = form.cleaned_data.get('location')
        job_type = form.cleaned_data.get('job_type')
        experience_level = form.cleaned_data.get('experience_level')

        if q:
            jobs = jobs.filter(
                Q(title__icontains=q) |
                Q(company__icontains=q) |
                Q(skills_required__icontains=q) |
                Q(description__icontains=q)
            )
        if location:
            jobs = jobs.filter(location__icontains=location)
        if job_type:
            jobs = jobs.filter(job_type=job_type)
        if experience_level:
            jobs = jobs.filter(experience_level=experience_level)

    paginator = Paginator(jobs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'core/job_list.html', {'form': form, 'page_obj': page_obj, 'total': jobs.count()})


def job_detail(request, pk):
    """Single job detail page."""
    job = get_object_or_404(Job, pk=pk, is_active=True)
    has_applied = False
    if request.user.is_authenticated:
        has_applied = Application.objects.filter(job=job, applicant=request.user).exists()
    return render(request, 'core/job_detail.html', {'job': job, 'has_applied': has_applied})


# ─────────────────────────────────────────────
# AUTHENTICATION VIEWS
# ─────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────

@login_required
def dashboard(request):
    """Route user to the correct dashboard based on role."""
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        Profile.objects.create(user=request.user, role='job_seeker')
        profile = request.user.profile

    if profile.is_recruiter():
        return redirect('recruiter_dashboard')
    return redirect('seeker_dashboard')


@login_required
def recruiter_dashboard(request):
    """Recruiter: see their posted jobs and applicant counts."""
    if not request.user.profile.is_recruiter():
        return HttpResponseForbidden("Access denied.")
    jobs = Job.objects.filter(recruiter=request.user)
    total_applicants = sum(j.application_count() for j in jobs)
    return render(request, 'core/recruiter_dashboard.html', {
        'jobs': jobs,
        'total_applicants': total_applicants,
    })


@login_required
def seeker_dashboard(request):
    if not request.user.profile.is_job_seeker():
        return HttpResponseForbidden("Access denied.")
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    context = {
        'applications': applications,
        'pending_count': applications.filter(status='pending').count(),
        'selected_count': applications.filter(status='selected').count(),
        'rejected_count': applications.filter(status='rejected').count(),
    }
    return render(request, 'core/seeker_dashboard.html', context)

# ─────────────────────────────────────────────
# JOB MANAGEMENT (RECRUITER)
# ─────────────────────────────────────────────

@login_required
def job_create(request):
    """Recruiter creates a new job."""
    if not request.user.profile.is_recruiter():
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('home')

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('recruiter_dashboard')
    else:
        form = JobForm(initial={'company': getattr(request.user.profile, 'company_name', '')})

    return render(request, 'core/job_form.html', {'form': form, 'title': 'Post a New Job'})


@login_required
def job_edit(request, pk):
    """Recruiter edits their job."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('recruiter_dashboard')
    else:
        form = JobForm(instance=job)
    return render(request, 'core/job_form.html', {'form': form, 'title': 'Edit Job'})


@login_required
def job_delete(request, pk):
    """Recruiter deletes their job."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted.')
        return redirect('recruiter_dashboard')
    return render(request, 'core/job_confirm_delete.html', {'job': job})


@login_required
def job_applicants(request, pk):
    """Recruiter views all applicants for a job."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    applications = Application.objects.filter(job=job).select_related('applicant', 'applicant__profile')
    return render(request, 'core/job_applicants.html', {'job': job, 'applications': applications})


@login_required
def update_application_status(request, pk):
    """Recruiter updates the status of an application."""
    application = get_object_or_404(Application, pk=pk)
    if application.job.recruiter != request.user:
        return HttpResponseForbidden()
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Application.STATUS_CHOICES):
            application.status = new_status
            application.save()
            messages.success(request, f'Status updated to {application.get_status_display()}.')
    return redirect('job_applicants', pk=application.job.pk)


# ─────────────────────────────────────────────
# APPLICATION (JOB SEEKER)
# ─────────────────────────────────────────────

@login_required
def apply_job(request, pk):
    """Job seeker applies to a job."""
    job = get_object_or_404(Job, pk=pk, is_active=True)

    if request.user.profile.is_recruiter():
        messages.error(request, 'Recruiters cannot apply to jobs.')
        return redirect('job_detail', pk=pk)

    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied to this job.')
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.job = job
            app.applicant = request.user
            app.save()
            messages.success(request, 'Application submitted successfully! Good luck! 🎉')
            return redirect('seeker_dashboard')
    else:
        form = ApplicationForm()

    return render(request, 'core/apply_job.html', {'form': form, 'job': job})


# ─────────────────────────────────────────────
# PROFILE
# ─────────────────────────────────────────────

@login_required
def profile_view(request):
    """View & edit user profile."""
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, 'core/profile.html', {'form': form, 'profile': profile})
