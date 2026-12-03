import os
import secrets
import uuid
from datetime import timedelta
from io import BytesIO
import qrcode
from django.db import models
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
from django.urls import reverse
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = [
        ('PATIENT', 'Patient (नागरिक / ਮਰੀਜ਼)'),
        ('DOCTOR', 'Doctor (चिकित्सक / ਡਾਕਟਰ)'),
        ('PHARMACIST', 'Pharmacist (औषधि वितरक / ਫਾਰਮਾਸਿਸਟ)'),
        ('ADMIN', 'Health Official / Administrator'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='PATIENT')
    phone_number = models.CharField(max_length=15, blank=True)
    preferred_language = models.CharField(
        max_length=10,
        choices=[('en', 'English'), ('hi', 'Hindi'), ('pa', 'Punjabi')],
        default='en'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_patient(self):
        return self.role == 'PATIENT'

    @property
    def is_doctor(self):
        return self.role == 'DOCTOR'

    @property
    def is_pharmacist(self):
        return self.role == 'PHARMACIST'

    @property
    def is_health_admin(self):
        return self.role == 'ADMIN' or self.is_superuser

    def __str__(self):
        full_name = self.get_full_name()
        return f"{full_name if full_name else self.username} ({self.get_role_display()})"


class PatientProfile(models.Model):
    BLOOD_GROUPS = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('UNKNOWN', 'Unknown / Not Tested'),
    ]

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    abha_id = models.CharField(
        max_length=20, blank=True, null=True, unique=True,
        help_text="14-digit Ayushman Bharat Health Account (ABHA) ID"
    )
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='M')
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUPS, default='UNKNOWN')
    
    # Critical Lifesaving Emergency Data
    allergies = models.TextField(blank=True, help_text="e.g. Penicillin, Sulfa, Peanuts, NSAIDs")
    chronic_conditions = models.TextField(blank=True, help_text="e.g. Type 2 Diabetes, Hypertension, Asthma")
    ongoing_medications = models.TextField(blank=True, help_text="Current daily medications")
    
    # Emergency Contacts
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True, help_text="e.g. Spouse, Father, Sibling")
    
    # Demographics & Low-Income / Free Access
    address = models.CharField(max_length=255, blank=True)
    village_or_city = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, default='Punjab')
    pincode = models.CharField(max_length=10, blank=True)
    
    has_ayushman_bharat_card = models.BooleanField(
        default=False,
        help_text="Eligible for PM-JAY / Free care up to ₹5 Lakhs"
    )
    ayushman_card_number = models.CharField(max_length=30, blank=True)
    is_bpl_card_holder = models.BooleanField(default=False, help_text="Below Poverty Line card holder for free medicines & OPD")
    
    qr_code = models.ImageField(upload_to='emergency_qr/', blank=True, null=True)

    def __str__(self):
        return f"Patient: {self.user.get_full_name() or self.user.username} (ABHA: {self.abha_id or 'Unlinked'})"

    def generate_emergency_qr(self, host_url='http://127.0.0.1:8000'):
        """Generates a high-contrast Emergency QR card pointing to the public emergency endpoint."""
        emergency_url = f"{host_url}/emergency/{self.uuid}/"
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=8,
            border=3,
        )
        qr.add_data(emergency_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#0f766e", back_color="white")
        
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        filename = f"qr_{self.uuid}.png"
        self.qr_code.save(filename, ContentFile(buffer.getvalue()), save=False)


class DoctorProfile(models.Model):
    SPECIALIZATION_CHOICES = [
        ('GENERAL', 'General Physician / Family Medicine'),
        ('CARDIOLOGY', 'Cardiologist (Heart Specialist)'),
        ('DIABETOLOGY', 'Diabetologist / Endocrinologist'),
        ('PEDIATRICS', 'Pediatrician (Child Specialist)'),
        ('GYNECOLOGY', 'Gynecologist & Obstetrician'),
        ('DERMATOLOGY', 'Dermatologist (Skin Specialist)'),
        ('ORTHOPEDICS', 'Orthopedic Surgeon (Bones & Joints)'),
        ('OPHTHALMOLOGY', 'Ophthalmologist (Eye Specialist)'),
        ('PULMONOLOGY', 'Pulmonologist (Chest & Lungs)'),
        ('PSYCHIATRY', 'Psychiatrist (Mental Health)'),
        ('NEPHROLOGY', 'Nephrologist (Kidney Specialist)'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    medical_registration_number = models.CharField(max_length=50, unique=True, help_text="State Medical Council / NMC Number")
    specialization = models.CharField(max_length=50, choices=SPECIALIZATION_CHOICES, default='GENERAL')
    qualification = models.CharField(max_length=100, default='MBBS, MD')
    hospital_name = models.CharField(max_length=200, help_text="Hospital, PHC, CHC, or Health Centre")
    is_govt_doctor = models.BooleanField(default=True, help_text="Government Doctor / PHC In-charge")
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0.00, help_text="Set to ₹0 for Free Government Care")
    experience_years = models.PositiveIntegerField(default=5)
    languages_spoken = models.CharField(max_length=150, default='Hindi, English, Punjabi')
    is_available_for_teleconsult = models.BooleanField(default=True, help_text="Provides remote consultations to rural villages")
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username} - {self.get_specialization_display()}"


class PharmacistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='pharmacist_profile')
    pharmacy_name = models.CharField(max_length=200, help_text="Pharmacy or Pradhan Mantri Jan Aushadhi Kendra Name")
    is_jan_aushadhi_kendra = models.BooleanField(default=True, help_text="Operates a PM Jan Aushadhi Kendra")
    license_number = models.CharField(max_length=50, unique=True)
    address = models.CharField(max_length=255)
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100, default='Punjab')
    phone = models.CharField(max_length=15)

    def __str__(self):
        return f"{self.pharmacy_name} ({'Jan Aushadhi' if self.is_jan_aushadhi_kendra else 'Retail Pharmacy'})"


class OTPVerification(models.Model):
    PURPOSE_CHOICES = [
        ('LOGIN', 'OTP Login'),
        ('RESET_PASSWORD', 'Forgot Password'),
        ('REGISTER', 'Registration Verification'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='otp_codes')
    identifier = models.CharField(max_length=150, db_index=True)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='LOGIN')
    otp_hash = models.CharField(max_length=128)
    attempts = models.PositiveIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ['-created_at']

    @classmethod
    def create_otp(cls, identifier, purpose='LOGIN', user=None, ttl_minutes=10):
        """Invalidates prior active OTPs for the same identifier+purpose and creates a hashed 6-digit OTP."""
        normalized = (identifier or '').strip()
        cls.objects.filter(identifier__iexact=normalized, purpose=purpose, is_used=False).update(is_used=True)

        raw_code = f"{secrets.randbelow(900000) + 100000}"
        otp_obj = cls.objects.create(
            user=user,
            identifier=normalized,
            purpose=purpose,
            otp_hash=make_password(raw_code),
            expires_at=timezone.now() + timedelta(minutes=ttl_minutes),
        )
        return otp_obj, raw_code

    def is_expired(self):
        return timezone.now() > self.expires_at

    def verify_code(self, raw_code):
        """Verifies OTP code with expiry and max-attempt protection."""
        if self.is_used:
            return False, "This OTP has already been used. Please request a new OTP."
        if self.is_expired():
            return False, "This OTP has expired. Please request a new OTP."
        if self.attempts >= 5:
            return False, "Too many failed attempts. Please request a new OTP."

        if check_password((raw_code or '').strip(), self.otp_hash):
            self.is_used = True
            self.save(update_fields=['is_used'])
            return True, "OTP verified successfully."

        self.attempts += 1
        self.save(update_fields=['attempts'])
        remaining = max(0, 5 - self.attempts)
        return False, f"Invalid OTP code. {remaining} attempt(s) remaining."

    def __str__(self):
        return f"OTP ({self.purpose}) for {self.identifier} [{'USED' if self.is_used else 'ACTIVE'}]"
