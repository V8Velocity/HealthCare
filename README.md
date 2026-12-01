# Swasthya Setu (स्वास्थ्य सेतु / ਸਵਾਸਥ ਸੇਤੂ)
## Unified Digital Healthcare Platform for Equitable Universal Health Coverage

> **Major Project Proposal & Implementation**  
> *A scalable, high-efficiency digital health infrastructure bridging rural and urban healthcare divides in India.*

---

## 📌 Problem Statement
In India—particularly across rural villages and low-income urban communities—patients face severe systemic healthcare challenges:
1. **Endless OPD Queues**: Daily-wage laborers and families lose entire workdays standing in 4 to 6-hour unorganized hospital queues.
2. **Lost & Scattered Records**: Paper prescriptions and lab receipts get misplaced, forcing each new doctor to restart from scratch with repeated diagnostic costs.
3. **Severe Specialist Deficit in Rural Areas**: Villagers travel 100+ km to district hospitals for 5-minute routine consultations.
4. **Catastrophic Out-of-Pocket Medicine Costs**: Patients remain unaware of the Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP), spending up to 80–90% more on branded drugs.
5. **Delayed Detection of Non-Communicable Diseases (NCDs)**: Type-2 diabetes, hypertension, and nutritional anemia remain undiagnosed until irreversible damage occurs.
6. **Critical Golden-Hour Emergencies**: When an unconscious patient arrives at trauma care, doctors have no access to blood group, severe drug allergies (e.g., Penicillin), or family contact numbers.
7. **Linguistic Barriers**: Most health apps cater exclusively to English speakers.

---

## 💡 Solution: Swasthya Setu
**Swasthya Setu** is an end-to-end, full-stack Django platform engineered for 100% operational efficiency, scalability, and inclusivity. It integrates teleconsultation, ABHA-compatible digital records, machine learning early risk screening, a generic drug comparator, and instant emergency QR cards.

---

## 🚀 Key Modules & Implemented Features

### 1. Role-Based Access Control (RBAC)
- Custom User model supporting 4 distinct roles:
  - **Patient**: Access digital tokens, EHR prescriptions, lab uploads, emergency QR cards, and AI risk screeners.
  - **Doctor / Medical Officer**: Real-time OPD queue controller, chamber call-in system, digital prescription generator with generic salt suggestions.
  - **Pharmacist**: Jan Aushadhi inventory lookup, generic drug price verification, and dispensing.
  - **Health Administrator**: Public health surveillance, epidemiological trends, and operational load metrics.

### 2. Digital OPD Token & Live Queue Tracker
- Sequential token allocation (e.g., `OPD-20261117-001`).
- Dynamic wait-time computation and real-time position tracking (`#1 in line`, `#3 in line`).
- Auto-updating queue status every 20 seconds.
- Integrated SMS/Email notification simulation.

### 3. Electronic Health Records (EHR) & Paperless Prescriptions
- Lifetime digital prescriptions with diagnosis, doctor notes, diet advice, and follow-up dates.
- Diagnostic lab report upload portal (PDF/Image).
- Longitudinal clinical vitals tracker (Blood Pressure, Fasting/PP Glucose, Hemoglobin, BMI).

### 4. Remote WebRTC Tele-Consultation Hub
- In-browser, high-definition, encrypted video consultation powered by Jitsi Meet WebRTC.
- Works across slow rural 3G/4G connections with adaptive bitrate.
- Real-time in-consultation clinical chat with AJAX auto-polling (every 3s) and document sharing.

### 5. AI Health Risk Predictor & Symptom Triage (scikit-learn)
- **Diabetes Mellitus Risk Screener**: Predicts probability from glucose, BMI, blood pressure, family history, and symptoms calibrated to ICMR Indian standards.
- **Cardiovascular Disease Screener**: Assesses resting BP, serum cholesterol, chest pain, and heart rate for coronary artery risk.
- **Anemia & Hemoglobin Screener**: Evaluates hemoglobin against WHO thresholds and Anemia Mukt Bharat guidelines.
- **Rule-Based Multi-Symptom Triage**: Emergency red-flag detection (direct 108 ambulance referral) vs routine PHC visit vs Jan Aushadhi OTC advice.

### 6. Jan Aushadhi Generic Medicine Finder & Savings Calculator
- Pre-populated database with 30+ common essential drugs (Augmentin, Lipitor, Glycomet, Dolo 650, Telma 40, Azithral, Shelcal, Livogen, etc.).
- Compares branded MRP against PM Jan Aushadhi Kendra prices (up to **80–90% savings**).
- Interactive multi-drug prescription basket calculator displaying monthly and annual family savings.

### 7. Instant Emergency QR Medical Card
- Unique, encrypted QR code generated automatically for every patient.
- Scannable by first responders or paramedics when patient is unconscious (`/emergency/<uuid>/`).
- Publicly reveals critical lifesavers without password: **Blood Group**, **Drug Allergies (e.g., Penicillin)**, **Chronic Conditions**, and **1-Touch Call to Family & 108 Ambulance**.
- Printable wallet-sized ABDM-compliant smart health card.

### 8. Multilingual Support (i18n)
- 1-Click zero-latency switcher across **English**, **हिंदी (Hindi)**, and **ਪੰਜਾਬੀ (Punjabi)**.
- Context-aware UI labels and accessibility designed for rural citizens.

### 9. PHC, Jan Aushadhi & Hospital Locator
- Interactive OpenStreetMap (Leaflet.js) integration.
- Filters by facility type (PHC, CHC, District Civil Hospital, Jan Aushadhi Kendra, Blood Bank) and district.
- Direct dial buttons for facility contact numbers and emergency lines.

### 10. Public Health Surveillance & Analytics Dashboard
- Built with Chart.js:
  - Disease risk stratification (High, Moderate, Low).
  - Screening volume across diabetes, cardiac, and anemia conditions.
  - Consultation channel split (In-person OPD vs Village Teleconsultation).
  - Societal medicine savings delivered to low-income families.

---

## 🛠️ Technology Stack
- **Backend**: Django 6.1, Python 3.14
- **Database**: SQLite (Development) / PostgreSQL (Production ready)
- **Machine Learning**: `scikit-learn`, `numpy`, `pandas`, `joblib`
- **Video & Telemedicine**: WebRTC / Jitsi Meet External API
- **Maps**: Leaflet.js, OpenStreetMap
- **Data Visualization**: Chart.js
- **QR Code Generation**: `qrcode`, `Pillow`
- **Frontend / Styling**: HTML5, Tailwind CSS (CDN), FontAwesome 6

---

## ⚡ Quick Start & Running the Project

### 1. Prerequisites
Ensure Python 3.10+ is installed.

### 2. Verify / Install Dependencies
```bash
pip install django scikit-learn numpy pandas qrcode pillow reportlab
```

### 3. Apply Migrations & Train ML Models
```bash
python manage.py migrate
python -c "from ai_engine.ml_models import train_and_save_all_models; train_and_save_all_models()"
```

### 4. Seed Database with Realistic Data
```bash
python populate_sample_data.py
```

### 5. Run the System Tests
```bash
python test_system.py
```

### 6. Start the Development Server
```bash
python manage.py runserver 127.0.0.1:8000
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser.

---

## 🔑 Demo Login Accounts

| Role | Username | Password | Notes |
|---|---|---|---|
| **Health Administrator** | `admin` | `admin123` | Full analytics dashboard & Django admin |
| **Government Doctor** | `dr_sharma` | `doctor123` | Civil Hospital OPD queue & chamber controller |
| **Specialist Cardiologist** | `dr_kaur` | `doctor123` | Tele-consultation & heart screening |
| **Rural Patient** | `ramesh_kumar` | `patient123` | BPL & Ayushman Bharat Golden Card holder |
| **Urban Patient** | `gurpreet_singh` | `patient123` | Teleconsultation appointment & active token |
| **Jan Aushadhi Pharmacist**| `pharma_gupta` | `pharma123` | Kendra Store #2184 dispensing portal |

---

## 📂 Project Structure
```
django project/
├── accounts/          # User auth, Patient/Doctor/Pharmacist profiles, Emergency QR
├── ai_engine/         # scikit-learn ML models (Diabetes, Heart, Anemia, Triage)
├── analytics/         # Chart.js Public Health Surveillance & queue analytics
├── appointments/      # Slot booking, OPD token generator, Doctor Chamber Controller
├── core/              # Landing page, role dashboards, multilingual context processor
├── locator/           # Leaflet.js PHC, Hospital & Jan Aushadhi Kendra locator
├── medicines/         # Jan Aushadhi generic catalog & savings calculator
├── records/           # EHR: Prescriptions, lab reports upload, clinical vitals log
├── telemedicine/      # WebRTC video consultation room & live chat
├── swasthya_setu/     # Settings, URL routing, WSGI/ASGI configuration
├── templates/         # Clean, responsive Tailwind CSS templates
├── populate_sample_data.py # Database populator with 30+ drugs & healthcare centers
├── test_system.py     # End-to-end automated system test suite
└── manage.py
```

---

## 🏆 Academic & Capstone Value
This project fulfills all criteria of an **Enterprise-Scale Major Project**:
- Clean MVC/MVT modular architecture.
- Real-time state management (OPD token queue, video rooms, chat polling).
- Applied Machine Learning integrated into clinical web workflows.
- Public health impact aligned with national missions (ABDM, PM-JAY, PMBJP).
- End-to-end unit and integration test coverage.
