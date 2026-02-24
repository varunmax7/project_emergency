from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, make_response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from functools import wraps
import os
import sqlite3
import json
import csv
from io import StringIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///emergency.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Translation dictionaries
translations = {
    'en': {
        # General
        'app_name': 'AlertAI',
        'emergency_response_system': 'Emergency Response System',
        'welcome': 'Welcome',
        'dashboard': 'Dashboard',
        'login': 'Login',
        'logout': 'Logout',
        'register': 'Register',
        'profile': 'Profile',
        'settings': 'Settings',
        'save': 'Save',
        'cancel': 'Cancel',
        'submit': 'Submit',
        'back': 'Back',
        
        # Navigation
        'home': 'Home',
        'report_emergency': 'Report Emergency',
        'my_reports': 'My Reports',
        'help_requests': 'Help Requests',
        'leaderboard': 'Leaderboard',
        'admin_panel': 'Admin Panel',
        'live_map': 'Live Map',
        'analytics': 'Analytics',
        
        # Emergency Types
        'fire': 'Fire',
        'medical': 'Medical',
        'crime': 'Crime',
        'accident': 'Accident',
        'other': 'Other',
        
        # Status
        'reported': 'Reported',
        'approved': 'Approved',
        'dispatched': 'Dispatched',
        'resolved': 'Resolved',
        'pending': 'Pending',
        'verified': 'Verified',
        'available': 'Available',
        'busy': 'Busy',
        'offline': 'Offline',
        
        # Severity
        'critical': 'Critical',
        'high': 'High',
        'medium': 'Medium',
        'low': 'Low',
        
        # Forms
        'full_name': 'Full Name',
        'phone_number': 'Phone Number',
        'email_address': 'Email Address',
        'government_id': 'Government ID',
        'password': 'Password',
        'confirm_password': 'Confirm Password',
        'emergency_type': 'Emergency Type',
        'description': 'Description',
        'location': 'Location',
        
        # Messages
        'login_success': 'Login successful!',
        'login_error': 'Invalid email or password!',
        'register_success': 'Registration successful! Please wait for admin verification.',
        'register_error': 'Registration failed. Please try again.',
        'report_success': 'Emergency reported successfully! Help is on the way.',
        'report_error': 'Error reporting emergency. Please try again.',
        
        # Buttons
        'panic_button': '🚨 PANIC BUTTON',
        'track_responder': 'Track Responder',
        'accept_request': 'Accept Request',
        'decline_request': 'Decline Request',
        'mark_completed': 'Mark Completed',
        'update_status': 'Update Status',
        
        # Language names
        'english': 'English',
        'hindi': 'हिन्दी',
        'tamil': 'தமிழ்',
        'bengali': 'বাংলা',
        'telugu': 'తెలుగు',
        'marathi': 'मराठी',
        'gujarati': 'ગુજરાતી',
        
        # Language selection
        'select_language': 'Select Language',
        'language_updated': 'Language preference updated successfully!',
        'login_subtitle': 'Enter your credentials to continue',
        'email_placeholder': 'Enter your email',
        'password_placeholder': 'Enter your password',
        'no_account': 'New user?',
        'register_here': 'Register here',
        'register_subtitle': 'Create an account to access emergency services',
        'already_account': 'Already have an account?',
        'login_here': 'Login here',
        'select_role': 'Select Role',
        'citizen_role': 'Citizen',
        'responder_role': 'Responder',
        'helper_role': 'Helper',
        
        # Voice Report
        'voice_report': 'Voice Report',
        'voice_report_subtitle': 'Report emergency by speaking in your language',
        'start_recording': 'Start Recording',
        'stop_recording': 'Stop Recording',
        'click_start': 'Click start and state your emergency',
        'voice_not_supported': 'Voice recognition not supported in this browser.',
        'recording': 'Recording',
        'heard': 'Heard',
        'processing': 'Processing',
        'translated_text': 'Translated Text',
        'detected_emergency': 'Detected Emergency',
        'confirm_description': 'Confirm Description',
        'confirm_report': 'Confirm & Report',
        'record_again': 'Record Again',
        'supported_languages': 'Supported Languages',
        'processing_complete': 'Processing complete',
        'verify_first': 'Please verify your account first',
        'voice_report_note': 'Report using voice for faster response',
        'report_subtitle': 'Please provide details about the emergency',
        'getting_location': 'Getting your location',
        'select_type': 'Select type of emergency',
        'description_placeholder': 'Describe the emergency situation...',
        'reporting': 'REPORTING',
        'language_settings': 'Language Settings',
        'language_change_note': 'The interface will be updated to your selected language.',
        'incident_handled': 'Incidents Handled',
        'times_helped': 'Times Helped',
        'total_points': 'Total Points',
        'global_rank': 'Global Rank',
        'earned_badges': 'Earned Badges',
        'no_badges': 'No badges earned yet. Keep helping to earn recognition!',
        'download_certificate': 'Download Certificate',
        'recent_activity': 'Recent Activity',
        'contact_information': 'Contact Information',
        'new_report': 'New Report',
        'emergency': 'Emergency',
        'view_details': 'View',
        'live': 'LIVE',
        'report_guide': 'If you have an emergency, use the panic button or report form.',
        'emergency_report': 'Emergency Report',
        'type': 'Type',
        'reported_on': 'Reported on',
        'last_updated': 'Last updated',
        'coordinates': 'Coordinates',
        'see_responder_live': 'See responder location in real-time',
        'status_timeline': 'Status Timeline',
        'pending_approval': 'Pending approval',
        'responder_dispatched': 'Responder dispatched',
        'waiting_for_dispatch': 'Waiting for dispatch',
        'case_closed': 'Case closed',
        'in_progress': 'In progress',
        'back_to_reports': 'Back to My Reports',
        'sos_emergency': 'SOS Emergency',
        'sos_hold_instruction': 'Press and hold the button for 3 seconds to send emergency alert',
        'sos_press_instruction': 'Press and hold for 3 seconds',
        'whats_problem': "What's the problem?",
        'sos_quick_note': 'Select problem type to send immediate alert',
        'waiting_help': 'While waiting for help:',
        'stay_safe': "Stay where you are if it's safe",
        'keep_phone_charged': 'Keep your phone charged and nearby',
        'share_live_location': 'Share your live location with trusted contacts',
        'listen_sirens': 'Listen for emergency vehicle sirens',
        'move_lit_area': 'If possible, move to a well-lit area',
        'sos_history': 'SOS History',
        'no_sos_history': 'No SOS history recorded.',
        'sos_main_desc': 'Press for immediate help • Auto-detects your location',
        'detailed_report_desc': 'Detailed emergency report',
        'view_your_history': 'View your report history',
    },
    
    'hi': {
        'app_name': 'अलर्टएआई',
        'emergency_response_system': 'आपातकालीन प्रतिक्रिया प्रणाली',
        'welcome': 'स्वागत है',
        'dashboard': 'डैशबोर्ड',
        'login': 'लॉग इन',
        'logout': 'लॉग आउट',
        'register': 'पंजीकरण',
        'profile': 'प्रोफाइल',
        'settings': 'सेटिंग्स',
        'save': 'सहेजें',
        'cancel': 'रद्द करें',
        'submit': 'जमा करें',
        'back': 'वापस',
        'home': 'होम',
        'report_emergency': 'आपातकाल की सूचना दें',
        'my_reports': 'मेरी रिपोर्ट',
        'help_requests': 'सहायता अनुरोध',
        'leaderboard': 'लीडरबोर्ड',
        'admin_panel': 'एडमिन पैनल',
        'live_map': 'लाइव मानचित्र',
        'analytics': 'विश्लेषण',
        'fire': 'आग',
        'medical': 'चिकित्सा',
        'crime': 'अपराध',
        'accident': 'दुर्घटना',
        'other': 'अन्य',
        'reported': 'रिपोर्ट किया गया',
        'approved': 'स्वीकृत',
        'dispatched': 'भेजा गया',
        'resolved': 'हल किया गया',
        'pending': 'लंबित',
        'verified': 'सत्यापित',
        'available': 'उपलब्ध',
        'busy': 'व्यस्त',
        'offline': 'ऑफलाइन',
        'critical': 'गंभीर',
        'high': 'उच्च',
        'medium': 'मध्यम',
        'low': 'निम्न',
        'full_name': 'पूरा नाम',
        'phone_number': 'फोन नंबर',
        'email_address': 'ईमेल पता',
        'government_id': 'सरकारी आईडी',
        'password': 'पासवर्ड',
        'confirm_password': 'पासवर्ड की पुष्टि करें',
        'emergency_type': 'आपातकाल का प्रकार',
        'description': 'विवरण',
        'location': 'स्थान',
        'login_success': 'लॉगिन सफल!',
        'login_error': 'गलत ईमेल या पासवर्ड!',
        'register_success': 'पंजीकरण सफल! कृपया एडमिन सत्यापन की प्रतीक्षा करें।',
        'register_error': 'पंजीकरण विफल। कृपया पुनः प्रयास करें।',
        'report_success': 'आपातकाल सफलतापूर्वक रिपोर्ट किया गया! मदद आ रही है।',
        'report_error': 'रिपोर्ट करने में त्रुटि। कृपया पुनः प्रयास करें।',
        'panic_button': '🚨 आपात बटन',
        'track_responder': 'रिस्पॉन्डर को ट्रैक करें',
        'accept_request': 'अनुरोध स्वीकार करें',
        'decline_request': 'अनुरोध अस्वीकार करें',
        'mark_completed': 'पूर्ण चिह्नित करें',
        'update_status': 'स्थिति अपडेट करें',
        'select_language': 'भाषा चुनें',
        'language_updated': 'भाषा प्राथमिकता सफलतापूर्वक अपडेट की गई!',
        'login_subtitle': 'जारी रखने के लिए अपनी साख दर्ज करें',
        'email_placeholder': 'अपना ईमेल दर्ज करें',
        'password_placeholder': 'अपना पासवर्ड दर्ज करें',
        'no_account': 'नया उपयोगकर्ता?',
        'register_here': 'यहाँ पंजीकरण करें',
        'register_subtitle': 'आपातकालीन सेवाओं तक पहुँचने के लिए एक खाता बनाएँ',
        'already_account': 'क्या आपके पास पहले से एक खाता है?',
        'login_here': 'यहाँ लॉगिन करें',
        'select_role': 'भूमिका चुनें',
        'citizen_role': 'नागरिक',
        'responder_role': 'रिस्पॉन्डर',
        'helper_role': 'सहायक',
        'report_subtitle': 'कृपया आपातकाल के बारे में विवरण प्रदान करें',
        'getting_location': 'आपका स्थान प्राप्त किया जा रहा है',
        'select_type': 'आपातकाल का प्रकार चुनें',
        'description_placeholder': 'आपातकालीन स्थिति का वर्णन करें...',
        'reporting': 'रिपोर्ट कर रहा है',
        'language_settings': 'भाषा सेटिंग्स',
        'language_change_note': 'इंटरफ़ेस आपकी चयनित भाषा में अपडेट किया जाएगा।',
        'incident_handled': 'संभाली गई घटनाएँ',
        'times_helped': 'मदद की गई संख्या',
        'total_points': 'कुल अंक',
        'global_rank': 'ग्लोबल रैंक',
        'earned_badges': 'अर्जित बैज',
        'no_badges': 'अभी तक कोई बैज नहीं मिला। पहचान पाने के लिए मदद करते रहें!',
        'download_certificate': 'प्रमाण पत्र डाउनलोड करें',
        'recent_activity': 'हाल की गतिविधि',
        'contact_information': 'संपर्क जानकारी',
        'voice_report': 'आवाज रिपोर्ट',
        'voice_report_subtitle': 'अपनी भाषा में बोलकर आपातकाल की रिपोर्ट करें',
        'start_recording': 'रिकॉर्डिंग शुरू करें',
        'stop_recording': 'रिकॉर्डिंग बंद करें',
        'click_start': 'स्टार्ट पर क्लिक करें और अपना आपातकाल बताएं',
        'voice_not_supported': 'इस ब्राउज़र में आवाज पहचान समर्थित नहीं है।',
        'recording': 'रिकॉर्डिंग हो रही है',
        'heard': 'सुना',
        'processing': 'प्रसंस्करण',
        'translated_text': 'अनुवादित पाठ',
        'detected_emergency': 'पहचाना गया आपातकाल',
        'confirm_description': 'विवरण की पुष्टि करें',
        'confirm_report': 'पुष्टि करें और रिपोर्ट करें',
        'record_again': 'फिर से रिकॉर्ड करें',
        'supported_languages': 'समर्थित भाषाएँ',
        'processing_complete': 'प्रसंस्करण पूरा हुआ',
        'verify_first': 'कृपया पहले अपना खाता सत्यापित करें',
        'voice_report_note': 'तेजी से प्रतिक्रिया के लिए आवाज का उपयोग करें',
        'sos_emergency': 'एसओएस आपातकाल',
        'sos_hold_instruction': 'आपातकालीन अलर्ट भेजने के लिए बटन को 3 सेकंड तक दबाकर रखें',
        'sos_press_instruction': '3 सेकंड तक दबाकर रखें',
        'whats_problem': "क्या समस्या है?",
        'sos_quick_note': 'तत्काल अलर्ट भेजने के लिए समस्या का प्रकार चुनें',
        'waiting_help': 'मदद के इंतजार के दौरान:',
        'stay_safe': 'यदि सुरक्षित हो तो वहीं रहें जहां आप हैं',
        'keep_phone_charged': 'अपना फोन चार्ज रखें और पास रखें',
        'share_live_location': 'विश्वसनीय संपर्कों के साथ अपना लाइव स्थान साझा करें',
        'listen_sirens': 'आपातकालीन वाहन के सायरन सुनें',
        'move_lit_area': 'यदि संभव हो, तो अच्छी रोशनी वाले क्षेत्र में जाएं',
        'sos_history': 'एसओएस इतिहास',
        'no_sos_history': 'कोई एसओएस इतिहास दर्ज नहीं है।',
        'sos_main_desc': 'तत्काल मदद के लिए दबाएं • आपके स्थान का स्वतः पता लगाता है',
        'detailed_report_desc': 'विस्तृत आपातकालीन रिपोर्ट',
        'view_your_history': 'अपना रिपोर्ट इतिहास देखें',
    },
    
    'ta': {
        'app_name': 'அலர்ட்ஏஐ',
        'emergency_response_system': 'அவசர பதிலீட்டு முறைமை',
        'welcome': 'வரவேற்கிறோம்',
        'dashboard': 'டாஷ்போர்டு',
        'login': 'உள்நுழைய',
        'logout': 'வெளியேறு',
        'register': 'பதிவு செய்க',
        'profile': 'சுயவிவரம்',
        'settings': 'அமைப்புகள்',
        'save': 'சேமி',
        'cancel': 'ரத்து செய்',
        'submit': 'சமர்ப்பி',
        'back': 'பின்',
        'fire': 'தீ',
        'medical': 'மருத்துவம்',
        'crime': 'குற்றம்',
        'accident': 'விபத்து',
        'reported': 'பதிவாகியது',
        'approved': 'அங்கீகரிக்கப்பட்டது',
        'dispatched': 'அனுப்பப்பட்டது',
        'resolved': 'தீர்க்கப்பட்டது',
        'panic_button': '🚨 அவசர பட்டன்',
        'track_responder': 'பதிலளிப்பவரை கண்காணி',
        'select_language': 'மொழியை தேர்ந்தெடுக்கவும்',
        'language_updated': 'மொழி விருப்பம் வெற்றிகரமாக புதுப்பிக்கப்பட்டது!',
    },
    
    'bn': {
        'app_name': 'অ্যালার্টএআই',
        'emergency_response_system': 'জরুরি প্রতিক্রিয়া ব্যবস্থা',
        'welcome': 'স্বাগতম',
        'dashboard': 'ড্যাশবোর্ড',
        'login': 'লগইন',
        'logout': 'লগআউট',
        'register': 'নিবন্ধন',
        'fire': 'আগুন',
        'medical': 'চিকিৎসা',
        'crime': 'অপরাধ',
        'accident': 'দুর্ঘটনা',
        'panic_button': '🚨 প্যানিক বাটন',
        'track_responder': 'প্রতিক্রিয়াকারীকে ট্র্যাক করুন',
    },
    
    'te': {
        'app_name': 'అలర్ట్ఏఐ',
        'emergency_response_system': 'అత్యవసర ప్రతిస్పందన వ్యవస్థ',
        'welcome': 'స్వాగతం',
        'dashboard': 'డాష్బోర్డ్',
        'fire': 'అగ్ని',
        'medical': 'వైద్య',
        'crime': 'నేరం',
        'accident': 'ప్రమాదం',
    },
    
    'mr': {
        'app_name': 'अलर्टएआय',
        'emergency_response_system': 'आपत्कालीन प्रतिसाद प्रणाली',
        'welcome': 'स्वागत आहे',
        'dashboard': 'डॅशबोर्ड',
        'fire': 'आग',
        'medical': 'वैद्यकीय',
        'crime': 'गुन्हा',
        'accident': 'अपघात',
    },
    
    'gu': {
        'app_name': 'એલર્ટએઆઈ',
        'emergency_response_system': 'કટોકટી પ્રતિભાવ સિસ્ટમ',
        'welcome': 'સ્વાગત છે',
        'dashboard': 'ડેશબોર્ડ',
        'fire': 'આગ',
        'medical': 'તબીબી',
        'crime': 'ગુનો',
        'accident': 'અકસ્માત',
    }
}

# Translation function
def t(key, lang='en'):
    """Translate a key to the specified language"""
    return translations.get(lang, translations['en']).get(key, translations['en'].get(key, key))

# Get user's language preference
def get_user_language():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.language:
            return user.language
    return session.get('language', 'en')

@app.context_processor
def utility_processor():
    def get_text(key):
        lang = get_user_language()
        return t(key, lang)
    
    return dict(t=get_text)

# Language selector route
@app.route('/language/<lang>')
def set_language(lang):
    if lang in ['en', 'hi', 'ta', 'bn', 'te', 'mr', 'gu']:
        session['language'] = lang
        
        # If user is logged in, save to database
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
            if user:
                user.language = lang
                db.session.commit()
        
        flash(t('language_updated', lang), 'success')
    
    # Redirect back to previous page
    return redirect(request.referrer or url_for('index'))

# Database Models
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    government_id = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    verification_status = db.Column(db.String(20), default='pending')  # pending, verified
    role = db.Column(db.String(20), default='citizen')  # citizen, responder, admin, helper
    
    # Language preference
    language = db.Column(db.String(10), default='en')  # en, hi, ta, bn, te, mr, gu
    
    # Location fields
    current_latitude = db.Column(db.Float, nullable=True)
    current_longitude = db.Column(db.Float, nullable=True)
    last_location_update = db.Column(db.DateTime, nullable=True)
    
    # Helper specific fields
    is_helping = db.Column(db.Boolean, default=False)  # Currently helping in an incident
    helping_incident_id = db.Column(db.Integer, db.ForeignKey('incidents.id'), nullable=True)
    helper_status = db.Column(db.String(20), default='available')  # available, helping, offline
    
    # Responder-specific fields
    responder_type = db.Column(db.String(50), nullable=True)  # ambulance, police, fire
    availability = db.Column(db.String(20), default='offline')  # available, busy, offline
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship for helping
    helping_incident = db.relationship('Incident', foreign_keys=[helping_incident_id])
    
    def __repr__(self):
        return f'<User {self.name} ({self.role})>'

class Incident(db.Model):
    __tablename__ = 'incidents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    incident_type = db.Column(db.String(50), nullable=False)  # Fire, Medical, Crime, Accident
    description = db.Column(db.Text, nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    location_address = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(50), default='reported')  # reported, approved, dispatched, resolved
    severity = db.Column(db.String(20), default='medium')  # Will be set by AI later
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', foreign_keys=[user_id], backref='incidents')
    
    def __repr__(self):
        return f'<Incident {self.id}: {self.incident_type}>'

class Assignment(db.Model):
    __tablename__ = 'assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey('incidents.id'), nullable=False)
    responder_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # admin
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='assigned')  # assigned, accepted, enroute, onscene, completed
    responded_at = db.Column(db.DateTime, nullable=True)
    arrived_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    incident = db.relationship('Incident', backref='assignments')
    responder = db.relationship('User', foreign_keys=[responder_id], backref='assigned_incidents')
    admin = db.relationship('User', foreign_keys=[assigned_by])
    
    def __repr__(self):
        return f'<Assignment {self.id}: Incident {self.incident_id} → Responder {self.responder_id}>'

class HelperAssignment(db.Model):
    __tablename__ = 'helper_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey('incidents.id'), nullable=False)
    helper_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # admin
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, declined, helping, completed
    responded_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    incident = db.relationship('Incident', backref='helper_assignments')
    helper = db.relationship('User', foreign_keys=[helper_id], backref='helper_tasks')
    admin = db.relationship('User', foreign_keys=[assigned_by])
    
    def __repr__(self):
        return f'<HelperAssignment {self.id}: Incident {self.incident_id} → Helper {self.helper_id}>'

class LeaderboardEntry(db.Model):
    __tablename__ = 'leaderboard'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    points = db.Column(db.Integer, default=0)
    incidents_handled = db.Column(db.Integer, default=0)  # For responders
    assists_completed = db.Column(db.Integer, default=0)   # For citizens
    response_time_avg = db.Column(db.Float, default=0.0)   # Average response time in minutes
    rank = db.Column(db.Integer, nullable=True)
    badges = db.Column(db.Text, default='[]')  # JSON array of badges
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='leaderboard_stats')
    
    def __repr__(self):
        return f'<Leaderboard {self.user.name}: {self.points} points>'

class Badge(db.Model):
    __tablename__ = 'badges'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(10), nullable=False)  # Emoji icon
    points_required = db.Column(db.Integer, nullable=True)  # For point-based badges
    incidents_required = db.Column(db.Integer, nullable=True)  # For incident-based badges
    assists_required = db.Column(db.Integer, nullable=True)  # For assist-based badges
    type = db.Column(db.String(20), nullable=False)  # responder, citizen, both
    
    def __repr__(self):
        return f'<Badge {self.name}>'

# Create tables
# Initialize badges (run this once)
def init_badges():
    badges = [
        # Responder badges
        {
            'name': 'First Response',
            'description': 'Responded to first incident',
            'icon': '🚑',
            'incidents_required': 1,
            'type': 'responder'
        },
        {
            'name': 'Speed Demon',
            'description': 'Average response time under 5 minutes',
            'icon': '⚡',
            'points_required': 100,
            'type': 'responder'
        },
        {
            'name': 'Lifesaver',
            'description': 'Handled 10 critical incidents',
            'icon': '🦸',
            'incidents_required': 10,
            'type': 'responder'
        },
        {
            'name': 'Veteran Responder',
            'description': 'Completed 50 incidents',
            'icon': '⭐',
            'incidents_required': 50,
            'type': 'responder'
        },
        
        # Citizen/Helper badges
        {
            'name': 'Good Samaritan',
            'description': 'First time helping',
            'icon': '🤝',
            'assists_required': 1,
            'type': 'citizen'
        },
        {
            'name': 'Community Hero',
            'description': 'Helped in 5 emergencies',
            'icon': '🦸',
            'assists_required': 5,
            'type': 'citizen'
        },
        {
            'name': 'Guardian Angel',
            'description': 'Helped in 20 emergencies',
            'icon': '👼',
            'assists_required': 20,
            'type': 'citizen'
        },
        {
            'name': 'Always Ready',
            'description': 'Accepted 10 help requests',
            'icon': '✅',
            'assists_required': 10,
            'type': 'citizen'
        },
        
        # Common badges
        {
            'name': 'Bronze Star',
            'description': 'Earned 100 points',
            'icon': '🥉',
            'points_required': 100,
            'type': 'both'
        },
        {
            'name': 'Silver Star',
            'description': 'Earned 500 points',
            'icon': '🥈',
            'points_required': 500,
            'type': 'both'
        },
        {
            'name': 'Gold Star',
            'description': 'Earned 1000 points',
            'icon': '🥇',
            'points_required': 1000,
            'type': 'both'
        },
        {
            'name': 'Platinum Hero',
            'description': 'Earned 5000 points',
            'icon': '💎',
            'points_required': 5000,
            'type': 'both'
        }
    ]
    
    for badge_data in badges:
        existing = Badge.query.filter_by(name=badge_data['name']).first()
        if not existing:
            badge = Badge(**badge_data)
            db.session.add(badge)
    
    db.session.commit()
    print("Badges initialized!")

# Calculate points for responder
def calculate_responder_points(incident):
    base_points = {
        'critical': 100,
        'high': 75,
        'medium': 50,
        'low': 25
    }
    
    points = base_points.get(incident.severity, 50)
    
    # Bonus for quick response (if we have response time data)
    # This will be enhanced later
    
    return points

# Calculate points for helper
def calculate_helper_points(incident):
    base_points = {
        'critical': 50,
        'high': 40,
        'medium': 30,
        'low': 20
    }
    
    return base_points.get(incident.severity, 25)

# Update leaderboard after incident completion
def update_leaderboard(incident_id):
    incident = Incident.query.get(incident_id)
    
    if not incident or incident.status != 'resolved':
        return
    
    # Update responders
    for assignment in incident.assignments:
        if assignment.status == 'completed':
            responder = assignment.responder
            points = calculate_responder_points(incident)
            
            # Get or create leaderboard entry
            entry = LeaderboardEntry.query.filter_by(user_id=responder.id).first()
            if not entry:
                entry = LeaderboardEntry(user_id=responder.id)
                db.session.add(entry)
            
            entry.points += points
            entry.incidents_handled += 1
            entry.last_updated = datetime.utcnow()
            
            # Update badges for responder
            update_user_badges(responder.id)
    
    # Update helpers
    for helper_assignment in incident.helper_assignments:
        if helper_assignment.status == 'completed':
            helper = helper_assignment.helper
            points = calculate_helper_points(incident)
            
            entry = LeaderboardEntry.query.filter_by(user_id=helper.id).first()
            if not entry:
                entry = LeaderboardEntry(user_id=helper.id)
                db.session.add(entry)
            
            entry.points += points
            entry.assists_completed += 1
            entry.last_updated = datetime.utcnow()
            
            # Update badges for helper
            update_user_badges(helper.id)
    
    db.session.commit()
    # Update rankings after points update
    update_rankings()

# Update user badges based on achievements
def update_user_badges(user_id):
    user = User.query.get(user_id)
    entry = LeaderboardEntry.query.filter_by(user_id=user_id).first()
    
    if not entry:
        return
    
    # Get all badges for user type
    if user.role == 'responder':
        badges = Badge.query.filter(
            (Badge.type == 'responder') | (Badge.type == 'both')
        ).all()
    else:
        badges = Badge.query.filter(
            (Badge.type == 'citizen') | (Badge.type == 'both')
        ).all()
    
    earned_badges = []
    
    for badge in badges:
        earned = False
        
        if badge.points_required and entry.points >= badge.points_required:
            earned = True
        elif badge.incidents_required and entry.incidents_handled >= badge.incidents_required:
            earned = True
        elif badge.assists_required and entry.assists_completed >= badge.assists_required:
            earned = True
        
        if earned:
            earned_badges.append({
                'id': badge.id,
                'name': badge.name,
                'icon': badge.icon,
                'description': badge.description
            })
    
    # Store badges as JSON
    entry.badges = json.dumps(earned_badges)
    db.session.commit()

# Recalculate rankings
def update_rankings():
    # Update responder rankings
    responders = LeaderboardEntry.query.join(User).filter(User.role == 'responder').order_by(LeaderboardEntry.points.desc()).all()
    for idx, entry in enumerate(responders, 1):
        entry.rank = idx
    
    # Update citizen rankings
    citizens = LeaderboardEntry.query.join(User).filter(User.role == 'citizen').order_by(LeaderboardEntry.points.desc()).all()
    for idx, entry in enumerate(citizens, 1):
        # Citizens can have rankings too
        entry.rank = idx
    
    db.session.commit()

with app.app_context():
    db.create_all()
    init_badges()
    print("Database tables created/updated and badges initialized")

# AI-Based Incident Classification (Rule-based)
def classify_incident_severity(incident_type, description=None):
    """
    Rule-based AI engine to classify incident severity
    Returns: critical, high, medium, or low
    """
    # Convert to lowercase for matching
    incident_type = incident_type.lower() if incident_type else ""
    description = description.lower() if description else ""
    
    # Critical severity rules
    critical_keywords = ['fire', 'explosion', 'blast', 'building collapse', 'gas leak']
    if incident_type == 'fire' or any(keyword in description for keyword in critical_keywords):
        return 'critical'
    
    # High severity rules
    high_types = ['medical', 'crime']
    high_keywords = ['heart attack', 'stroke', 'shooting', 'stabbing', 'unconscious', 
                     'not breathing', 'severe bleeding', 'gun', 'weapon', 'assault']
    
    if incident_type in high_types or any(keyword in description for keyword in high_keywords):
        return 'high'
    
    # Medium severity rules
    medium_types = ['accident']
    medium_keywords = ['car crash', 'vehicle accident', 'fender bender', 'minor injury',
                       'theft', 'robbery', 'break in']
    
    if incident_type in medium_types or any(keyword in description for keyword in medium_keywords):
        return 'medium'
    
    # Default to low for everything else
    return 'low'

# Add admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'error')
            return redirect(url_for('login'))
        
        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            flash('Access denied. Admin only.', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

# Admin Dashboard
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    # Get statistics
    total_users = User.query.count()
    pending_users = User.query.filter_by(verification_status='pending', role='citizen').count()
    verified_users = User.query.filter_by(verification_status='verified', role='citizen').count()
    total_responders = User.query.filter_by(role='responder').count()
    
    # Get recent pending users
    recent_pending = User.query.filter_by(verification_status='pending', role='citizen')\
                               .order_by(User.created_at.desc())\
                               .limit(5)\
                               .all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         pending_users=pending_users,
                         verified_users=verified_users,
                         total_responders=total_responders,
                         recent_pending=recent_pending)

# Pending Registrations
@app.route('/admin/pending-users')
@admin_required
def pending_users():
    pending = User.query.filter_by(verification_status='pending', role='citizen')\
                       .order_by(User.created_at.desc())\
                       .all()
    return render_template('admin/pending_users.html', users=pending)

# All Users
@app.route('/admin/all-users')
@admin_required
def all_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/all_users.html', users=users)

# Approve User
@app.route('/admin/approve-user/<int:user_id>')
@admin_required
def approve_user(user_id):
    user = User.query.get_or_404(user_id)
    user.verification_status = 'verified'
    db.session.commit()
    flash(f'User {user.name} has been verified successfully!', 'success')
    return redirect(url_for('pending_users'))

# Reject User
@app.route('/admin/reject-user/<int:user_id>')
@admin_required
def reject_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f'User registration rejected and removed.', 'success')
    return redirect(url_for('pending_users'))

# Admin: View all incidents
@app.route('/admin/incidents')
@admin_required
def admin_incidents():
    # Get filter from query string
    severity_filter = request.args.get('severity', 'all')
    status_filter = request.args.get('status', 'all')
    
    # Base query
    query = Incident.query.order_by(Incident.created_at.desc())
    
    # Apply filters
    if severity_filter != 'all':
        query = query.filter_by(severity=severity_filter)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    incidents = query.all()
    
    # Get counts for dashboard
    total_incidents = Incident.query.count()
    critical_count = Incident.query.filter_by(severity='critical').count()
    high_count = Incident.query.filter_by(severity='high').count()
    medium_count = Incident.query.filter_by(severity='medium').count()
    low_count = Incident.query.filter_by(severity='low').count()
    
    return render_template('admin/incidents.html',
                         incidents=incidents,
                         total_incidents=total_incidents,
                         critical_count=critical_count,
                         high_count=high_count,
                         medium_count=medium_count,
                         low_count=low_count,
                         current_severity=severity_filter,
                         current_status=status_filter)

# Admin: View single incident
@app.route('/admin/incident/<int:incident_id>')
@admin_required
def admin_view_incident(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    user = User.query.get(incident.user_id)
    return render_template('admin/view_incident.html', incident=incident, user=user)

# Admin: Update incident status
@app.route('/admin/incident/<int:incident_id>/update', methods=['POST'])
@admin_required
def admin_update_incident(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    new_status = request.form.get('status')
    
    if new_status in ['reported', 'approved', 'dispatched', 'resolved']:
        incident.status = new_status
        db.session.commit()
        flash(f'Incident #{incident_id} status updated to {new_status}', 'success')
    
    return redirect(url_for('admin_view_incident', incident_id=incident_id))

# Admin: Approve Incident
@app.route('/admin/incident/<int:incident_id>/approve', methods=['POST'])
@admin_required
def approve_incident(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    
    if incident.status != 'reported':
        flash('Incident already approved or resolved.', 'error')
        return redirect(url_for('admin_view_incident', incident_id=incident_id))
    
    incident.status = 'approved'
    db.session.commit()
    
    flash(f'Incident #{incident_id} approved. Now you can assign responders.', 'success')
    return redirect(url_for('assign_responders', incident_id=incident_id))

# Admin: Assign Responders Page
@app.route('/admin/incident/<int:incident_id>/assign', methods=['GET', 'POST'])
@admin_required
def assign_responders(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    
    if request.method == 'POST':
        responder_ids = request.form.getlist('responders')
        
        if not responder_ids:
            flash('Please select at least one responder.', 'error')
            return redirect(url_for('assign_responders', incident_id=incident_id))
        
        # Assign each selected responder
        for responder_id in responder_ids:
            # Check if already assigned
            existing = Assignment.query.filter_by(
                incident_id=incident_id, 
                responder_id=responder_id
            ).first()
            
            if not existing:
                assignment = Assignment(
                    incident_id=incident_id,
                    responder_id=responder_id,
                    assigned_by=session['user_id'],
                    status='assigned'
                )
                db.session.add(assignment)
                
                # Update responder availability
                responder = User.query.get(responder_id)
                if responder.availability == 'available':
                    responder.availability = 'busy'
        
        # Update incident status
        incident.status = 'dispatched'
        db.session.commit()
        
        flash(f'{len(responder_ids)} responder(s) assigned to incident #{incident_id}', 'success')
        return redirect(url_for('admin_view_incident', incident_id=incident_id))
    
    # GET request - show assignment page
    # Get available responders based on incident type
    if incident.incident_type == 'Fire':
        responders = User.query.filter_by(
            role='responder', 
            responder_type='fire',
            availability='available'
        ).all()
    elif incident.incident_type == 'Medical':
        responders = User.query.filter_by(
            role='responder', 
            responder_type='ambulance',
            availability='available'
        ).all()
    elif incident.incident_type == 'Crime':
        responders = User.query.filter_by(
            role='responder', 
            responder_type='police',
            availability='available'
        ).all()
    else:  # Accident or Other - show all available
        responders = User.query.filter_by(
            role='responder',
            availability='available'
        ).all()
    
    # Get already assigned responders
    assigned = Assignment.query.filter_by(incident_id=incident_id).all()
    assigned_ids = [a.responder_id for a in assigned]
    
    return render_template('admin/assign_responders.html',
                         incident=incident,
                         responders=responders,
                         assigned_ids=assigned_ids)

# Admin: View all assignments
@app.route('/admin/assignments')
@admin_required
def all_assignments():
    assignments = Assignment.query.order_by(Assignment.assigned_at.desc()).all()
    return render_template('admin/assignments.html', assignments=assignments)

# Admin: Create Responder
@app.route('/admin/create-responder', methods=['GET', 'POST'])
@admin_required
def create_responder():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        government_id = request.form.get('government_id')
        responder_type = request.form.get('responder_type')
        password = request.form.get('password')
        
        # Check if user already exists
        existing_user = User.query.filter(
            (User.phone == phone) | (User.email == email) | (User.government_id == government_id)
        ).first()
        
        if existing_user:
            flash('User with this phone, email, or government ID already exists!', 'error')
            return redirect(url_for('create_responder'))
        
        # Create new responder
        new_responder = User(
            name=name,
            phone=phone,
            email=email,
            government_id=government_id,
            password=password,  # TODO: Add password hashing
            role='responder',
            responder_type=responder_type,
            verification_status='verified',  # Responders are auto-verified
            availability='offline'
        )
        
        try:
            db.session.add(new_responder)
            db.session.commit()
            flash(f'Responder {name} created successfully!', 'success')
            return redirect(url_for('manage_responders'))
        except Exception as e:
            db.session.rollback()
            flash('Error creating responder. Please try again.', 'error')
            return redirect(url_for('create_responder'))
    
    return render_template('admin/create_responder.html')

# Admin: Manage Responders
@app.route('/admin/responders')
@admin_required
def manage_responders():
    responders = User.query.filter_by(role='responder').order_by(User.created_at.desc()).all()
    
    # Get counts
    total_responders = len(responders)
    available_responders = sum(1 for r in responders if r.availability == 'available')
    busy_responders = sum(1 for r in responders if r.availability == 'busy')
    offline_responders = sum(1 for r in responders if r.availability == 'offline')
    
    # Group by type
    ambulance_count = sum(1 for r in responders if r.responder_type == 'ambulance')
    police_count = sum(1 for r in responders if r.responder_type == 'police')
    fire_count = sum(1 for r in responders if r.responder_type == 'fire')
    
    return render_template('admin/responders.html',
                         responders=responders,
                         total_responders=total_responders,
                         available_responders=available_responders,
                         busy_responders=busy_responders,
                         offline_responders=offline_responders,
                         ambulance_count=ambulance_count,
                         police_count=police_count,
                         fire_count=fire_count)

# Admin: Edit Responder
@app.route('/admin/responder/<int:responder_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_responder(responder_id):
    responder = User.query.get_or_404(responder_id)
    
    if responder.role != 'responder':
        flash('User is not a responder.', 'error')
        return redirect(url_for('manage_responders'))
    
    if request.method == 'POST':
        responder.name = request.form.get('name')
        responder.phone = request.form.get('phone')
        responder.email = request.form.get('email')
        responder.responder_type = request.form.get('responder_type')
        responder.availability = request.form.get('availability')
        
        try:
            db.session.commit()
            flash('Responder updated successfully!', 'success')
            return redirect(url_for('manage_responders'))
        except Exception as e:
            db.session.rollback()
            flash('Error updating responder.', 'error')
    
    return render_template('admin/edit_responder.html', responder=responder)

# Admin: Delete Responder
@app.route('/admin/responder/<int:responder_id>/delete')
@admin_required
def delete_responder(responder_id):
    responder = User.query.get_or_404(responder_id)
    
    if responder.role != 'responder':
        flash('User is not a responder.', 'error')
        return redirect(url_for('manage_responders'))
    
    try:
        db.session.delete(responder)
        db.session.commit()
        flash('Responder deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error deleting responder.', 'error')
    
    return redirect(url_for('manage_responders'))

# Responder Dashboard
@app.route('/responder/dashboard')
def responder_dashboard():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        flash('Access denied. Responder only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get assigned incidents (active)
    assigned_incidents = Assignment.query.filter_by(
        responder_id=user.id
    ).filter(
        Assignment.status.in_(['assigned', 'accepted', 'enroute', 'onscene'])
    ).all()
    
    # Get available incidents (for demo)
    available_incidents = Incident.query.filter_by(status='approved').order_by(
        Incident.created_at.desc()
    ).limit(5).all()
    
    return render_template('responder/dashboard.html',
                         user=user,
                         assigned_incidents=assigned_incidents,
                         available_incidents=available_incidents)

# Responder: Update Availability
@app.route('/responder/availability', methods=['POST'])
def update_availability():
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        return {'error': 'Access denied'}, 403
    
    data = request.get_json()
    availability = data.get('availability')
    if availability in ['available', 'busy', 'offline']:
        user.availability = availability
        db.session.commit()
        return {'success': True, 'availability': availability}
    
    return {'error': 'Invalid status'}, 400

# Responder: Update Location
@app.route('/responder/location', methods=['POST'])
def update_location():
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        return {'error': 'Access denied'}, 403
    
    data = request.get_json()
    user.current_latitude = data.get('latitude')
    user.current_longitude = data.get('longitude')
    user.last_location_update = datetime.utcnow()
    db.session.commit()
    
    return {'success': True}

# Responder: View Incident
@app.route('/responder/incident/<int:incident_id>')
def responder_view_incident(incident_id):
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    incident = Incident.query.get_or_404(incident_id)
    
    return render_template('responder/view_incident.html', incident=incident, user=user)

# Responder: View My Assignments
@app.route('/responder/assignments')
def responder_assignments():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get active assignments
    active_assignments = Assignment.query.filter_by(
        responder_id=user.id
    ).filter(
        Assignment.status.in_(['assigned', 'accepted', 'enroute', 'onscene'])
    ).order_by(Assignment.assigned_at.desc()).all()
    
    # Get completed assignments
    completed_assignments = Assignment.query.filter_by(
        responder_id=user.id,
        status='completed'
    ).order_by(Assignment.completed_at.desc()).limit(10).all()
    
    return render_template('responder/assignments.html',
                         active=active_assignments,
                         completed=completed_assignments)

# Responder: Update assignment status
@app.route('/responder/assignment/<int:assignment_id>/update', methods=['POST'])
def update_assignment_status(assignment_id):
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        return {'error': 'Access denied'}, 403
    
    assignment = Assignment.query.get_or_404(assignment_id)
    
    if assignment.responder_id != user.id:
        return {'error': 'Not your assignment'}, 403
    
    data = request.get_json()
    status = data.get('status')
    valid_statuses = ['accepted', 'enroute', 'onscene', 'completed']
    
    if status not in valid_statuses:
        return {'error': 'Invalid status'}, 400
    
    # Update status and timestamps
    assignment.status = status
    
    if status == 'accepted':
        assignment.responded_at = datetime.utcnow()
    elif status == 'onscene':
        assignment.arrived_at = datetime.utcnow()
    elif status == 'completed':
        assignment.completed_at = datetime.utcnow()
        # Make responder available again
        user.availability = 'available'
        
        # Check if all assignments for this incident are completed
        incident = assignment.incident
        all_completed = all(a.status == 'completed' for a in incident.assignments)
        if all_completed:
            incident.status = 'resolved'
            db.session.commit()
            update_leaderboard(incident.id)
    
    db.session.commit()
    
    return {'success': True, 'status': status}

# Responder: Get incident details with assignment
@app.route('/responder/incident/<int:incident_id>/detail')
def responder_incident_detail(incident_id):
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'responder':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    incident = Incident.query.get_or_404(incident_id)
    assignment = Assignment.query.filter_by(
        incident_id=incident_id,
        responder_id=user.id
    ).first()
    
    if not assignment:
        flash('You are not assigned to this incident.', 'error')
        return redirect(url_for('responder_dashboard'))
    
    # Get all responders assigned to this incident
    all_assignments = Assignment.query.filter_by(incident_id=incident_id).all()
    
    return render_template('responder/incident_detail.html',
                         incident=incident,
                         assignment=assignment,
                         all_assignments=all_assignments)

# Helper function to calculate distance between two coordinates (in km)
def calculate_distance(lat1, lon1, lat2, lon2):
    from math import radians, sin, cos, sqrt, atan2
    
    # Approximate radius of Earth in km
    R = 6371.0
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    
    a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    
    distance = R * c
    return distance

# Admin: Find nearby helpers for an incident
@app.route('/admin/incident/<int:incident_id>/find-helpers')
@admin_required
def find_helpers(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    
    if not incident.latitude or not incident.longitude:
        flash('Incident has no location coordinates.', 'error')
        return redirect(url_for('admin_view_incident', incident_id=incident_id))
    
    # Find verified citizens who are available and have location
    potential_helpers = User.query.filter_by(
        role='citizen',
        verification_status='verified',
        helper_status='available'
    ).filter(
        User.current_latitude.isnot(None),
        User.current_longitude.isnot(None)
    ).all()
    
    # Calculate distance for each potential helper
    helpers_with_distance = []
    for helper in potential_helpers:
        distance = calculate_distance(
            incident.latitude, incident.longitude,
            helper.current_latitude, helper.current_longitude
        )
        # Only include helpers within 5km
        if distance <= 5.0:
            helpers_with_distance.append({
                'id': helper.id,
                'name': helper.name,
                'phone': helper.phone,
                'distance': round(distance, 2),
                'last_seen': helper.last_location_update
            })
    
    # Sort by distance
    helpers_with_distance.sort(key=lambda x: x['distance'])
    
    # Get already assigned helpers
    assigned = HelperAssignment.query.filter_by(
        incident_id=incident_id
    ).filter(HelperAssignment.status.in_(['pending', 'accepted', 'helping'])).all()
    assigned_ids = [a.helper_id for a in assigned]
    
    return render_template('admin/find_helpers.html',
                         incident=incident,
                         helpers=helpers_with_distance,
                         assigned_ids=assigned_ids)

# Admin: Assign helpers to incident
@app.route('/admin/incident/<int:incident_id>/assign-helpers', methods=['POST'])
@admin_required
def assign_helpers(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    helper_ids = request.form.getlist('helpers')
    
    if not helper_ids:
        flash('Please select at least one helper.', 'error')
        return redirect(url_for('find_helpers', incident_id=incident_id))
    
    assigned_count = 0
    for helper_id in helper_ids:
        # Check if already assigned
        existing = HelperAssignment.query.filter_by(
            incident_id=incident_id,
            helper_id=helper_id
        ).first()
        
        if not existing:
            assignment = HelperAssignment(
                incident_id=incident_id,
                helper_id=helper_id,
                assigned_by=session['user_id'],
                status='pending'
            )
            db.session.add(assignment)
            
            # Update helper status
            helper = User.query.get(helper_id)
            helper.helper_status = 'helping'
            assigned_count += 1
    
    if assigned_count > 0:
        db.session.commit()
        flash(f'{assigned_count} helper(s) notified. They need to accept the request.', 'success')
    
    return redirect(url_for('admin_view_incident', incident_id=incident_id))

# Helper: View my assignments
@app.route('/helper/assignments')
def helper_assignments():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.role != 'citizen' or user.verification_status != 'verified':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get pending requests
    pending = HelperAssignment.query.filter_by(
        helper_id=user.id,
        status='pending'
    ).order_by(HelperAssignment.assigned_at.desc()).all()
    
    # Get active helping tasks
    active = HelperAssignment.query.filter_by(
        helper_id=user.id,
        status='helping'
    ).order_by(HelperAssignment.assigned_at.desc()).all()
    
    # Get completed tasks
    completed = HelperAssignment.query.filter_by(
        helper_id=user.id,
        status='completed'
    ).order_by(HelperAssignment.completed_at.desc()).limit(10).all()
    
    return render_template('helper/assignments.html',
                         pending=pending,
                         active=active,
                         completed=completed)

# Helper: Accept/Decline request
@app.route('/helper/assignment/<int:assignment_id>/respond', methods=['POST'])
def respond_to_help_request(assignment_id):
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    assignment = HelperAssignment.query.get_or_404(assignment_id)
    
    if assignment.helper_id != user.id:
        return {'error': 'Not your assignment'}, 403
    
    data = request.get_json()
    action = data.get('action')  # 'accept' or 'decline'
    
    if action == 'accept':
        assignment.status = 'accepted'
        assignment.responded_at = datetime.utcnow()
        
        # Update user's helping status
        user.helper_status = 'helping'
        user.is_helping = True
        user.helping_incident_id = assignment.incident_id
        
        flash('You have accepted the help request. Please proceed to the location.', 'success')
        
    elif action == 'decline':
        assignment.status = 'declined'
        user.helper_status = 'available'
        
        flash('You have declined the help request.', 'info')
    
    db.session.commit()
    
    return {'success': True}

# Helper: Update location while helping
@app.route('/helper/update-location', methods=['POST'])
def update_helper_location():
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    data = request.get_json()
    
    user.current_latitude = data.get('latitude')
    user.current_longitude = data.get('longitude')
    user.last_location_update = datetime.utcnow()
    
    db.session.commit()
    
    return {'success': True}

# Helper: Mark help as completed
@app.route('/helper/assignment/<int:assignment_id>/complete', methods=['POST'])
def complete_help(assignment_id):
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    assignment = HelperAssignment.query.get_or_404(assignment_id)
    
    if assignment.helper_id != user.id:
        return {'error': 'Not your assignment'}, 403
    
    assignment.status = 'completed'
    assignment.completed_at = datetime.utcnow()
    
    # Reset user's helping status
    user.helper_status = 'available'
    user.is_helping = False
    user.helping_incident_id = None
    
    # Check if all helpers for this incident are completed
    incident = assignment.incident
    all_helpers_completed = all(
        a.status == 'completed' for a in incident.helper_assignments
    )
    
    # If no responders assigned and all helpers done, mark incident as resolved
    if not incident.assignments and all_helpers_completed:
        incident.status = 'resolved'
        db.session.commit()
        update_leaderboard(incident.id)
    
    db.session.commit()
    
    flash('Thank you for helping! You have been marked as available again.', 'success')
    
    return {'success': True}

# Helper: View incident details
@app.route('/helper/incident/<int:incident_id>')
def helper_view_incident(incident_id):
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    incident = Incident.query.get_or_404(incident_id)
    
    # Check if user is assigned to this incident
    assignment = HelperAssignment.query.filter_by(
        incident_id=incident_id,
        helper_id=user.id
    ).first()
    
    if not assignment:
        flash('You are not assigned to this incident.', 'error')
        return redirect(url_for('helper_assignments'))
    
    # Get other helpers
    other_helpers = HelperAssignment.query.filter_by(
        incident_id=incident_id
    ).filter(HelperAssignment.helper_id != user.id).all()
    
    return render_template('helper/incident_detail.html',
                         incident=incident,
                         assignment=assignment,
                         other_helpers=other_helpers)

# Helper: Update helping status (e.g., to 'helping')
@app.route('/helper/assignment/<int:assignment_id>/status', methods=['POST'])
def update_helper_assignment_status(assignment_id):
    if 'user_id' not in session:
        return {'error': 'Not logged in'}, 401
    
    user = User.query.get(session['user_id'])
    assignment = HelperAssignment.query.get_or_404(assignment_id)
    
    if assignment.helper_id != user.id:
        return {'error': 'Not your assignment'}, 403
    
    data = request.get_json()
    status = data.get('status')
    
    if status not in ['helping', 'accepted']:
        return {'error': 'Invalid status'}, 400
        
    assignment.status = status
    db.session.commit()
    
    return {'success': True}

# Emergency Report Page
@app.route('/report-emergency', methods=['GET', 'POST'])
def report_emergency():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    # Check if user is verified
    if user.verification_status != 'verified':
        flash('Your account must be verified to report emergencies.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        incident_type = request.form.get('incident_type')
        description = request.form.get('description')
        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        location_address = request.form.get('location_address')
        
        # Validate
        if not incident_type or not description:
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('report_emergency'))
            
        # AI CLASSIFICATION: Automatically determine severity
        severity = classify_incident_severity(incident_type, description)
        
        # Create new incident with AI-assigned severity
        new_incident = Incident(
            user_id=user.id,
            incident_type=incident_type,
            description=description,
            latitude=float(latitude) if latitude else None,
            longitude=float(longitude) if longitude else None,
            location_address=location_address,
            status='reported',
            severity=severity  # AI-assigned severity
        )
        
        try:
            db.session.add(new_incident)
            db.session.commit()
            
            # Flash message with severity info
            severity_icons = {
                'critical': '🔴 CRITICAL',
                'high': '🟠 HIGH',
                'medium': '🟡 MEDIUM',
                'low': '🟢 LOW'
            }
            flash(f'Emergency reported! AI classified as {severity_icons[severity]} priority.', 'success')
            
            return redirect(url_for('view_incident', incident_id=new_incident.id))
        except Exception as e:
            db.session.rollback()
            flash('Error reporting emergency. Please try again.', 'error')
            return redirect(url_for('report_emergency'))
    
    return render_template('report_emergency.html')

# View Single Incident
@app.route('/incident/<int:incident_id>')
def view_incident(incident_id):
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    incident = Incident.query.get_or_404(incident_id)
    
    # Check if user owns this incident or is admin
    user = User.query.get(session['user_id'])
    if incident.user_id != user.id and user.role != 'admin':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('view_incident.html', incident=incident)

# My Incidents List
@app.route('/my-incidents')
def my_incidents():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    incidents = Incident.query.filter_by(user_id=user.id).order_by(Incident.created_at.desc()).all()
    
    return render_template('my_incidents.html', incidents=incidents)



@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        government_id = request.form.get('government_id')
        password = request.form.get('password')
        
        # Check if user already exists
        existing_user = User.query.filter(
            (User.phone == phone) | (User.email == email) | (User.government_id == government_id)
        ).first()
        
        if existing_user:
            flash('User with this phone, email, or government ID already exists!', 'error')
            return redirect(url_for('register'))
        
        # Create new user (in production, hash the password!)
        new_user = User(
            name=name,
            phone=phone,
            email=email,
            government_id=government_id,
            password=password  # TODO: Add password hashing
        )
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please wait for admin verification.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('An error occurred. Please try again.', 'error')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email, password=password).first()
        
        if user:
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            session['verification_status'] = user.verification_status
            
            flash('Login successful!', 'success')
            
            # Redirect based on role
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!', 'error')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    # Redirect admin to admin dashboard
    if user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    
    # Get user's recent incidents
    recent_incidents = Incident.query.filter_by(user_id=user.id)\
                                    .order_by(Incident.created_at.desc())\
                                    .limit(3)\
                                    .all()
    
    # Regular user dashboard
    return render_template('dashboard.html', 
                         user={
                             'user_id': user.id,
                             'user_name': user.name,
                             'user_role': user.role,
                             'verification_status': user.verification_status
                         },
                         recent_incidents=recent_incidents)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

# Add this after db.create_all() in app.py
with app.app_context():
    # Create admin user if not exists
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        admin = User(
            name='Admin User',
            phone='9999999999',
            email='admin@alertai.com',
            government_id='ADMIN001',
            password='admin123',  # Change this in production!
            verification_status='verified',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created - Email: admin@alertai.com, Password: admin123")

# Leaderboard page
@app.route('/leaderboard')
def leaderboard():
    # Get filter from query string
    filter_type = request.args.get('type', 'responders')  # responders, citizens, monthly, yearly
    
    # Get top responders
    responders = LeaderboardEntry.query.join(User).filter(
        User.role == 'responder'
    ).order_by(LeaderboardEntry.points.desc()).limit(50).all()
    
    # Get top citizens/helpers
    citizens = LeaderboardEntry.query.join(User).filter(
        User.role == 'citizen'
    ).order_by(LeaderboardEntry.points.desc()).limit(50).all()
    
    # Get monthly top performers (simplified - last 30 days)
    from datetime import timedelta
    month_ago = datetime.utcnow() - timedelta(days=30)
    
    monthly_responders = LeaderboardEntry.query.join(User).filter(
        User.role == 'responder',
        LeaderboardEntry.last_updated >= month_ago
    ).order_by(LeaderboardEntry.points.desc()).limit(10).all()
    
    monthly_citizens = LeaderboardEntry.query.join(User).filter(
        User.role == 'citizen',
        LeaderboardEntry.last_updated >= month_ago
    ).order_by(LeaderboardEntry.points.desc()).limit(10).all()
    
    # Get current user's rank if logged in
    current_user_entry = None
    if 'user_id' in session:
        current_user_entry = LeaderboardEntry.query.filter_by(user_id=session['user_id']).first()
    
    return render_template('leaderboard.html',
                         responders=responders,
                         citizens=citizens,
                         monthly_responders=monthly_responders,
                         monthly_citizens=monthly_citizens,
                         current_user_entry=current_user_entry,
                         filter_type=filter_type)

# User profile with stats
@app.route('/profile/<int:user_id>')
def user_profile(user_id):
    user = User.query.get_or_404(user_id)
    # leaderboard_stats used as backref name in model
    leaderboard_entry = LeaderboardEntry.query.filter_by(user_id=user_id).first()
    
    # Get recent activities
    activities = []
    if user.role == 'responder':
        recent_assignments = Assignment.query.filter_by(
            responder_id=user_id,
            status='completed'
        ).order_by(Assignment.completed_at.desc()).limit(10).all()
        activities = recent_assignments
    else:
        recent_help = HelperAssignment.query.filter_by(
            helper_id=user_id,
            status='completed'
        ).order_by(HelperAssignment.completed_at.desc()).limit(10).all()
        activities = recent_help
        
    # We need to handle the JSON badges
    badges = []
    if leaderboard_entry and leaderboard_entry.badges:
        try:
            badges = json.loads(leaderboard_entry.badges)
        except:
            badges = []
    
    return render_template('profile.html',
                         user=user,
                         leaderboard=leaderboard_entry,
                         badges=badges,
                         activities=activities)

# API: Get leaderboard data
@app.route('/api/leaderboard')
def api_leaderboard():
    filter_type = request.args.get('type', 'responders')
    
    if filter_type == 'responders':
        data = LeaderboardEntry.query.join(User).filter(
            User.role == 'responder'
        ).order_by(LeaderboardEntry.points.desc()).limit(100).all()
    else:
        data = LeaderboardEntry.query.join(User).filter(
            User.role == 'citizen'
        ).order_by(LeaderboardEntry.points.desc()).limit(100).all()
    
    result = []
    for entry in data:
        badges_list = []
        if entry.badges:
            try:
                badges_list = json.loads(entry.badges)
            except:
                badges_list = []
                
        result.append({
            'rank': entry.rank,
            'name': entry.user.name,
            'points': entry.points,
            'incidents': entry.incidents_handled,
            'assists': entry.assists_completed,
            'badges': badges_list
        })
    
    return jsonify(result)
# Admin: Analytics Dashboard
@app.route('/admin/analytics')
@admin_required
def analytics_dashboard():
    # Get date range from query params
    days = request.args.get('days', 30, type=int)
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Overall statistics
    total_incidents = Incident.query.count()
    resolved_incidents = Incident.query.filter_by(status='resolved').count()
    active_incidents = Incident.query.filter(Incident.status.in_(['reported', 'approved', 'dispatched'])).count()
    
    # Incidents by type
    incidents_by_type = db.session.query(
        Incident.incident_type, 
        db.func.count(Incident.id)
    ).group_by(Incident.incident_type).all()
    
    # Incidents by severity
    incidents_by_severity = db.session.query(
        Incident.severity, 
        db.func.count(Incident.id)
    ).group_by(Incident.severity).all()
    
    # Incidents by status
    incidents_by_status = db.session.query(
        Incident.status, 
        db.func.count(Incident.id)
    ).group_by(Incident.status).all()
    
    # Daily incidents for trend chart
    daily_incidents = db.session.query(
        db.func.date(Incident.created_at).label('date'),
        db.func.count(Incident.id).label('count')
    ).filter(Incident.created_at >= start_date).group_by(
        db.func.date(Incident.created_at)
    ).order_by('date').all()
    
    # Response time analysis
    response_times = []
    for assignment in Assignment.query.filter(Assignment.responded_at.isnot(None)).all():
        if assignment.responded_at and assignment.assigned_at:
            response_time = (assignment.responded_at - assignment.assigned_at).total_seconds() / 60
            response_times.append(response_time)
    
    avg_response_time = sum(response_times) / len(response_times) if response_times else 0
    
    # Helper statistics
    total_helpers = HelperAssignment.query.count()
    active_helpers = HelperAssignment.query.filter_by(status='helping').count()
    completed_help = HelperAssignment.query.filter_by(status='completed').count()
    
    # Responder performance
    top_responders = db.session.query(
        User.name,
        User.responder_type,
        db.func.count(Assignment.id).label('assignments')
    ).join(Assignment, User.id == Assignment.responder_id
    ).filter(Assignment.status == 'completed'
    ).group_by(User.id
    ).order_by(db.func.count(Assignment.id).desc()
    ).limit(5).all()
    
    # Helper performance
    top_helpers = db.session.query(
        User.name,
        db.func.count(HelperAssignment.id).label('helps')
    ).join(HelperAssignment, User.id == HelperAssignment.helper_id
    ).filter(HelperAssignment.status == 'completed'
    ).group_by(User.id
    ).order_by(db.func.count(HelperAssignment.id).desc()
    ).limit(5).all()
    
    # Recent incidents for the table
    recent_incidents = Incident.query.order_by(Incident.created_at.desc()).limit(5).all()
    
    return render_template('admin/analytics.html',
                         total_incidents=total_incidents,
                         resolved_incidents=resolved_incidents,
                         active_incidents=active_incidents,
                         incidents_by_type=incidents_by_type,
                         incidents_by_severity=incidents_by_severity,
                         incidents_by_status=incidents_by_status,
                         daily_incidents=daily_incidents,
                         avg_response_time=round(avg_response_time, 2),
                         total_helpers=total_helpers,
                         active_helpers=active_helpers,
                         completed_help=completed_help,
                         top_responders=top_responders,
                         top_helpers=top_helpers,
                         recent_incidents=recent_incidents,
                         days=days)

# Export Incident Report (CSV)
@app.route('/admin/export/incidents')
@admin_required
def export_incidents():
    # Get date range
    start_date = request.args.get('start')
    end_date = request.args.get('end')
    
    query = Incident.query
    
    if start_date:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        query = query.filter(Incident.created_at >= start)
    
    if end_date:
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(Incident.created_at <= end)
    
    incidents = query.order_by(Incident.created_at.desc()).all()
    
    # Create CSV
    si = StringIO()
    cw = csv.writer(si)
    
    # Write headers
    cw.writerow(['Incident ID', 'Type', 'Severity', 'Status', 'Reported By', 
                 'Description', 'Location', 'Reported At', 'Resolved At'])
    
    # Write data
    for inc in incidents:
        reporter = User.query.get(inc.user_id)
        resolved_at = None
        if inc.status == 'resolved':
            # Find when it was resolved (last assignment completion)
            last_assignment = Assignment.query.filter_by(
                incident_id=inc.id, 
                status='completed'
            ).order_by(Assignment.completed_at.desc()).first()
            if last_assignment:
                resolved_at = last_assignment.completed_at.strftime('%Y-%m-%d %H:%M')
        
        cw.writerow([
            inc.id,
            inc.incident_type,
            inc.severity,
            inc.status,
            reporter.name if reporter else 'Unknown',
            inc.description,
            inc.location_address or f"{inc.latitude}, {inc.longitude}",
            inc.created_at.strftime('%Y-%m-%d %H:%M'),
            resolved_at or 'Not resolved'
        ])
    
    # Create response
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=incidents_report.csv"
    output.headers["Content-type"] = "text/csv"
    
    return output

# Export Responder Performance Report
@app.route('/admin/export/responders')
@admin_required
def export_responders():
    responders = User.query.filter_by(role='responder').all()
    
    si = StringIO()
    cw = csv.writer(si)
    
    cw.writerow(['Responder ID', 'Name', 'Type', 'Total Assignments', 
                 'Completed', 'Avg Response Time (min)', 'Points'])
    
    for resp in responders:
        assignments = Assignment.query.filter_by(responder_id=resp.id).all()
        completed = Assignment.query.filter_by(responder_id=resp.id, status='completed').count()
        
        # Calculate average response time
        response_times = []
        for a in assignments:
            if a.responded_at and a.assigned_at:
                response_times.append((a.responded_at - a.assigned_at).total_seconds() / 60)
        
        avg_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Get points
        leaderboard = LeaderboardEntry.query.filter_by(user_id=resp.id).first()
        points = leaderboard.points if leaderboard else 0
        
        cw.writerow([
            resp.id,
            resp.name,
            resp.responder_type,
            len(assignments),
            completed,
            round(avg_time, 2),
            points
        ])
    
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=responder_performance.csv"
    output.headers["Content-type"] = "text/csv"
    
    return output

# API: Analytics data for charts
@app.route('/api/analytics/chart-data')
@admin_required
def chart_data():
    chart_type = request.args.get('type', 'daily')
    days = request.args.get('days', 30, type=int)
    start_date = datetime.utcnow().date() - timedelta(days=days-1)
    start_datetime = datetime.combine(start_date, datetime.min.time())
    
    result_data = []
    
    if chart_type == 'daily':
        # Get count for each day to ensure a continuous line
        for i in range(days):
            current_day = start_date + timedelta(days=i)
            next_day = current_day + timedelta(days=1)
            
            count = Incident.query.filter(
                Incident.created_at >= datetime.combine(current_day, datetime.min.time()),
                Incident.created_at < datetime.combine(next_day, datetime.min.time())
            ).count()
            
            result_data.append({
                'label': current_day.strftime('%Y-%m-%d'),
                'value': count
            })
    
    elif chart_type == 'type':
        query_data = db.session.query(
            Incident.incident_type.label('label'),
            db.func.count(Incident.id).label('value')
        ).group_by(Incident.incident_type).all()
        for d in query_data:
            result_data.append({'label': d.label, 'value': d.value})
    
    elif chart_type == 'severity':
        query_data = db.session.query(
            Incident.severity.label('label'),
            db.func.count(Incident.id).label('value')
        ).group_by(Incident.severity).all()
        for d in query_data:
            result_data.append({'label': d.label, 'value': d.value})
    
    elif chart_type == 'response_time':
        for i in range(days):
            current_day = start_date + timedelta(days=i)
            next_day = current_day + timedelta(days=1)
            
            assignments = Assignment.query.filter(
                Assignment.assigned_at >= datetime.combine(current_day, datetime.min.time()),
                Assignment.assigned_at < datetime.combine(next_day, datetime.min.time()),
                Assignment.responded_at.isnot(None)
            ).all()
            
            if assignments:
                times = [(a.responded_at - a.assigned_at).total_seconds() / 60 for a in assignments]
                avg_time = sum(times) / len(times)
                result_data.append({
                    'label': current_day.strftime('%Y-%m-%d'),
                    'value': round(avg_time, 2)
                })
            else:
                result_data.append({
                    'label': current_day.strftime('%Y-%m-%d'),
                    'value': 0
                })
    
    return jsonify(result_data)

# Citizen: Track assigned responder
@app.route('/voice-report')
def voice_report():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.verification_status != 'verified':
        flash(t('verify_first', get_user_language()), 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('voice_report.html')


def auto_assign_responders(incident_id):
    """Auto-assign available responders based on incident type and handle escalation"""
    incident = Incident.query.get(incident_id)
    if not incident:
        return
    
    # Determine required responder type
    responder_type_map = {
        'Fire': 'fire',
        'Normal Fire': 'fire',
        'Medical': 'ambulance',
        'Normal Medical': 'ambulance',
        'Crime': 'police',
        'Normal Crime': 'police',
        'Accident': 'ambulance'
    }
    
    # Handle both capitalized and lowercase
    rtype_key = incident.incident_type
    required_type = responder_type_map.get(rtype_key, 'ambulance')
    
    # Find available responders
    responders = User.query.filter_by(
        role='responder',
        responder_type=required_type,
        availability='available'
    ).limit(2).all()
    
    if responders:
        for responder in responders:
            assignment = Assignment(
                incident_id=incident_id,
                responder_id=responder.id,
                assigned_by=1,  # System auto-assign
                status='assigned'
            )
            db.session.add(assignment)
            # Mark responder as busy
            responder.availability = 'busy'
        
        incident.status = 'dispatched'
    else:
        # Auto-escalation Logic: If no responders available, mark as critical and notify admin
        incident.severity = 'critical'
        incident.status = 'approved' # Flagged for manual/emergency assignment
        # In a real system, we'd trigger a push notification to all admins here
    
    db.session.commit()


@app.route('/sos', methods=['GET', 'POST'])
def sos_emergency():
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if user.verification_status != 'verified':
        flash('Your account must be verified to use SOS.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        # Get data from SOS request
        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        location_address = request.form.get('location_address')
        problem_type = request.form.get('problem_type', 'Unknown')
        description = request.form.get('description', 'SOS Emergency')
        
        # Auto-detect severity
        severity = classify_incident_severity(problem_type, description)
        
        # Create incident
        new_incident = Incident(
            user_id=user.id,
            incident_type=problem_type,
            description=description,
            latitude=float(latitude) if latitude else None,
            longitude=float(longitude) if longitude else None,
            location_address=location_address,
            status='reported',
            severity=severity
        )
        
        try:
            db.session.add(new_incident)
            db.session.commit()
            
            # Auto-assign responders
            auto_assign_responders(new_incident.id)
            
            return jsonify({
                'success': True,
                'incident_id': new_incident.id,
                'message': 'SOS alert sent successfully!'
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': f'Error sending SOS: {str(e)}'
            }), 500
    
    return render_template('sos.html')


@app.route('/api/sos-quick', methods=['POST'])
def sos_quick():
    """Quick SOS with just location and auto-detection"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    user = User.query.get(session['user_id'])
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
        
    # Auto-detect problem based on time patterns
    current_hour = datetime.now().hour
    
    if 22 <= current_hour or current_hour <= 5:
        problem_type = 'Crime'
        description = 'SOS Alert - Night time emergency'
    elif current_hour in [8, 9, 17, 18]:
        problem_type = 'Accident'
        description = 'SOS Alert - Possible rush hour accident'
    else:
        problem_type = 'Medical'
        description = 'SOS Alert - Emergency assistance needed'
    
    # Create incident
    incident = Incident(
        user_id=user.id,
        incident_type=problem_type,
        description=description,
        latitude=data.get('latitude'),
        longitude=data.get('longitude'),
        location_address=data.get('address', 'Location captured via GPS'),
        status='reported',
        severity=classify_incident_severity(problem_type, description)
    )
    
    try:
        db.session.add(incident)
        db.session.commit()
        
        # Auto-assign responders
        auto_assign_responders(incident.id)
        
        return jsonify({
            'success': True,
            'incident_id': incident.id,
            'type': problem_type
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/track-incident/<int:incident_id>')
def track_incident(incident_id):
    if 'user_id' not in session:
        flash('Please login first!', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    incident = Incident.query.get_or_404(incident_id)
    
    # Check if user owns this incident
    if incident.user_id != user.id and user.role != 'admin':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get assigned responders
    assignments = Assignment.query.filter(
        Assignment.incident_id == incident_id,
        Assignment.status.in_(['accepted', 'enroute', 'onscene'])
    ).all()
    
    # Get assigned helpers
    helpers = HelperAssignment.query.filter(
        HelperAssignment.incident_id == incident_id,
        HelperAssignment.status.in_(['accepted', 'helping'])
    ).all()
    
    return render_template('track_incident.html',
                         incident=incident,
                         assignments=assignments,
                         helpers=helpers)

# API: Get responder locations for tracking
@app.route('/api/track/<int:incident_id>')
def get_tracking_data(incident_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    incident = Incident.query.get_or_404(incident_id)
    
    # Verify access
    if incident.user_id != user.id and user.role != 'admin':
        return jsonify({'error': 'Access denied'}), 403
    
    # Get active responders
    responders_data = []
    assignments = Assignment.query.filter(
        Assignment.incident_id == incident_id,
        Assignment.status.in_(['accepted', 'enroute', 'onscene'])
    ).all()
    
    from math import radians, sin, cos, sqrt, atan2
    
    def calculate_eta(lat1, lon1, lat2, lon2):
        # Rough calculation: assume 30 km/h average speed
        R = 6371  # Earth's radius in km
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = R * c
        
        # ETA in minutes (assuming 30 km/h = 0.5 km/min)
        eta_minutes = int(distance / 0.5)
        return max(1, eta_minutes)  # Minimum 1 minute
    
    for assignment in assignments:
        responder = assignment.responder
        if responder.current_latitude and responder.current_longitude:
            eta = calculate_eta(
                responder.current_latitude, responder.current_longitude,
                incident.latitude, incident.longitude
            )
            
            responders_data.append({
                'id': responder.id,
                'name': responder.name,
                'type': responder.responder_type,
                'lat': responder.current_latitude,
                'lng': responder.current_longitude,
                'status': assignment.status,
                'eta': eta,
                'phone': responder.phone,
                'last_update': responder.last_location_update.strftime('%H:%M:%S') if responder.last_location_update else 'Unknown'
            })
    
    # Get helper locations
    helpers_data = []
    helper_assignments = HelperAssignment.query.filter(
        HelperAssignment.incident_id == incident_id,
        HelperAssignment.status.in_(['accepted', 'helping'])
    ).all()
    
    for helper_assignment in helper_assignments:
        helper = helper_assignment.helper
        if helper.current_latitude and helper.current_longitude:
            helpers_data.append({
                'id': helper.id,
                'name': helper.name,
                'lat': helper.current_latitude,
                'lng': helper.current_longitude,
                'status': helper_assignment.status,
                'phone': helper.phone
            })
    
    return jsonify({
        'incident': {
            'lat': incident.latitude,
            'lng': incident.longitude,
            'address': incident.location_address,
            'type': incident.incident_type,
            'status': incident.status
        },
        'responders': responders_data,
        'helpers': helpers_data
    })

# API: Get ETA updates
@app.route('/api/eta/<int:incident_id>/<int:responder_id>')
def get_eta(incident_id, responder_id):
    incident = Incident.query.get_or_404(incident_id)
    responder = User.query.get_or_404(responder_id)
    
    if not responder.current_latitude or not responder.current_longitude:
        return jsonify({'eta': 'Unknown'})
    
    # Calculate ETA
    from math import radians, sin, cos, sqrt, atan2
    
    R = 6371
    dlat = radians(responder.current_latitude - incident.latitude)
    dlon = radians(responder.current_longitude - incident.longitude)
    a = sin(dlat/2)**2 + cos(radians(incident.latitude)) * cos(radians(responder.current_latitude)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    distance = R * c
    
    # Assume 30 km/h average speed
    eta_minutes = int(distance / 0.5)
    
    return jsonify({
        'eta': max(1, eta_minutes),
        'distance': round(distance, 2),
        'last_update': responder.last_location_update.strftime('%H:%M:%S') if responder.last_location_update else 'Unknown'
    })


@app.route('/')
def index():
    # If user is logged in, send to dashboard, otherwise show landing page
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')  # Create this template
    
if __name__ == '__main__':
    app.run(debug=True, port=5001)