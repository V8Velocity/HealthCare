import json
import re
import uuid
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import User, PatientProfile, DoctorProfile, OTPVerification
from .forms import PatientRegistrationForm, DoctorRegistrationForm, PatientProfileUpdateForm


def _normalize_phone(raw_val):
    digits = re.sub(r'\D', '', raw_val or '')
    if len(digits) > 10 and digits.startswith('91'):
        return digits[-10:]
    return digits


def _find_user_by_identifier(identifier):
    cleaned = (identifier or '').strip()
    if not cleaned:
        return None

    user = User.objects.filter(
        Q(username__iexact=cleaned) | Q(email__iexact=cleaned) | Q(phone_number__iexact=cleaned)
    ).first()
    if user:
        return user

    norm_phone = _normalize_phone(cleaned)
    if len(norm_phone) >= 10:
        for candidate in User.objects.exclude(phone_number=''):
            if _normalize_phone(candidate.phone_number) == norm_phone:
                return candidate
    return None


def _mask_target(identifier, user=None):
    target = (user.email if user and user.email else '') or (user.phone_number if user and user.phone_number else '') or identifier
    if '@' in target:
        local, domain = target.split('@', 1)
        masked_local = (local[:2] + '***') if len(local) > 2 else '***'
        return f"{masked_local}@{domain}"
    if len(target) >= 6:
        return f"{target[:2]}****{target[-2:]}"
    return target


def _deliver_otp(identifier, raw_code, purpose, user=None):
    purpose_labels = {
        'LOGIN': 'Sign In Verification',
        'RESET_PASSWORD': 'Password Reset',
        'REGISTER': 'Registration Verification',
    }
    subject = f"Swasthya Setu OTP - {purpose_labels.get(purpose, 'Verification')}"
    message = (
        f"Your Swasthya Setu 6-digit OTP for {purpose_labels.get(purpose, 'Verification')} is: {raw_code}\n"
        f"This OTP is valid for 10 minutes. Do not share this code with anyone."
    )

    recipient_email = None
    if user and user.email:
        recipient_email = user.email
    elif '@' in (identifier or ''):
        recipient_email = identifier.strip()

    if recipient_email:
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient_email], fail_silently=True)
        except Exception:
            pass

    # If no real SMTP host is configured, expose simulated OTP for demo/testing
    smtp_configured = bool(getattr(settings, 'EMAIL_HOST', ''))
    return None if smtp_configured else raw_code


def _resolve_login_post_data(request):
    """Allows logging in with username, registered email, or phone number."""
    post_data = request.POST.copy()
    raw_identifier = (post_data.get('username') or '').strip()
    if raw_identifier and not User.objects.filter(username=raw_identifier).exists():
        matched_user = _find_user_by_identifier(raw_identifier)
        if matched_user:
            post_data['username'] = matched_user.username
    return post_data


def login_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    portal = request.GET.get('portal', 'patient')

    if request.method == 'POST':
        resolved_post = _resolve_login_post_data(request)
        form = AuthenticationForm(request, data=resolved_post)
        selected_portal = request.POST.get('portal', portal)
        remember_me = request.POST.get('remember_me')

        if form.is_valid():
            user = form.get_user()

            # Verify role alignment if specific portal was chosen
            if selected_portal == 'doctor' and not (user.is_doctor or user.is_staff):
                messages.warning(request, "This account is registered as a Patient. Redirecting you to your Patient Health Portal.")
            elif selected_portal == 'admin' and not (user.is_health_admin or user.is_staff):
                messages.error(request, "Access restricted. You must have Health Administrator credentials to access the Directorate portal.")
                return render(request, 'accounts/login.html', {'form': form, 'portal': selected_portal})

            login(request, user)

            if remember_me:
                request.session.set_expiry(1209600)  # 2 weeks
            else:
                request.session.set_expiry(0)  # On browser close

            messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
            return redirect('core:dashboard')
        else:
            messages.error(request, "Invalid username or password. Please check your credentials and try again.")
            portal = selected_portal
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form, 'portal': portal})


@require_POST
def send_otp_api(request):
    try:
        if request.content_type and 'application/json' in request.content_type:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        else:
            payload = request.POST
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'Invalid request payload.'}, status=400)

    identifier = (payload.get('identifier') or '').strip()
    purpose = (payload.get('purpose') or 'LOGIN').strip().upper()
    if purpose not in {'LOGIN', 'RESET_PASSWORD', 'REGISTER'}:
        purpose = 'LOGIN'

    if not identifier:
        return JsonResponse({'ok': False, 'error': 'Please enter a valid mobile number, email, or username.'}, status=400)

    user = None
    if purpose in {'LOGIN', 'RESET_PASSWORD'}:
        user = _find_user_by_identifier(identifier)
        if not user:
            return JsonResponse({
                'ok': False,
                'error': 'No registered account found with that mobile number, email, or username.'
            }, status=404)

    _, raw_code = OTPVerification.create_otp(identifier=identifier, purpose=purpose, user=user)
    demo_otp = _deliver_otp(identifier, raw_code, purpose, user=user)

    response_data = {
        'ok': True,
        'message': f"6-digit OTP sent to {_mask_target(identifier, user=user)}. Valid for 10 minutes.",
        'masked_target': _mask_target(identifier, user=user),
        'expires_in_minutes': 10,
    }
    if demo_otp:
        response_data['demo_otp'] = demo_otp
    return JsonResponse(response_data)


@require_POST
def verify_otp_api(request):
    try:
        if request.content_type and 'application/json' in request.content_type:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        else:
            payload = request.POST
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'Invalid request payload.'}, status=400)

    identifier = (payload.get('identifier') or '').strip()
    otp_code = (payload.get('otp_code') or '').strip()
    purpose = (payload.get('purpose') or 'REGISTER').strip().upper()

    if not identifier or not otp_code:
        return JsonResponse({'ok': False, 'error': 'Identifier and 6-digit OTP are required.'}, status=400)

    otp_record = OTPVerification.objects.filter(
        identifier__iexact=identifier,
        purpose=purpose,
        is_used=False
    ).order_by('-created_at').first()

    if not otp_record:
        return JsonResponse({'ok': False, 'error': 'No active OTP found. Please click Send OTP first.'}, status=404)

    is_valid, msg = otp_record.verify_code(otp_code)
    if not is_valid:
        return JsonResponse({'ok': False, 'error': msg}, status=400)

    request.session['otp_verified_identifier'] = identifier
    request.session['otp_verified_purpose'] = purpose
    return JsonResponse({'ok': True, 'message': msg})


def otp_login_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    portal = request.GET.get('portal', request.POST.get('portal', 'patient'))
    identifier = request.POST.get('identifier', '').strip()
    step = 'verify' if request.method == 'POST' and request.POST.get('action') == 'send' else 'request'
    demo_otp = None

    if request.method == 'POST':
        action = request.POST.get('action', 'verify')
        if action == 'send':
            user = _find_user_by_identifier(identifier)
            if not user:
                messages.error(request, "No account found for that mobile number, email, or username.")
                return render(request, 'accounts/otp_login.html', {'portal': portal, 'identifier': identifier, 'step': 'request'})

            _, raw_code = OTPVerification.create_otp(identifier=identifier, purpose='LOGIN', user=user)
            demo_otp = _deliver_otp(identifier, raw_code, 'LOGIN', user=user)
            messages.success(request, f"6-digit OTP sent to {_mask_target(identifier, user=user)}.")
            return render(request, 'accounts/otp_login.html', {
                'portal': portal,
                'identifier': identifier,
                'step': 'verify',
                'demo_otp': demo_otp,
            })

        # Verify OTP & Login
        otp_code = (request.POST.get('otp_code') or '').strip()
        user = _find_user_by_identifier(identifier)
        if not user:
            messages.error(request, "No registered account found for that identifier.")
            return render(request, 'accounts/otp_login.html', {'portal': portal, 'identifier': identifier, 'step': 'request'})

        otp_record = OTPVerification.objects.filter(
            Q(identifier__iexact=identifier) | Q(user=user),
            purpose='LOGIN',
            is_used=False
        ).order_by('-created_at').first()

        if not otp_record:
            messages.error(request, "Please request an OTP code first.")
            return render(request, 'accounts/otp_login.html', {'portal': portal, 'identifier': identifier, 'step': 'request'})

        is_valid, msg = otp_record.verify_code(otp_code)
        if not is_valid:
            messages.error(request, msg)
            return render(request, 'accounts/otp_login.html', {'portal': portal, 'identifier': identifier, 'step': 'verify'})

        if portal == 'doctor' and not (user.is_doctor or user.is_staff):
            messages.warning(request, "This account is registered as a Patient. Redirecting to Patient Portal.")
        elif portal == 'admin' and not (user.is_health_admin or user.is_staff):
            messages.error(request, "Access restricted. Health Administrator credentials required.")
            return render(request, 'accounts/otp_login.html', {'portal': portal, 'identifier': identifier, 'step': 'request'})

        login(request, user)
        if request.POST.get('remember_me'):
            request.session.set_expiry(1209600)
        else:
            request.session.set_expiry(0)

        messages.success(request, f"OTP verified! Welcome back, {user.get_full_name() or user.username}.")
        return redirect('core:dashboard')

    return render(request, 'accounts/otp_login.html', {'portal': portal, 'identifier': identifier, 'step': step})


def forgot_password_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    identifier = request.POST.get('identifier', '').strip()
    step = 'request'
    demo_otp = None

    if request.method == 'POST':
        action = request.POST.get('action', 'send')
        user = _find_user_by_identifier(identifier)

        if not user:
            messages.error(request, "No account found with that username, email, or mobile number.")
            return render(request, 'accounts/forgot_password.html', {'identifier': identifier, 'step': 'request'})

        if action == 'send':
            _, raw_code = OTPVerification.create_otp(identifier=identifier, purpose='RESET_PASSWORD', user=user)
            demo_otp = _deliver_otp(identifier, raw_code, 'RESET_PASSWORD', user=user)
            messages.success(request, f"Password reset OTP sent to {_mask_target(identifier, user=user)}.")
            return render(request, 'accounts/forgot_password.html', {
                'identifier': identifier,
                'step': 'reset',
                'demo_otp': demo_otp,
            })

        # Reset password with OTP
        otp_code = (request.POST.get('otp_code') or '').strip()
        new_password = request.POST.get('new_password') or ''
        confirm_password = request.POST.get('confirm_password') or ''

        if len(new_password) < 6:
            messages.error(request, "New password must be at least 6 characters long.")
            return render(request, 'accounts/forgot_password.html', {'identifier': identifier, 'step': 'reset'})

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match. Please re-enter carefully.")
            return render(request, 'accounts/forgot_password.html', {'identifier': identifier, 'step': 'reset'})

        otp_record = OTPVerification.objects.filter(
            Q(identifier__iexact=identifier) | Q(user=user),
            purpose='RESET_PASSWORD',
            is_used=False
        ).order_by('-created_at').first()

        if not otp_record:
            messages.error(request, "No active reset OTP found. Please request a new OTP.")
            return render(request, 'accounts/forgot_password.html', {'identifier': identifier, 'step': 'request'})

        is_valid, msg = otp_record.verify_code(otp_code)
        if not is_valid:
            messages.error(request, msg)
            return render(request, 'accounts/forgot_password.html', {'identifier': identifier, 'step': 'reset'})

        user.set_password(new_password)
        user.save(update_fields=['password'])
        messages.success(request, "Your password has been reset successfully! Please sign in with your new password.")
        return redirect('accounts:login')

    return render(request, 'accounts/forgot_password.html', {'identifier': identifier, 'step': step})



def register_patient(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your Swasthya Setu digital health account and Emergency Health QR card have been created!")
            return redirect('core:dashboard')
    else:
        form = PatientRegistrationForm()

    return render(request, 'accounts/register_patient.html', {'form': form})


def register_doctor(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Doctor account created! Welcome to Swasthya Setu Provider Network.")
            return redirect('appointments:doctor_queue')
    else:
        form = DoctorRegistrationForm()

    return render(request, 'accounts/register_doctor.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('core:home')


@login_required
def profile_view(request):
    user = request.user
    if user.is_patient:
        profile = user.patient_profile
        if request.method == 'POST':
            form = PatientProfileUpdateForm(request.POST, instance=profile)
            if form.is_valid():
                form.save()
                profile.generate_emergency_qr(request.build_absolute_uri('/')[:-1])
                profile.save()
                messages.success(request, "Medical profile and Emergency QR card updated!")
                return redirect('accounts:profile')
        else:
            form = PatientProfileUpdateForm(instance=profile)
        return render(request, 'accounts/patient_profile.html', {'form': form, 'profile': profile})
    elif user.is_doctor:
        profile = user.doctor_profile
        return render(request, 'accounts/doctor_profile.html', {'profile': profile})
    else:
        return render(request, 'accounts/generic_profile.html', {'user': user})


def emergency_card_view(request, patient_uuid):
    """
    Publicly accessible Emergency Lifesaver endpoint.
    Scanned via QR Code on patient wristband, physical card, or phone lockscreen.
    Displays non-sensitive, critical emergency parameters:
    - Blood Group
    - Severe Allergies
    - Chronic Conditions
    - Emergency Contacts (1-touch call)
    - Ayushman / BPL eligibility status
    """
    patient = get_object_or_404(PatientProfile, uuid=patient_uuid)
    return render(request, 'accounts/emergency_card.html', {
        'patient': patient,
        'user_obj': patient.user,
    })


@login_required
def print_health_card(request):
    if not request.user.is_patient:
        messages.error(request, "Health Card is available for patient accounts.")
        return redirect('core:dashboard')

    profile = request.user.patient_profile
    if not profile.qr_code:
        profile.generate_emergency_qr(request.build_absolute_uri('/')[:-1])
        profile.save()

    return render(request, 'accounts/print_health_card.html', {
        'profile': profile,
    })
