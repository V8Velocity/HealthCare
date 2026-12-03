from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, PatientProfile, DoctorProfile, PharmacistProfile, OTPVerification

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'phone_number', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Swasthya Setu Role Details', {'fields': ('role', 'phone_number', 'preferred_language')}),
    )

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'abha_id', 'blood_group', 'village_or_city', 'district', 'has_ayushman_bharat_card', 'is_bpl_card_holder')
    list_filter = ('blood_group', 'has_ayushman_bharat_card', 'is_bpl_card_holder', 'district')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'abha_id', 'emergency_contact_phone')

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'hospital_name', 'is_govt_doctor', 'consultation_fee', 'is_available_for_teleconsult')
    list_filter = ('specialization', 'is_govt_doctor', 'is_available_for_teleconsult')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'medical_registration_number', 'hospital_name')

@admin.register(PharmacistProfile)
class PharmacistProfileAdmin(admin.ModelAdmin):
    list_display = ('pharmacy_name', 'user', 'is_jan_aushadhi_kendra', 'district', 'phone')
    list_filter = ('is_jan_aushadhi_kendra', 'district')


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    list_display = ('identifier', 'purpose', 'user', 'attempts', 'is_used', 'expires_at', 'created_at')
    list_filter = ('purpose', 'is_used')
    search_fields = ('identifier', 'user__username', 'user__email', 'user__phone_number')
