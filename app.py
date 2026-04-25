from flask import Flask, request, jsonify, render_template, redirect, url_for, send_from_directory, flash, session
import json
import os
from werkzeug.utils import secure_filename
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import inspect, text

# Load environment variables
load_dotenv()

# Import new modules
from models import db, User
from notifications import NotificationService
from src.complaint_processor import ComplaintProcessor
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_mail import Mail
from apscheduler.schedulers.background import BackgroundScheduler
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI', 'sqlite:///instance/complaints.db')

# Normalize relative SQLite paths to the app root so the DB is always created/loaded from the project directory.
db_uri = app.config['SQLALCHEMY_DATABASE_URI']
if db_uri.startswith('sqlite:///'):
    db_path = db_uri[10:]
    if db_path != ':memory:' and not os.path.isabs(db_path):
        if db_path == 'complaints.db' and os.path.exists(os.path.join(app.root_path, 'instance', 'complaints.db')):
            db_path = os.path.join(app.root_path, 'instance', 'complaints.db')
        else:
            db_path = os.path.join(app.root_path, db_path)
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

# Initialize extensions
db.init_app(app)
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@app.before_request
def set_language():
    lang = request.args.get('lang')
    if lang in ComplaintProcessor().supported_languages:
        session['lang'] = lang
    session.setdefault('lang', 'en')

# Initialize services
processor = ComplaintProcessor()
notification_service = NotificationService(app)

# Background scheduler for escalation
scheduler = BackgroundScheduler()
scheduler.start()

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Background task for escalation checking
def check_escalations():
    with app.app_context():
        escalated_complaints = processor.check_escalation_needed()
        for complaint in escalated_complaints:
            # Send escalation notifications
            notification_service.notify_escalation(complaint)
            notification_service.notify_supervisor(complaint)
            
            # Send citizen follow-up reminder if complaint is unresolved
            if complaint['work_order']['status'] != 'Completed':
                notification_service.notify_citizen_followup(
                    complaint,
                    complaint.get('user_email'),
                    complaint.get('user_phone')
                )
            
            # Mark as escalated in work order
            complaint['work_order']['escalated'] = True
            processor.save_complaints()

# Schedule escalation checks (every hour)
scheduler.add_job(func=check_escalations, trigger="interval", hours=1)

@app.route('/')
def index():
    lang = session.get('lang', 'en')
    complaints = processor.complaints if current_user.is_authenticated else []
    return render_template('index.html', complaints=complaints, lang=lang)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('citizen_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.password_hash is None:
            flash('This account has no password set. Please register again or contact support to reset your password.')
            return redirect(url_for('login'))
        if user and user.check_password(password):
            login_user(user)
            session['lang'] = user.preferred_language or 'en'
            return redirect(url_for('citizen_dashboard'))
        flash('Invalid email or password. Please try again or register if you are new.')
        return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('citizen_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        name = request.form.get('name', 'Citizen').strip() or 'Citizen'
        phone = request.form.get('phone', '').strip()
        preferred_language = request.form.get('preferred_language', 'en')

        if password != confirm_password:
            flash('Passwords do not match. Please try again.')
            return redirect(url_for('register'))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email already exists. Please login.')
            return redirect(url_for('login'))

        new_user = User(email=email, name=name, phone=phone, preferred_language=preferred_language)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        session['lang'] = preferred_language
        return redirect(url_for('citizen_dashboard'))

    return render_template('register.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin_complaints'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('Invalid admin credentials. Please check your email and password.')
            return redirect(url_for('admin_login'))
        if not user.is_admin:
            flash('This account is not registered as an admin. Please use the regular login or register as an admin.')
            return redirect(url_for('admin_login'))
        if user.password_hash is None:
            flash('Admin account has no password set. Please contact the system administrator to reset it.')
            return redirect(url_for('admin_login'))
        if user.check_password(password):
            login_user(user)
            session['lang'] = user.preferred_language or 'en'
            return redirect(url_for('admin_complaints'))
        flash('Invalid admin credentials. Please try again.')
        return redirect(url_for('admin_login'))

    return render_template('admin_login.html')

@app.route('/admin/register', methods=['GET', 'POST'])
def admin_register():
    if current_user.is_authenticated:
        return redirect(url_for('admin_complaints') if current_user.is_admin else url_for('citizen_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        name = request.form.get('name', 'Admin').strip() or 'Admin'
        phone = request.form.get('phone', '').strip()
        preferred_language = request.form.get('preferred_language', 'en')
        admin_secret = request.form.get('admin_secret', '')

        if password != confirm_password:
            flash('Passwords do not match. Please try again.')
            return redirect(url_for('admin_register'))

        if admin_secret != os.getenv('ADMIN_REGISTRATION_SECRET', 'admin-secret'):
            flash('Invalid admin registration code.')
            return redirect(url_for('admin_register'))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email already exists. Please login instead.')
            return redirect(url_for('admin_login'))

        new_user = User(email=email, name=name, phone=phone, preferred_language=preferred_language, is_admin=True)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        session['lang'] = preferred_language
        return redirect(url_for('admin_complaints'))

    return render_template('admin_register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/citizen_dashboard')
@login_required
def citizen_dashboard():
    department_filter = request.args.get('department', '')
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    sort_order = request.args.get('sort', 'desc')

    user_complaints = [c for c in processor.complaints if c.get('user_email') == current_user.email]

    if department_filter:
        user_complaints = [c for c in user_complaints if c['department'] == department_filter]
    if status_filter:
        user_complaints = [c for c in user_complaints if c['work_order']['status'] == status_filter]
    if priority_filter:
        user_complaints = [c for c in user_complaints if c['priority_level'] == priority_filter]

    user_complaints = sorted(user_complaints, key=lambda x: x['id'], reverse=(sort_order == 'desc'))

    return render_template('citizen_dashboard.html', complaints=user_complaints, current_filters={'department': department_filter, 'status': status_filter, 'priority': priority_filter, 'sort': sort_order}, lang=session.get('lang', 'en'))

@app.route('/analytics')
@login_required
def analytics():
    if not current_user.is_admin:  # Check is_admin flag instead of email
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('index'))

    metrics = processor.get_department_metrics()
    trends = processor.get_complaint_trends()
    hotspots = processor.get_hotspots()
    resolution_analytics = processor.get_resolution_time_analytics()

    priority_distribution = {'High': 0, 'Medium': 0, 'Low': 0}
    status_distribution = {'Completed': 0, 'In progress': 0, 'Work assigned': 0, 'Complaint received': 0}
    for c in processor.complaints:
        pl = c.get('priority_level', 'low').title()
        if pl in priority_distribution:
            priority_distribution[pl] += 1
        status = c.get('work_order', {}).get('status', 'Complaint received')
        if status in status_distribution:
            status_distribution[status] += 1
        else:
            status_distribution[status] = status_distribution.get(status, 0) + 1

    return render_template('analytics.html',
                         metrics=metrics,
                         trends=trends,
                         hotspots=hotspots,
                         resolution_analytics=resolution_analytics,
                         priority_distribution=priority_distribution,
                         status_distribution=status_distribution)

@app.route('/admin/complaints')
@login_required
def admin_complaints():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('index'))
    
    # Get all complaints
    all_complaints = processor.complaints
    
    # Get filter parameters
    department_filter = request.args.get('department', '')
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    
    # Apply filters
    if department_filter:
        all_complaints = [c for c in all_complaints if c['department'] == department_filter]
    if status_filter:
        all_complaints = [c for c in all_complaints if c['work_order']['status'] == status_filter]
    if priority_filter:
        all_complaints = [c for c in all_complaints if c['priority_level'] == priority_filter]
    
    # Sort by creation date (newest first)
    all_complaints = sorted(all_complaints, key=lambda x: x['id'], reverse=True)
    
    return render_template('admin_complaints.html', 
                          complaints=all_complaints,
                          departments=processor.departments,
                          statuses=processor.statuses,
                          current_filters={'department': department_filter, 'status': status_filter, 'priority': priority_filter})

@app.route('/submit_complaint', methods=['POST'])
@login_required
def submit_complaint():
    complaint_text = request.form.get('complaint')
    language = request.form.get('language', session.get('lang', 'en'))
    location_lat = request.form.get('location_lat')
    location_lng = request.form.get('location_lng')
    is_emergency = request.form.get('emergency') == 'true'
    user_email = current_user.email
    user_phone = current_user.phone

    if current_user.preferred_language:
        language = current_user.preferred_language

    location = None
    if location_lat and location_lng:
        location = [float(location_lat), float(location_lng)]

    media_files = []
    if 'media' in request.files:
        files = request.files.getlist('media')
        for file in files:
            if file and file.filename:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                media_files.append(filename)

    if not complaint_text:
        return jsonify({'error': 'No complaint text provided'}), 400

    result = processor.process_complaint(complaint_text, language, location, media_files, is_emergency)

    # Add user info to complaint
    if result.get('complaint_id'):
        complaint = processor.get_complaint_status(result['complaint_id'])
        if complaint:
            complaint['user_email'] = user_email
            complaint['user_phone'] = user_phone
            processor.save_complaints()

            # Send notifications
            if result.get('priority_level') == 'high':
                notification_service.notify_department_high_priority(complaint)

    return jsonify(result)

@app.route('/emergency', methods=['POST'])
@login_required
def emergency_complaint():
    complaint_text = request.form.get('complaint', 'Emergency situation reported')
    language = request.form.get('language', session.get('lang', 'en'))
    location_lat = request.form.get('location_lat')
    location_lng = request.form.get('location_lng')
    user_email = current_user.email
    user_phone = current_user.phone

    if current_user.preferred_language:
        language = current_user.preferred_language

    location = None
    if location_lat and location_lng:
        location = [float(location_lat), float(location_lng)]

    media_files = []
    if 'media' in request.files:
        files = request.files.getlist('media')
        for file in files:
            if file and file.filename:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                media_files.append(filename)

    result = processor.process_complaint(complaint_text, language, location, media_files, is_emergency=True)

    # Add user info and send emergency notifications
    if result.get('complaint_id'):
        complaint = processor.get_complaint_status(result['complaint_id'])
        if complaint:
            complaint['user_email'] = user_email
            complaint['user_phone'] = user_phone
            processor.save_complaints()

            # Emergency notifications
            notification_service.notify_department_high_priority(complaint)
            if user_email:
                notification_service.send_email(user_email,
                                              "Emergency Complaint Received",
                                              f"Your emergency complaint #{result['complaint_id']} has been received and prioritized.")

    return jsonify(result)

@app.route('/update_status/<int:complaint_id>', methods=['POST'])
@login_required
def update_status(complaint_id):
    if not current_user.is_admin:  # Check is_admin flag
        return jsonify({'error': 'Access denied'}), 403

    new_status = request.form.get('status')
    old_complaint = processor.get_complaint_status(complaint_id)

    if processor.update_status(complaint_id, new_status):
        complaint = processor.get_complaint_status(complaint_id)

        # Send status change notification
        if old_complaint and complaint:
            notification_service.notify_status_change(
                complaint,
                old_complaint['work_order']['status'],
                new_status,
                complaint.get('user_email'),
                complaint.get('user_phone')
            )

        return jsonify({'success': True})
    return jsonify({'error': 'Status update failed'}), 400

@app.route('/track_complaint/<int:complaint_id>')
def track_complaint(complaint_id):
    complaint = processor.get_complaint_status(complaint_id)
    lang = request.args.get('lang', 'en')
    if complaint:
        return render_template('track.html', complaint=complaint, lang=lang)
    return render_template('track.html', error="Complaint not found", lang=lang)

@app.route('/feedback/<int:complaint_id>', methods=['GET', 'POST'])
def feedback(complaint_id):
    complaint = processor.get_complaint_status(complaint_id)
    if not complaint:
        return render_template('feedback.html', error="Complaint not found")

    if request.method == 'POST':
        rating = int(request.form.get('rating', 5))
        comment = request.form.get('comment', '')
        processor.add_feedback(complaint_id, rating, comment)
        flash('Thank you for your feedback!')
        return redirect(url_for('track_complaint', complaint_id=complaint_id))

    return render_template('feedback.html', complaint=complaint)

@app.route('/map')
def complaint_map():
    lang = request.args.get('lang', 'en')
    return render_template('map.html', lang=lang)

@app.route('/api/nearby_complaints')
def nearby_complaints():
    lat = float(request.args.get('lat', 0))
    lng = float(request.args.get('lng', 0))
    complaints = processor.get_nearby_complaints(lat, lng)
    return jsonify(complaints)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name)
        current_user.phone = request.form.get('phone', current_user.phone)
        current_user.preferred_language = request.form.get('language', current_user.preferred_language or 'en')
        current_user.notifications_enabled = request.form.get('notifications_enabled') == 'on'
        current_user.sms_enabled = request.form.get('sms_enabled') == 'on'
        db.session.commit()
        session['lang'] = current_user.preferred_language
        flash('Profile updated successfully!')
        return redirect(url_for('profile'))

    return render_template('profile.html', lang=current_user.preferred_language or 'en')

# Create database tables and patch schema drift if needed
def ensure_database_schema():
    db.create_all()
    inspector = inspect(db.engine)
    if 'user' in inspector.get_table_names():
        existing_columns = [c['name'] for c in inspector.get_columns('user')]
        with db.engine.begin() as conn:
            if 'password_hash' not in existing_columns:
                conn.execute(text('ALTER TABLE user ADD COLUMN password_hash VARCHAR(128)'))
            if 'preferred_language' not in existing_columns:
                conn.execute(text("ALTER TABLE user ADD COLUMN preferred_language VARCHAR(2) DEFAULT 'en'"))

with app.app_context():
    ensure_database_schema()

if __name__ == '__main__':
    app.run(debug=True)