import os
import random
import hashlib
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db.models import Count

from .models import PoliceStation, PoliceOfficer, Criminal, SearchLog
from .forms import (
    StationForm, OfficerForm, CriminalForm,
    OfficerLoginForm, OTPVerifyForm, AdminLoginForm, FaceSearchForm
)
from .ai.face_recognizer import search_criminal_database
from .ai.utils import save_temp_image, get_media_path, cleanup_temp
from blockchain.blockchain_utils import store_record_hash, get_blockchain_status


# ── Decorators ────────────────────────────────────────────────────────────────

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('is_admin'):
            messages.error(request, 'Admin login required.')
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)
    return wrapper


def officer_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('officer_id'):
            messages.error(request, 'Please login as an officer.')
            return redirect('officer_login')
        return view_func(request, *args, **kwargs)
    return wrapper


def get_current_officer(request):
    oid = request.session.get('officer_id')
    if oid:
        try:
            return PoliceOfficer.objects.get(pk=oid)
        except PoliceOfficer.DoesNotExist:
            pass
    return None


# ── Landing ───────────────────────────────────────────────────────────────────

def index(request):
    return render(request, 'index.html')


# ══════════════════════════════════════════════════════════════════════════════
# ADMIN VIEWS
# ══════════════════════════════════════════════════════════════════════════════

def admin_login(request):
    if request.session.get('is_admin'):
        return redirect('admin_dashboard')
    if request.method == 'POST':
        form = AdminLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            if username == settings.ADMIN_USERNAME and password == settings.ADMIN_PASSWORD:
                request.session['is_admin'] = True
                request.session['admin_username'] = username
                messages.success(request, f'Welcome back, {username}!')
                return redirect('admin_dashboard')
            messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = AdminLoginForm()
    return render(request, 'admin_panel/login.html', {'form': form})


def admin_logout(request):
    request.session.flush()
    messages.success(request, 'You have been logged out.')
    return redirect('admin_login')


@admin_required
def admin_dashboard(request):
    blk_status = get_blockchain_status()
    context = {
        'total_stations':  PoliceStation.objects.count(),
        'total_officers':  PoliceOfficer.objects.count(),
        'total_criminals': Criminal.objects.count(),
        'total_searches':  SearchLog.objects.count(),
        'recent_criminals': Criminal.objects.order_by('-created_at')[:5],
        'recent_searches':  SearchLog.objects.select_related('officer').order_by('-searched_at')[:5],
        'blockchain_connected': blk_status['connected'],
    }
    return render(request, 'admin_panel/dashboard.html', context)


# ── Stations ──────────────────────────────────────────────────────────────────

@admin_required
def stations_list(request):
    stations = PoliceStation.objects.all()
    return render(request, 'admin_panel/stations_list.html', {'stations': stations})


@admin_required
def station_add(request):
    form = StationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Police station added successfully.')
        return redirect('stations_list')
    return render(request, 'admin_panel/station_form.html', {'form': form, 'action': 'Add'})


@admin_required
def station_edit(request, pk):
    station = get_object_or_404(PoliceStation, pk=pk)
    form = StationForm(request.POST or None, instance=station)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Station updated successfully.')
        return redirect('stations_list')
    return render(request, 'admin_panel/station_form.html', {'form': form, 'action': 'Edit'})


@admin_required
def station_delete(request, pk):
    station = get_object_or_404(PoliceStation, pk=pk)
    if request.method == 'POST':
        station.delete()
        messages.success(request, 'Station deleted.')
        return redirect('stations_list')
    return render(request, 'admin_panel/confirm_delete.html', {'obj': station, 'type': 'Station'})


# ── Officers ──────────────────────────────────────────────────────────────────

@admin_required
def officers_list(request):
    officers = PoliceOfficer.objects.select_related('officer_station').all()
    return render(request, 'admin_panel/officers_list.html', {'officers': officers})


@admin_required
def officer_add(request):
    form = OfficerForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        officer = form.save(commit=False)
        officer.officer_password = hashlib.sha256(
            form.cleaned_data['officer_password'].encode()
        ).hexdigest()
        officer.save()
        messages.success(request, f'Officer {officer.officer_name} added.')
        return redirect('officers_list')
    return render(request, 'admin_panel/officer_form.html', {'form': form, 'action': 'Add'})


@admin_required
def officer_edit(request, pk):
    officer = get_object_or_404(PoliceOfficer, pk=pk)
    form = OfficerForm(request.POST or None, request.FILES or None, instance=officer)
    if request.method == 'POST' and form.is_valid():
        o = form.save(commit=False)
        raw_pwd = form.cleaned_data.get('officer_password', '')
        if raw_pwd:
            o.officer_password = hashlib.sha256(raw_pwd.encode()).hexdigest()
        o.save()
        messages.success(request, 'Officer updated.')
        return redirect('officers_list')
    return render(request, 'admin_panel/officer_form.html', {'form': form, 'action': 'Edit'})


@admin_required
def officer_delete(request, pk):
    officer = get_object_or_404(PoliceOfficer, pk=pk)
    if request.method == 'POST':
        officer.delete()
        messages.success(request, 'Officer deleted.')
        return redirect('officers_list')
    return render(request, 'admin_panel/confirm_delete.html', {'obj': officer, 'type': 'Officer'})


# ── Criminals ─────────────────────────────────────────────────────────────────

@admin_required
def criminals_list(request):
    criminals = Criminal.objects.all()
    query = request.GET.get('q', '')
    if query:
        criminals = criminals.filter(criminal_name__icontains=query) | \
                    criminals.filter(criminal_aadhar__icontains=query) | \
                    criminals.filter(crime_type__icontains=query)
    return render(request, 'admin_panel/criminals_list.html',
                  {'criminals': criminals, 'query': query})


@admin_required
def criminal_add(request):
    form = CriminalForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        criminal = form.save(commit=False)
        # Store on blockchain
        blk = store_record_hash(
            aadhar=form.cleaned_data['criminal_aadhar'],
            crime_type=form.cleaned_data['crime_type'],
            description=form.cleaned_data['crime_description'],
            crime_date=str(form.cleaned_data['crime_date']),
        )
        criminal.aadhar_blk      = blk['aadhar_blk']
        criminal.type_blk        = blk['type_blk']
        criminal.desc_blk        = blk['desc_blk']
        criminal.date_blk        = blk['date_blk']
        criminal.blockchain_tx   = blk['tx']
        criminal.blockchain_status = blk['status']
        criminal.save()
        messages.success(request, f'Criminal record added. Blockchain: {blk["status"]}.')
        return redirect('criminals_list')
    return render(request, 'admin_panel/criminal_form.html', {'form': form, 'action': 'Add'})


@admin_required
def criminal_edit(request, pk):
    criminal = get_object_or_404(Criminal, pk=pk)
    form = CriminalForm(request.POST or None, request.FILES or None, instance=criminal)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Criminal record updated.')
        return redirect('criminals_list')
    return render(request, 'admin_panel/criminal_form.html', {'form': form, 'action': 'Edit'})


@admin_required
def criminal_delete(request, pk):
    criminal = get_object_or_404(Criminal, pk=pk)
    if request.method == 'POST':
        criminal.delete()
        messages.success(request, 'Criminal record deleted.')
        return redirect('criminals_list')
    return render(request, 'admin_panel/confirm_delete.html', {'obj': criminal, 'type': 'Criminal'})


# ══════════════════════════════════════════════════════════════════════════════
# OFFICER VIEWS
# ══════════════════════════════════════════════════════════════════════════════

def officer_login(request):
    if request.session.get('officer_id'):
        return redirect('officer_dashboard')

    form = OfficerLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        badge = form.cleaned_data['officer_badgeno']
        raw_pwd = form.cleaned_data['officer_password']
        hashed_pwd = hashlib.sha256(raw_pwd.encode()).hexdigest()
        try:
            officer = PoliceOfficer.objects.get(
                officer_badgeno=badge,
                officer_password=hashed_pwd,
                is_approved=True,
            )
            # Generate OTP
            otp = str(random.randint(100000, 999999))
            officer.officer_otp = otp
            officer.otp_created_at = timezone.now()
            officer.save()

            # Store officer id in session temporarily for OTP step
            request.session['pending_officer_id'] = officer.pk
            request.session['pending_badge'] = badge

            # Send OTP (check terminal if console backend; check Gmail if SMTP configured)
            try:
                send_mail(
                    subject='Criminal ID System — Your Login OTP',
                    message=f'Dear {officer.officer_name},\n\nYour OTP is: {otp}\n\nValid for 5 minutes. Do not share this with anyone.\n\n— Criminal ID System',
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[officer.officer_email],
                    fail_silently=False,
                )
                messages.info(request, f'OTP sent to {officer.officer_email}. Please check your inbox.')
            except Exception as e:
                # Still show OTP in message if email fails (dev fallback)
                messages.warning(request, f'Email failed ({e}). Your OTP is: {otp} (dev mode)')
            return redirect('officer_otp_verify')
        except PoliceOfficer.DoesNotExist:
            messages.error(request, 'Invalid Badge Number or Password.')

    return render(request, 'officer/login.html', {'form': form})


def officer_otp_verify(request):
    pending_id = request.session.get('pending_officer_id')
    if not pending_id:
        return redirect('officer_login')

    form = OTPVerifyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        entered_otp = form.cleaned_data['otp']
        try:
            officer = PoliceOfficer.objects.get(pk=pending_id)
            # Check OTP validity (5 min window)
            otp_age = (timezone.now() - officer.otp_created_at).total_seconds()
            if officer.officer_otp == entered_otp and otp_age <= 300:
                officer.officer_otp = ''
                officer.save()
                # Clear pending and set active session
                del request.session['pending_officer_id']
                request.session.pop('pending_badge', None)
                request.session['officer_id'] = officer.pk
                messages.success(request, f'Welcome, {officer.officer_name}!')
                return redirect('officer_dashboard')
            elif otp_age > 300:
                messages.error(request, 'OTP expired. Please login again.')
                return redirect('officer_login')
            else:
                messages.error(request, 'Incorrect OTP.')
        except PoliceOfficer.DoesNotExist:
            messages.error(request, 'Session expired.')
            return redirect('officer_login')

    return render(request, 'officer/otp_verify.html', {'form': form})


def officer_logout(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully.')
    return redirect('officer_login')


@officer_required
def officer_dashboard(request):
    officer = get_current_officer(request)
    recent_searches = SearchLog.objects.filter(officer=officer).order_by('-searched_at')[:10]
    context = {
        'officer': officer,
        'recent_searches': recent_searches,
        'total_criminals': Criminal.objects.count(),
        'my_searches': SearchLog.objects.filter(officer=officer).count(),
    }
    return render(request, 'officer/dashboard.html', context)


@officer_required
def criminal_search(request):
    officer = get_current_officer(request)
    form = FaceSearchForm()
    results = []
    tmp_path = None
    searched = False

    if request.method == 'POST':
        form = FaceSearchForm(request.POST, request.FILES)
        if form.is_valid():
            searched = True
            query_file = request.FILES['query_image']
            tmp_path = save_temp_image(query_file)

            # Build candidate list from criminal database
            criminals = Criminal.objects.all()
            candidates = []
            for c in criminals:
                img_abs = get_media_path(c.criminal_profile)
                if os.path.exists(img_abs):
                    candidates.append({
                        'criminal_id': c.pk,
                        'image_path': img_abs,
                        'criminal': c,
                    })

            matches = search_criminal_database(tmp_path, candidates)

            # Enrich results
            for m in matches:
                results.append({
                    'criminal': m['criminal'],
                    'similarity': round(m['similarity'] * 100, 1),
                    'match': m['match'],
                })

            # Save search log
            log = SearchLog(
                officer=officer,
                result_count=len(results),
                match_found=len(results) > 0,
            )
            log.search_image.save(f'search_{officer.pk}_{timezone.now().timestamp()}.jpg',
                                   query_file, save=False)
            log.save()

            if tmp_path:
                cleanup_temp(tmp_path)

    return render(request, 'officer/search.html', {
        'form': form,
        'results': results,
        'searched': searched,
        'officer': officer,
    })


@officer_required
def officer_profile(request):
    officer = get_current_officer(request)
    return render(request, 'officer/profile.html', {'officer': officer})


@officer_required
def criminal_detail(request, pk):
    criminal = get_object_or_404(Criminal, pk=pk)
    officer = get_current_officer(request)
    return render(request, 'officer/criminal_detail.html', {
        'criminal': criminal,
        'officer': officer,
    })
