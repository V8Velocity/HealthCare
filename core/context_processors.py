from django.utils.translation import get_language
from django.conf import settings
from accounts.models import User

def language_context(request):
    current_lang = get_language() or 'en'
    
    # Common UI labels in English, Hindi, and Punjabi for instant zero-latency UI toggle
    translations = {
        'en': {
            'app_title': 'Swasthya Setu',
            'tagline': 'Bridging the Healthcare Divide for Every Indian',
            'home': 'Home',
            'appointments': 'Appointments',
            'records': 'Health Records (EHR)',
            'telemedicine': 'Tele-Consultation',
            'ai_checker': 'AI Health Screening',
            'generic_medicines': 'Jan Aushadhi Generic Finder',
            'locator': 'PHC & Hospital Locator',
            'analytics': 'Health Analytics',
            'login': 'Login',
            'register': 'Register',
            'logout': 'Logout',
            'emergency': 'Emergency Info',
            'book_now': 'Book OPD / Teleconsult',
            'check_risk': 'Check Health Risk',
            'find_medicine': 'Find Generic Drugs',
            'emergency_call': 'Emergency 108',
            'ayushman_badge': 'PM-JAY Empanelled',
        },
        'hi': {
            'app_title': 'स्वास्थ्य सेतु',
            'tagline': 'हर भारतीय के लिए सुलभ और किफायती डिजिटल स्वास्थ्य सेवा',
            'home': 'मुखपृष्ठ',
            'appointments': 'अपॉइंटमेंट और पर्ची',
            'records': 'डिजिटल स्वास्थ्य रिकॉर्ड',
            'telemedicine': 'वीडियो टेली-परामर्श',
            'ai_checker': 'एआई स्वास्थ्य जांच',
            'generic_medicines': 'जन औषधि जेनेरिक दवाएं',
            'locator': 'अस्पताल व केंद्र खोजें',
            'analytics': 'स्वास्थ्य विश्लेषण',
            'login': 'लॉग इन करें',
            'register': 'पंजीकरण करें',
            'logout': 'लॉग आउट',
            'emergency': 'आपातकालीन जानकारी',
            'book_now': 'अपॉइंटमेंट बुक करें',
            'check_risk': 'स्वास्थ्य जोखिम जांचें',
            'find_medicine': 'सस्ती दवा खोजें',
            'emergency_call': 'आपातकाल 108',
            'ayushman_badge': 'आयुष्मान भारत संबद्ध',
        },
        'pa': {
            'app_title': 'ਸਵਾਸਥ ਸੇਤੂ',
            'tagline': 'ਹਰ ਨਾਗਰਿਕ ਲਈ ਸੁਲਭ ਅਤੇ ਸਸਤੀ ਡਿਜੀਟਲ ਸਿਹਤ ਸੇਵਾ',
            'home': 'ਮੁੱਖ ਪੰਨਾ',
            'appointments': 'ਮੁਲਾਕਾਤ / ਟੋਕਨ',
            'records': 'ਡਿਜੀਟਲ ਸਿਹਤ ਰਿਕਾਰਡ',
            'telemedicine': 'ਵੀਡੀਓ ਟੈਲੀ-ਕੰਸਲਟੇਸ਼ਨ',
            'ai_checker': 'ਏਆਈ ਸਿਹਤ ਜਾਂਚ',
            'generic_medicines': 'ਜਨ ਔਸ਼ਧੀ ਜੈਨੇਰਿਕ ਦਵਾਈਆਂ',
            'locator': 'ਹਸਪਤਾਲ ਤੇ ਪੀ.ਐਚ.ਸੀ ਖੋਜੋ',
            'analytics': 'ਸਿਹਤ ਅੰਕੜੇ',
            'login': 'ਲਾਗ ਇਨ',
            'register': 'ਰਜਿਸਟਰੇਸ਼ਨ',
            'logout': 'ਲਾਗ ਆਊਟ',
            'emergency': 'ਐਮਰਜੈਂਸੀ ਜਾਣਕਾਰੀ',
            'book_now': 'ਮੁਲਾਕਾਤ ਬੁੱਕ ਕਰੋ',
            'check_risk': 'ਸਿਹਤ ਖ਼ਤਰਾ ਜਾਂਚੋ',
            'find_medicine': 'ਸਸਤੀਆਂ ਦਵਾਈਆਂ ਲੱਭੋ',
            'emergency_call': 'ਐਮਰਜੈਂਸੀ 108',
            'ayushman_badge': 'ਆਯੁਸ਼ਮਾਨ ਭਾਰਤ ਮਾਨਤਾ ਪ੍ਰਾਪਤ',
        }
    }
    
    selected_lang = 'en'
    if current_lang.startswith('hi'):
        selected_lang = 'hi'
    elif current_lang.startswith('pa'):
        selected_lang = 'pa'

    return {
        'current_language': selected_lang,
        't': translations.get(selected_lang, translations['en']),
        'available_languages': [
            {'code': 'en', 'name': 'English'},
            {'code': 'hi', 'name': 'हिंदी (Hindi)'},
            {'code': 'pa', 'name': 'ਪੰਜਾਬੀ (Punjabi)'},
        ],
        'GOOGLE_MAPS_API_KEY': getattr(settings, 'GOOGLE_MAPS_API_KEY', ''),
    }

