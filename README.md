# Citizen Complaint System

A comprehensive Flask-based system for managing citizen complaints with AI-powered categorization, real-time notifications, escalation, and analytics.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- VS Code (recommended)

### Setup
1. **Open in VS Code**: Open the `Citizen-Complaint-System` folder
2. **Install Dependencies**: VS Code will prompt to install requirements.txt
3. **Configure Environment**: Update `.env` with your email/SMS credentials
4. **Initialize Database**: Run the database initialization commands
5. **Run Application**: Use VS Code tasks or press F5 to start

### Access Points
- **Main Application**: http://localhost:5000
- **Admin Dashboard**: http://localhost:5000/admin/complaints
- **Analytics**: http://localhost:5000/analytics

## ✨ Key Features

- 🔐 **Secure Login System** - Prevents anonymous complaints and fraud
- 🤖 **AI Categorization** - Automatic department assignment (6 departments)
- 📍 **GPS Location Tracking** - Location-aware duplicate detection (1km radius)
- 📸 **Media Upload** - Photos and videos support with secure file handling
- 🎤 **Voice Recording** - Web Speech API integration for accessibility
- 🌍 **Multi-Language** - English, Hindi, Marathi support with full UI translation
- 📊 **Real-Time Analytics** - Interactive dashboards with Plotly charts
- 📱 **SMS/Email Notifications** - Status updates, escalations, and reminders
- ⚡ **Escalation System** - Automatic overdue complaint handling with background jobs
- 👥 **Duplicate Detection** - Smart linking with complainant count tracking
- 🎯 **Smart Priority Scoring** - 8-factor composite scoring system
- 📋 **Work Order Generation** - Department-specific structured responses
- ⭐ **Feedback & Rating** - Post-resolution service quality assessment
- 🚨 **Emergency Mode** - Instant high-priority handling for urgent situations
- 🗺️ **Interactive Maps** - Nearby complaints visualization with Leaflet.js

## 📋 Usage

### For Citizens
1. **Register/Login** - Create account or login with email
2. **Submit Complaints** - Use text, voice, or emergency mode with media uploads
3. **Track Progress** - Real-time status updates with location and media display
4. **View Dashboard** - Personal statistics and complaint history
5. **Leave Feedback** - Rate service quality after resolution
6. **Manage Profile** - Update notification preferences

### For Administrators
1. **Login as Admin** - Access with admin account (is_admin=True)
2. **Manage Complaints** - View, filter, and update all complaint statuses
3. **Monitor Analytics** - Department performance, trends, and hotspots
4. **Handle Escalations** - Automatic notifications for overdue complaints

## 📖 Documentation

See [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) for detailed setup, configuration, and customization instructions.

## 🛠️ Tech Stack

- **Backend**: Flask 2.3.3, SQLAlchemy, APScheduler
- **Frontend**: HTML5, CSS3, JavaScript, Leaflet.js, Plotly.js
- **AI/ML**: Deep Translator for multi-language support
- **Communication**: Flask-Mail, Twilio SMS
- **Database**: SQLite (development), PostgreSQL (production)
- **Security**: Flask-Login, Role-based access control

## 📞 Support

For issues or questions, refer to the implementation guide or check the code comments.
2. For emergencies, click the red emergency button
3. Select language (English, Hindi, Marathi)
4. Describe complaint or use voice recording
5. Attach photos/videos if available
6. Get location automatically or adjust on map
7. Submit complaint and get tracking ID
8. Track status using the ID
9. View nearby complaints on the map
10. Provide feedback after resolution

## Project Structure

- `app.py`: Main Flask application
- `src/complaint_processor.py`: Core processing logic
- `templates/`: HTML templates
- `static/`: CSS and JavaScript files
- `uploads/`: Uploaded media files
- `models/`: (For future model storage)
- `complaints.json`: Storage for complaint data
  
