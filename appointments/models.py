import datetime
from django.db import models
from django.utils import timezone
from accounts.models import PatientProfile, DoctorProfile

class DoctorSlot(models.Model):
    SLOT_TYPES = [
        ('IN_PERSON', 'In-Person (OPD Hospital / PHC)'),
        ('TELEMEDICINE', 'Tele-Consultation (Online Video / Chat)'),
    ]

    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_type = models.CharField(max_length=20, choices=SLOT_TYPES, default='IN_PERSON')
    max_patients = models.PositiveIntegerField(default=15, help_text="Maximum capacity for this OPD/teleconsult batch")
    booked_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ('doctor', 'date', 'start_time', 'slot_type')

    def __str__(self):
        return f"{self.doctor} - {self.date} ({self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}) [{self.get_slot_type_display()}]"

    @property
    def is_full(self):
        return self.booked_count >= self.max_patients

    @property
    def remaining_slots(self):
        return max(0, self.max_patients - self.booked_count)


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Confirmation'),
        ('CONFIRMED', 'Confirmed (In Queue)'),
        ('IN_PROGRESS', 'Doctor Consultation In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    CONSULTATION_TYPES = [
        ('IN_PERSON', 'In-Person OPD (PHC / Hospital)'),
        ('TELEMEDICINE', 'Tele-Consultation (Remote Video / Audio)'),
    ]

    token_number = models.CharField(max_length=30, unique=True, editable=False)
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='appointments')
    slot = models.ForeignKey(DoctorSlot, on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')
    appointment_date = models.DateField()
    consultation_type = models.CharField(max_length=20, choices=CONSULTATION_TYPES, default='IN_PERSON')
    symptoms = models.TextField(help_text="Chief complaints or reasons for visit")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CONFIRMED')
    
    # Queue Management
    queue_position = models.PositiveIntegerField(default=1)
    estimated_wait_time_minutes = models.PositiveIntegerField(default=15)
    is_free_care = models.BooleanField(default=True, help_text="Free under Government / Ayushman Bharat scheme")
    
    doctor_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['appointment_date', 'queue_position', 'created_at']

    def save(self, *args, **kwargs):
        if not self.token_number:
            appt_date = self.appointment_date or timezone.now().date()
            date_prefix = appt_date.strftime('%Y%m%d')
            type_code = 'OPD' if self.consultation_type == 'IN_PERSON' else 'TEL'
            token_prefix = f"{type_code}-{date_prefix}-"

            # Per-doctor queue position for the selected date
            doctor_today_count = Appointment.objects.filter(
                doctor=self.doctor,
                appointment_date=appt_date,
            ).count() + 1

            # Globally unique sequential token across all doctors for that date & type
            seq = Appointment.objects.filter(token_number__startswith=token_prefix).count() + 1
            candidate_token = f"{token_prefix}{seq:03d}"
            while Appointment.objects.filter(token_number=candidate_token).exists():
                seq += 1
                candidate_token = f"{token_prefix}{seq:03d}"

            self.token_number = candidate_token
            self.queue_position = doctor_today_count
            self.estimated_wait_time_minutes = max(5, (doctor_today_count - 1) * 12)
            
            # Check free care criteria
            if self.patient.has_ayushman_bharat_card or self.patient.is_bpl_card_holder or self.doctor.is_govt_doctor or self.doctor.consultation_fee == 0:
                self.is_free_care = True
            else:
                self.is_free_care = False

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Token: {self.token_number} | {self.patient.user.get_full_name()} with {self.doctor.user.get_full_name()} ({self.status})"
