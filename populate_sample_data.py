import os
import django
from datetime import date, time, timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'swasthya_setu.settings')
django.setup()

from accounts.models import User, PatientProfile, DoctorProfile, PharmacistProfile
from appointments.models import DoctorSlot, Appointment
from records.models import Prescription, PrescriptionItem, LabReport, VitalsLog
from telemedicine.models import TeleconsultationRoom, ConsultationChatMessage
from medicines.models import GenericMedicine
from locator.models import HealthcareCenter
from ai_engine.models import HealthAssessmentRecord
from ai_engine.ml_models import predict_diabetes, predict_heart_disease, predict_anemia


def populate():
    print("Populating Swasthya Setu database...")

    # 1. Create Superuser / Admin
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'first_name': 'Health',
            'last_name': 'Directorate',
            'email': 'admin@swasthyasetu.gov.in',
            'role': 'ADMIN',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    admin_user.set_password('admin123')
    admin_user.save()

    # 2. Create Doctors
    doc1_user, _ = User.objects.get_or_create(
        username='dr_sharma',
        defaults={
            'first_name': 'Rajesh',
            'last_name': 'Sharma',
            'email': 'dr.sharma@swasthyasetu.gov.in',
            'role': 'DOCTOR',
            'phone_number': '+91-9876543210'
        }
    )
    doc1_user.set_password('doctor123')
    doc1_user.save()

    doc1_profile, _ = DoctorProfile.objects.get_or_create(
        user=doc1_user,
        defaults={
            'medical_registration_number': 'MCI-2012-98421',
            'specialization': 'GENERAL',
            'qualification': 'MBBS, MD (Internal Medicine)',
            'hospital_name': 'Civil Hospital & District PHC Hub',
            'is_govt_doctor': True,
            'consultation_fee': 0.00,
            'experience_years': 12,
            'languages_spoken': 'Hindi, Punjabi, English',
            'is_available_for_teleconsult': True,
            'bio': 'Senior Medical Officer dedicated to affordable rural healthcare and early disease intervention.'
        }
    )

    doc2_user, _ = User.objects.get_or_create(
        username='dr_kaur',
        defaults={
            'first_name': 'Simran',
            'last_name': 'Kaur',
            'email': 'dr.kaur@swasthyasetu.gov.in',
            'role': 'DOCTOR',
            'phone_number': '+91-9812345678'
        }
    )
    doc2_user.set_password('doctor123')
    doc2_user.save()

    doc2_profile, _ = DoctorProfile.objects.get_or_create(
        user=doc2_user,
        defaults={
            'medical_registration_number': 'PMC-2015-44210',
            'specialization': 'CARDIOLOGY',
            'qualification': 'MBBS, MD, DM (Cardiology)',
            'hospital_name': 'Punjab Government Heart Institute & Tele-Hub',
            'is_govt_doctor': True,
            'consultation_fee': 0.00,
            'experience_years': 9,
            'languages_spoken': 'Punjabi, Hindi, English',
            'is_available_for_teleconsult': True,
            'bio': 'Cardiovascular specialist offering free digital tele-consultations to remote health centers.'
        }
    )

    doc3_user, _ = User.objects.get_or_create(
        username='dr_verma',
        defaults={
            'first_name': 'Ananya',
            'last_name': 'Verma',
            'email': 'dr.verma@swasthyasetu.gov.in',
            'role': 'DOCTOR',
            'phone_number': '+91-9723456789'
        }
    )
    doc3_user.set_password('doctor123')
    doc3_user.save()

    doc3_profile, _ = DoctorProfile.objects.get_or_create(
        user=doc3_user,
        defaults={
            'medical_registration_number': 'DMC-2018-77319',
            'specialization': 'DIABETOLOGY',
            'qualification': 'MBBS, MD, Fellowship in Diabetology',
            'hospital_name': 'Community Health Centre (CHC) Diabetology Clinic',
            'is_govt_doctor': True,
            'consultation_fee': 50.00,
            'experience_years': 7,
            'languages_spoken': 'Hindi, English',
            'is_available_for_teleconsult': True,
            'bio': 'Specialist in metabolic wellness, lifestyle reversal, and affordable diabetes management.'
        }
    )

    # 3. Create Patients
    pat1_user, _ = User.objects.get_or_create(
        username='ramesh_kumar',
        defaults={
            'first_name': 'Ramesh',
            'last_name': 'Kumar',
            'email': 'ramesh.farmer@gmail.com',
            'role': 'PATIENT',
            'phone_number': '+91-9988776655'
        }
    )
    pat1_user.set_password('patient123')
    pat1_user.save()

    pat1_profile, _ = PatientProfile.objects.get_or_create(
        user=pat1_user,
        defaults={
            'abha_id': '91-4521-8734-9012',
            'date_of_birth': date(1974, 5, 14),
            'gender': 'M',
            'blood_group': 'B+',
            'allergies': 'Penicillin, Sulfa drugs',
            'chronic_conditions': 'Type-2 Diabetes (Diagnosed 2021), Hypertension',
            'ongoing_medications': 'Metformin 500mg, Telmisartan 40mg',
            'emergency_contact_name': 'Sunita Devi (Wife)',
            'emergency_contact_phone': '+91-9988776650',
            'emergency_contact_relation': 'Spouse',
            'address': 'House 42, Village Kartarpur near Gurdwara',
            'village_or_city': 'Kartarpur Village',
            'district': 'Jalandhar',
            'state': 'Punjab',
            'pincode': '144801',
            'has_ayushman_bharat_card': True,
            'ayushman_card_number': 'AB-PB-10492819',
            'is_bpl_card_holder': True
        }
    )
    pat1_profile.generate_emergency_qr()
    pat1_profile.save()

    pat2_user, _ = User.objects.get_or_create(
        username='gurpreet_singh',
        defaults={
            'first_name': 'Gurpreet',
            'last_name': 'Singh',
            'email': 'gurpreet.s@gmail.com',
            'role': 'PATIENT',
            'phone_number': '+91-9871122334'
        }
    )
    pat2_user.set_password('patient123')
    pat2_user.save()

    pat2_profile, _ = PatientProfile.objects.get_or_create(
        user=pat2_user,
        defaults={
            'abha_id': '91-8832-1194-5541',
            'date_of_birth': date(1989, 8, 22),
            'gender': 'M',
            'blood_group': 'O+',
            'allergies': 'No known drug allergies',
            'chronic_conditions': 'Mild Asthmatic Bronchitis',
            'ongoing_medications': 'Salbutamol Inhaler SOS',
            'emergency_contact_name': 'Harpreet Singh (Brother)',
            'emergency_contact_phone': '+91-9871122339',
            'emergency_contact_relation': 'Brother',
            'address': 'Model Town, Street 4',
            'village_or_city': 'Jalandhar City',
            'district': 'Jalandhar',
            'state': 'Punjab',
            'pincode': '144003',
            'has_ayushman_bharat_card': False,
            'is_bpl_card_holder': False
        }
    )
    pat2_profile.generate_emergency_qr()
    pat2_profile.save()

    # 4. Create Pharmacist
    pharma_user, _ = User.objects.get_or_create(
        username='pharma_gupta',
        defaults={
            'first_name': 'Ashok',
            'last_name': 'Gupta',
            'email': 'janaushadhi.jalandhar@gov.in',
            'role': 'PHARMACIST',
            'phone_number': '+91-9814455667'
        }
    )
    pharma_user.set_password('pharma123')
    pharma_user.save()

    pharma_profile, _ = PharmacistProfile.objects.get_or_create(
        user=pharma_user,
        defaults={
            'pharmacy_name': 'Pradhan Mantri Bhartiya Jan Aushadhi Kendra #2184',
            'is_jan_aushadhi_kendra': True,
            'license_number': 'PB-DL-2020-09812',
            'address': 'Opposite Civil Hospital Gate No. 2, GT Road',
            'district': 'Jalandhar',
            'state': 'Punjab',
            'phone': '+91-9814455667'
        }
    )

    # 5. Populate Generic vs Branded Medicines
    medicines_data = [
        # Antibiotics
        ('Augmentin 625 Duo', 'Amoxicillin + Potassium Clavulanate', 'ANTIBIOTIC', 'Tablet', '625 mg', 204.50, 45.00, 'PMBI-0012', 'Bacterial respiratory infections, sinusitis, skin infections', 'Take with meals to avoid gastric upset'),
        ('Azithral 500', 'Azithromycin', 'ANTIBIOTIC', 'Tablet', '500 mg', 125.00, 38.00, 'PMBI-0045', 'Throat infection, bronchitis, pneumonia, typhoid fever', 'Take 1 hour before or 2 hours after meals'),
        ('Ciplox 500', 'Ciprofloxacin', 'ANTIBIOTIC', 'Tablet', '500 mg', 48.00, 14.50, 'PMBI-0089', 'Urinary tract infections (UTI), infectious diarrhea', 'Drink plenty of water during treatment'),
        ('Taxim-O 200', 'Cefixime', 'ANTIBIOTIC', 'Tablet', '200 mg', 115.00, 28.00, 'PMBI-0102', 'Otitis media, urinary tract, respiratory infections', 'Complete full course as prescribed'),
        
        # Diabetes
        ('Glycomet 500 SR', 'Metformin Hydrochloride (Sustained Release)', 'DIABETES', 'Tablet', '500 mg', 48.00, 8.50, 'PMBI-0210', 'Type-2 Diabetes Mellitus blood sugar control', 'Take with breakfast or dinner'),
        ('Januvia 100mg', 'Sitagliptin Phosphate', 'DIABETES', 'Tablet', '100 mg', 385.00, 65.00, 'PMBI-0225', 'Type-2 Diabetes DPP-4 inhibitor', 'Take once daily with or without food'),
        ('Amaryl 2mg', 'Glimepiride', 'DIABETES', 'Tablet', '2 mg', 98.00, 16.00, 'PMBI-0238', 'Type-2 Diabetes stimulation of insulin secretion', 'Take just before first substantial meal'),
        ('Galvus Met 50/500', 'Vildagliptin + Metformin', 'DIABETES', 'Tablet', '50mg/500mg', 270.00, 52.00, 'PMBI-0250', 'Advanced combination glycemic control', 'Twice daily after meals'),
        
        # Cardiovascular & Hypertension
        ('Lipitor 20mg / Atorva 20', 'Atorvastatin Calcium', 'CARDIOVASCULAR', 'Tablet', '20 mg', 185.00, 22.00, 'PMBI-0310', 'High LDL cholesterol, prevention of heart attack and stroke', 'Take once daily at bedtime'),
        ('Telma 40', 'Telmisartan', 'CARDIOVASCULAR', 'Tablet', '40 mg', 135.00, 18.00, 'PMBI-0322', 'Hypertension (High Blood Pressure), cardiovascular risk reduction', 'Take same time every morning'),
        ('Amlong 5', 'Amlodipine Besylate', 'CARDIOVASCULAR', 'Tablet', '5 mg', 36.00, 6.00, 'PMBI-0335', 'Hypertension, chronic stable angina', 'Monitor BP weekly'),
        ('Ecosprin 75', 'Aspirin (Enteric Coated)', 'CARDIOVASCULAR', 'Tablet', '75 mg', 12.00, 4.00, 'PMBI-0348', 'Anti-platelet agent for heart attack prevention', 'Take after food'),
        ('Concor 5', 'Bisoprolol Fumarate', 'CARDIOVASCULAR', 'Tablet', '5 mg', 115.00, 21.00, 'PMBI-0360', 'Hypertension, heart failure, tachycardia', 'Take in morning with water'),

        # Pain & Fever
        ('Dolo 650 / Calpol 650', 'Paracetamol', 'ANALGESIC', 'Tablet', '650 mg', 34.00, 9.50, 'PMBI-0410', 'Fever, mild to moderate pain, body aches', 'Maximum 4 tablets per 24 hours'),
        ('Combiflam', 'Ibuprofen + Paracetamol', 'ANALGESIC', 'Tablet', '400mg/325mg', 45.00, 11.00, 'PMBI-0422', 'Severe dental pain, muscular sprain, joint pain', 'Always take after meals'),
        ('Voveran 50', 'Diclofenac Sodium', 'ANALGESIC', 'Tablet', '50 mg', 62.00, 12.50, 'PMBI-0435', 'Osteoarthritis, rheumatoid arthritis, acute inflammation', 'Take with an antacid if acidity occurs'),

        # Gastrointestinal
        ('Pantocid 40 / Pan 40', 'Pantoprazole Sodium', 'GASTRO', 'Tablet', '40 mg', 155.00, 24.00, 'PMBI-0510', 'GERD, acid reflux, peptic ulcers, heartburn', 'Take 30 minutes before morning breakfast'),
        ('Omee 20', 'Omeprazole', 'GASTRO', 'Capsule', '20 mg', 65.00, 13.00, 'PMBI-0525', 'Gastric hyperacidity and stomach ulcer treatment', 'Take on empty stomach'),
        ('Electral Powder', 'Oral Rehydration Salts (WHO Formula)', 'GASTRO', 'Sachet', '21.8 g', 24.00, 5.00, 'PMBI-0540', 'Dehydration prevention in diarrhea, vomiting, heatstroke', 'Dissolve 1 sachet in 1 liter clean drinking water'),

        # Respiratory
        ('Montair-LC', 'Montelukast Sodium + Levocetirizine', 'RESPIRATORY', 'Tablet', '10mg/5mg', 195.00, 32.00, 'PMBI-0610', 'Allergic rhinitis, seasonal sneezing, asthma maintenance', 'Take once daily in the evening'),
        ('Ascoril-LS Syrup', 'Levosalbutamol + Ambroxol + Guaiphenesin', 'RESPIRATORY', 'Syrup', '100 ml', 125.00, 28.00, 'PMBI-0625', 'Productive wet cough, chest congestion, bronchitis', 'Shake well before use'),

        # Nutrition & Anemia
        ('Livogen Z', 'Ferrous Fumarate + Folic Acid + Zinc', 'NUTRITION', 'Tablet', 'Standard', 92.00, 18.00, 'PMBI-0710', 'Iron deficiency anemia, nutritional deficiency in pregnancy', 'Take with citrus juice (Amla/Orange) for maximum absorption'),
        ('Shelcal 500', 'Calcium Carbonate + Vitamin D3', 'NUTRITION', 'Tablet', '500mg/250IU', 138.00, 26.00, 'PMBI-0725', 'Osteoporosis prevention, calcium deficiency, bone strength', 'Take after lunch or dinner'),
        ('Becosules Z', 'B-Complex Vitamins with Vitamin C and Zinc', 'NUTRITION', 'Capsule', 'Standard', 55.00, 14.00, 'PMBI-0740', 'Mouth ulcers, low immunity, convalescence', 'Take once daily after morning meal'),
    ]

    for brand, generic, cat, form, strength, b_price, j_price, code, ind, instr in medicines_data:
        GenericMedicine.objects.get_or_create(
            brand_name=brand,
            defaults={
                'generic_name': generic,
                'category': cat,
                'dosage_form': form,
                'strength': strength,
                'branded_market_price': b_price,
                'jan_aushadhi_price': j_price,
                'jan_aushadhi_code': code,
                'indications': ind,
                'usage_instructions': instr,
                'is_essential_who_nlem': True,
            }
        )

    # 6. Populate Healthcare Centers & Jan Aushadhi Kendras
    from locator.seed import seed_default_centers
    seed_default_centers()

    # 7. Create Doctor Availability Slots
    today = timezone.now().date()
    slot1, _ = DoctorSlot.objects.get_or_create(
        doctor=doc1_profile,
        date=today,
        start_time=time(9, 0),
        end_time=time(13, 0),
        slot_type='IN_PERSON',
        defaults={'max_patients': 20, 'booked_count': 2}
    )

    slot2, _ = DoctorSlot.objects.get_or_create(
        doctor=doc1_profile,
        date=today,
        start_time=time(14, 0),
        end_time=time(17, 0),
        slot_type='TELEMEDICINE',
        defaults={'max_patients': 15, 'booked_count': 1}
    )

    slot3, _ = DoctorSlot.objects.get_or_create(
        doctor=doc2_profile,
        date=today,
        start_time=time(10, 0),
        end_time=time(14, 0),
        slot_type='TELEMEDICINE',
        defaults={'max_patients': 12, 'booked_count': 1}
    )

    # 8. Create Appointments with Token Queue numbers
    appt1, _ = Appointment.objects.get_or_create(
        patient=pat1_profile,
        doctor=doc1_profile,
        appointment_date=today,
        consultation_type='IN_PERSON',
        defaults={
            'slot': slot1,
            'symptoms': 'Frequent thirst, blurred vision, numbness in toes, general fatigue.',
            'status': 'CONFIRMED',
            'queue_position': 1,
            'estimated_wait_time_minutes': 5,
            'is_free_care': True
        }
    )

    appt2, _ = Appointment.objects.get_or_create(
        patient=pat2_profile,
        doctor=doc1_profile,
        appointment_date=today,
        consultation_type='TELEMEDICINE',
        defaults={
            'slot': slot2,
            'symptoms': 'Dry wheezing cough, tightness in chest at night, seasonal dust allergy.',
            'status': 'IN_PROGRESS',
            'queue_position': 1,
            'estimated_wait_time_minutes': 0,
            'is_free_care': False
        }
    )

    # 9. Create Telemedicine Consultation Room & Chat Messages
    tele_room, _ = TeleconsultationRoom.objects.get_or_create(
        appointment=appt2,
        defaults={
            'jitsi_room_name': f"SwasthyaSetu-OPD-{appt2.token_number}",
            'is_active': True,
            'started_at': timezone.now() - timedelta(minutes=15),
            'doctor_clinical_notes': 'Patient reports nocturnal cough for 4 days. Peak flow assessment advised.'
        }
    )

    ConsultationChatMessage.objects.get_or_create(
        room=tele_room,
        sender=pat2_user,
        message="Namaste Doctor Sahab, I have had difficulty breathing during cold mornings.",
        defaults={'sent_at': timezone.now() - timedelta(minutes=12)}
    )
    ConsultationChatMessage.objects.get_or_create(
        room=tele_room,
        sender=doc1_user,
        message="Hello Gurpreet ji. I am reviewing your history. Have you had any fever or phlegm?",
        defaults={'sent_at': timezone.now() - timedelta(minutes=10)}
    )
    ConsultationChatMessage.objects.get_or_create(
        room=tele_room,
        sender=pat2_user,
        message="No fever, doctor. Mainly dry cough and tight chest when exposed to smoke or dust.",
        defaults={'sent_at': timezone.now() - timedelta(minutes=8)}
    )
    ConsultationChatMessage.objects.get_or_create(
        room=tele_room,
        sender=doc1_user,
        message="Understood. I am adding a digital prescription for Montelukast + Levocetirizine. Please pick the Jan Aushadhi generic version which is ₹32 instead of ₹195.",
        defaults={'sent_at': timezone.now() - timedelta(minutes=5)}
    )

    # 10. Digital Health Records (EHR): Prescriptions & Items
    rx1, _ = Prescription.objects.get_or_create(
        patient=pat1_profile,
        doctor=doc1_profile,
        appointment=appt1,
        defaults={
            'diagnosis': 'Type-2 Diabetes Mellitus with Mild Essential Hypertension',
            'clinical_notes': 'Patient is a farmer with irregular meal timings. Random blood sugar 192 mg/dL. Advised regular fasting and postprandial glucose tests.',
            'lifestyle_advice': 'Avoid sugar, sweets, and high-glycemic white rice. Walk 30 minutes daily after dinner. Drink 3 liters of boiled water.',
            'follow_up_date': today + timedelta(days=21)
        }
    )

    PrescriptionItem.objects.get_or_create(
        prescription=rx1,
        medicine_name='Glycomet 500 SR (Metformin HCl)',
        defaults={
            'generic_salt': 'Metformin Hydrochloride 500mg (Jan Aushadhi)',
            'dosage': '500 mg',
            'frequency': '1-0-1',
            'timing': 'AFTER_FOOD',
            'duration': '30 days',
            'special_instructions': 'Take with water after meals to minimize stomach upset.'
        }
    )

    PrescriptionItem.objects.get_or_create(
        prescription=rx1,
        medicine_name='Telma 40 (Telmisartan)',
        defaults={
            'generic_salt': 'Telmisartan 40mg (Jan Aushadhi)',
            'dosage': '40 mg',
            'frequency': '1-0-0',
            'timing': 'AFTER_FOOD',
            'duration': '30 days',
            'special_instructions': 'Take every morning at 8:00 AM.'
        }
    )

    # 11. Patient Vitals
    VitalsLog.objects.get_or_create(
        patient=pat1_profile,
        recorded_by=doc1_user,
        blood_pressure_systolic=138,
        blood_pressure_diastolic=88,
        fasting_blood_sugar=142.0,
        postprandial_blood_sugar=198.0,
        hemoglobin=13.2,
        pulse_rate=76,
        oxygen_saturation=98,
        body_temperature=98.4,
        weight_kg=74.5,
        height_cm=170.0
    )

    VitalsLog.objects.get_or_create(
        patient=pat2_profile,
        recorded_by=doc1_user,
        blood_pressure_systolic=120,
        blood_pressure_diastolic=78,
        fasting_blood_sugar=92.0,
        postprandial_blood_sugar=115.0,
        hemoglobin=14.8,
        pulse_rate=72,
        oxygen_saturation=99,
        body_temperature=98.2,
        weight_kg=68.0,
        height_cm=175.0
    )

    # 12. Run sample AI Health Risk Screenings
    res_diab = predict_diabetes(age=50, bmi=28.2, glucose=158, blood_pressure=138, family_history=1, physical_activity=0, frequent_urination=1)
    HealthAssessmentRecord.objects.get_or_create(
        patient=pat1_profile,
        assessment_type='DIABETES',
        defaults={
            'input_parameters': {'age': 50, 'bmi': 28.2, 'glucose': 158, 'blood_pressure': 138, 'family_history': 1},
            'risk_score': res_diab['risk_score'],
            'risk_level': res_diab['risk_level'],
            'clinical_recommendation': res_diab['recommendation'],
            'recommended_specialist': res_diab['specialist'],
            'top_contributing_factors': res_diab['contributing_factors']
        }
    )

    res_heart = predict_heart_disease(age=54, gender=1, chest_pain=2, resting_bp=145, cholesterol=235, fbs_over_120=1, max_hr=132, angina=1)
    HealthAssessmentRecord.objects.get_or_create(
        patient=pat1_profile,
        assessment_type='HEART',
        defaults={
            'input_parameters': {'age': 54, 'gender': 1, 'chest_pain': 2, 'resting_bp': 145, 'cholesterol': 235},
            'risk_score': res_heart['risk_score'],
            'risk_level': res_heart['risk_level'],
            'clinical_recommendation': res_heart['recommendation'],
            'recommended_specialist': res_heart['specialist'],
            'top_contributing_factors': res_heart['contributing_factors']
        }
    )

    res_anemia = predict_anemia(hemoglobin=9.2, gender=0, fatigue=4, pallor=1, breathlessness=1, pregnant=0)
    HealthAssessmentRecord.objects.get_or_create(
        patient=None,
        assessment_type='ANEMIA',
        defaults={
            'input_parameters': {'hemoglobin': 9.2, 'gender': 0, 'fatigue': 4, 'pallor': 1},
            'risk_score': res_anemia['risk_score'],
            'risk_level': res_anemia['risk_level'],
            'clinical_recommendation': res_anemia['recommendation'],
            'recommended_specialist': res_anemia['specialist'],
            'top_contributing_factors': res_anemia['contributing_factors']
        }
    )

    print("Swasthya Setu database successfully seeded with realistic healthcare data!")


if __name__ == '__main__':
    populate()
