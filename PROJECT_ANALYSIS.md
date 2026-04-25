# Citizen Complaint System - Project Analysis

## 📋 Project Overview

The **Citizen Complaint System** is an AI-powered web application designed to streamline the process of submitting, processing, and managing citizen complaints in a municipal environment. The system automatically categorizes complaints, detects duplicates, assigns priorities, generates work orders, and provides real-time tracking capabilities with multi-language support.

---

## 🏗️ Project Architecture

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      Frontend (Web UI)                            │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐   │
│  │  index.html  │  login.html  │ citizen_     │  analytics.  │   │
│  │              │              │ dashboard.   │  html        │   │
│  │              │              │ html         │              │   │
│  └──────────────┴──────────────┴──────────────┴──────────────┘   │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐   │
│  │  track.html  │  feedback.   │   map.html   │  profile.html│   │
│  │              │  html        │              │              │   │
│  └──────────────┴──────────────┴──────────────┴──────────────┘   │
│  ┌──────────────┬──────────────────────────────────────────────┐ │
│  │  script.js (Translation & Interactivity)                    │ │
│  │  style.css (Styling)                                         │ │
│  └──────────────┴──────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              ↕
                    Flask REST API Routes
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│              Backend (Flask Application - app.py)                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │            Route Handlers & Business Logic               │   │
│  │  • /submit_complaint    • /track_complaint               │   │
│  │  • /emergency           • /feedback                      │   │
│  │  • /update_status       • /analytics                     │   │
│  │  • /login/logout        • /api/nearby_complaints         │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│            Core Processing Layer                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ ComplaintProcessor (src/complaint_processor.py)            │ │
│  │  • Categorization    • Priority Assignment                 │ │
│  │  • Duplicate Detection • Translation                       │ │
│  │  • Work Order Generation • Status Management               │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ NotificationService (notifications.py)                     │ │
│  │  • Email Notifications  • SMS Notifications                │ │
│  │  • Status Change Alerts  • Emergency Alerts                │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│           Data Layer & Services                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Database (SQLAlchemy/SQLite)                              │   │
│  │  • User Model (Authentication & Profile)                 │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ File Storage                                              │   │
│  │  • complaints.json (Complaint Data)                       │   │
│  │  • uploads/ (Media Files - Photos/Videos)                │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ External Services                                         │   │
│  │  • Google Translator API (Multi-language Support)         │   │
│  │  • Twilio (SMS Notifications)                            │   │
│  │  • Flask-Mail (Email Service)                            │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Directory Structure

```
Citizen-Complaint-System/
├── app.py                          # Main Flask application with all route handlers
├── models.py                       # SQLAlchemy database models (User)
├── notifications.py                # Notification service (Email & SMS)
├── complaints.json                 # JSON storage for complaint data
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── old_app.py                      # Legacy application version
│
├── src/
│   └── complaint_processor.py      # Core complaint processing logic
│
├── templates/                      # HTML templates
│   ├── index.html                 # Home/landing page
│   ├── login.html                 # User authentication
│   ├── citizen_dashboard.html     # User complaint dashboard
│   ├── admin_complaints.html      # Admin complaint management
│   ├── analytics.html             # Analytics & reporting
│   ├── track.html                 # Complaint tracking page
│   ├── feedback.html              # Feedback/rating form
│   ├── profile.html               # User profile management
│   └── map.html                   # Interactive complaint map
│
├── static/                         # Frontend assets
│   ├── script.js                  # JavaScript (translation, interactivity)
│   ├── style.css                  # CSS styling
│   └── uploads/                   # Media upload storage (photos/videos)
│
├── uploads/                        # Alternative media storage location
│
├── models/                         # (Directory - potentially for ML models)
│
└── instance/                       # Flask instance folder (database, configs)
```

---

## 🔄 Application Workflow

### 1. **User Authentication & Registration**

```
User Access → /login Route
    ↓
Check if Email Exists in Database
    ↓
If New User: Create User Record (auto-detect admin by @city.gov email)
    ↓
If Existing User: Login
    ↓
Redirect to Citizen Dashboard
```

**Key Points:**
- Simple email-based authentication (no password required)
- Users ending with `@city.gov` are automatically marked as administrators
- User data stored in SQLAlchemy database

---

### 2. **Complaint Submission Workflow**

```
Citizen Submits Complaint
    ↓
├─ Input Data:
│  ├─ Complaint Text
│  ├─ Language (en/hi/mr)
│  ├─ Location (GPS coordinates)
│  ├─ Media Files (photos/videos)
│  └─ Emergency Flag
    ↓
POST /submit_complaint (or /emergency for urgent cases)
    ↓
File Upload Handler:
    ├─ Validate files with secure_filename()
    ├─ Save to /uploads folder
    └─ Store filenames in complaint
    ↓
ComplaintProcessor.process_complaint()
    ├─ Translate text to English (if needed)
    ├─ Check for duplicates
    ├─ Categorize into department
    ├─ Assign priority level
    ├─ Generate acknowledgement
    ├─ Create work order
    └─ Return complaint ID
    ↓
Add User Metadata:
    ├─ User email
    ├─ User phone number
    └─ Save to complaints.json
    ↓
Trigger Notifications:
    ├─ If high priority: Notify department via email
    ├─ If SMS enabled: Send SMS to user
    └─ Save escalation flag if needed
    ↓
Return Response with Complaint ID & Details
```

---

### 3. **Complaint Processing Core Logic**

#### A. **Text Translation**
- Uses Google Translator API
- Converts Hindi/Marathi to English for processing
- Fallback to original text if translation fails

#### B. **Duplicate Detection**
```python
Algorithm:
    ├─ Compare new complaint text with all existing complaints
    ├─ Use SequenceMatcher for text similarity
    ├─ Threshold: 80% similarity
    ├─ Optionally check location proximity
    └─ Return: True/False + duplicate complaint reference
```

#### C. **Department Categorization**
```
Keyword Matching System:
    ├─ Roads: pothole, street, highway, traffic, asphalt, lane
    ├─ Sanitation: garbage, trash, waste, sewage, clean, dirty
    ├─ Water: water, leak, pipe, supply, drain, flood, tap
    ├─ Electricity: power, electric, light, outage, wire, pole
    ├─ Parks: park, grass, tree, bench, playground, garden
    └─ Illegal Construction: building, construct, unauthorized

Process:
    1. Convert complaint text to lowercase
    2. Count keyword matches for each department
    3. Return department with highest score
    4. Default to 'roads' if no matches
```

#### D. **Priority Assignment**
```
Multi-Factor Scoring System:

Severity Keywords:
    HIGH: accident, fire, open manhole, fallen wires, burst pipe, danger, emergency
    MEDIUM: broken, damaged, leak, flood, power outage, traffic jam, inconvenience
    LOW: minor, small, cosmetic, flickering, slow

Risk Assessment:
    HIGH: accident, fire, hazard, danger, emergency (weight: 3)
    MEDIUM: flood, power outage, traffic, leak (weight: 2)
    LOW: cosmetic, minor, small (weight: 1)

Affected Population:
    many/community/neighborhood → 10 people
    several/group → 5 people
    default → 1 person

Volume Factor:
    Count similar complaints in same department (max 5)

Final Score:
    total = (severity_score × 2) + (risk_score × 1.5) + 
            (affected_score × 0.5) + (volume_score × 0.5)

Priority Levels:
    HIGH: score ≥ 8 (24 hours resolution time)
    MEDIUM: score ≥ 5 (3 days resolution time)
    LOW: score < 5 (7 days resolution time)
```

#### E. **Work Order Generation**
```json
Work Order Structure:
{
    "id": complaint_count + 1,
    "complaint": complaint_text,
    "department": categorized_department,
    "priority": calculated_score,
    "priority_level": high/medium/low,
    "status": "Complaint received",
    "estimated_resolution_time": resolution_time,
    "location": [latitude, longitude],
    "suggested_action": department_specific_action,
    "assigned_to": null,
    "notes": "",
    "created_at": "2026-04-24",
    "escalated": false
}
```

---

### 4. **Status Tracking & Management**

```
Complaint Lifecycle States:
    ↓
Complaint Received (Initial state)
    ↓
Work Assigned (Department assigns staff)
    ↓
In Progress (Staff working on resolution)
    ↓
Completed (Issue resolved)

Admin Update Process:
    1. Admin selects new status
    2. POST /update_status/<complaint_id>
    3. Update work_order.status
    4. Trigger notification to citizen
    5. Save changes to JSON
```

---

### 5. **Notification System**

#### Email Notifications
- **Status Changes**: Notify user when complaint status updates
- **High Priority Alerts**: Department receives urgent notification
- **Emergency Alerts**: Special notification for emergency complaints

#### SMS Notifications (Twilio)
- Sent only for high-priority complaints
- Requires phone number and Twilio configuration
- Conditional on SMS being enabled by user

---

### 6. **Analytics & Reporting**

```
Analytics Dashboard (Admin Only)
    ↓
Data Aggregations:
    ├─ Department Metrics (complaints per department)
    ├─ Complaint Trends (over time)
    ├─ Geographic Hotspots (complaint density by location)
    ├─ Resolution Time Analytics (average time per department)
    ├─ Priority Distribution (pie chart: High/Medium/Low)
    └─ Status Distribution (bar chart: statuses)

Visualizations:
    ├─ Matplotlib charts (backend)
    ├─ Plotly interactive charts (frontend)
    └─ Base64 encoded image embedding
```

---

### 7. **Complaint Tracking (User Perspective)**

```
User Accesses: /track_complaint/<complaint_id>
    ↓
Retrieves complaint data from JSON
    ↓
Displays:
    ├─ Complaint ID
    ├─ Description
    ├─ Department assigned
    ├─ Current Status (with visual indicator)
    ├─ Priority level
    ├─ Estimated resolution time
    ├─ Location on map
    ├─ Media files attached
    └─ Timeline of status changes
    ↓
User can:
    ├─ View nearby complaints on map
    ├─ Submit feedback/rating (if completed)
    └─ Access in their preferred language
```

---

### 8. **Feedback & Rating System**

```
After Complaint Resolution:
    ↓
User receives feedback form link
    ↓
/feedback/<complaint_id>
    ├─ Rating (1-5 stars)
    └─ Written comment
    ↓
Saved to complaint record:
    {
        "feedback": {
            "rating": 5,
            "comment": "Issue resolved quickly"
        }
    }
    ↓
Used for service quality metrics
```

---

### 9. **Map & Location Services**

```
Features:
    ├─ GPS-based location detection (frontend)
    ├─ Interactive map display (Folium)
    ├─ Nearby complaints visualization
    └─ Map-based complaint submission

Routes:
    ├─ GET /map → Display map interface
    ├─ GET /api/nearby_complaints → Get complaints near coordinates
    │   ├─ Accepts: latitude, longitude
    │   └─ Returns: JSON array of nearby complaints
    └─ Complaint creation with auto-detected location
```

---

### 10. **Emergency Mode Workflow**

```
Emergency Button Triggered:
    ↓
POST /emergency
    ├─ Forces high priority assignment
    ├─ Bypasses normal prioritization logic
    ├─ Marks as is_emergency = true
    └─ Sends immediate alerts
    ↓
Notifications:
    ├─ Urgent email to department
    ├─ SMS to citizen (if enabled)
    ├─ Dashboard priority indicator
    └─ Escalation monitoring enabled
    ↓
Escalation Check (runs hourly):
    ├─ Background scheduler every 60 minutes
    ├─ check_escalations() function
    ├─ Identifies unresolved high-priority complaints
    ├─ Sends escalation notifications
    └─ Sets escalated flag in work_order
```

---

## 🔧 Technology Stack

### Backend
- **Framework**: Flask 2.3.3
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login
- **Email**: Flask-Mail
- **Task Scheduling**: APScheduler (background jobs)

### Frontend
- **HTML/CSS/JavaScript**: Vanilla (no framework)
- **Mapping**: Folium (interactive maps)
- **Charts**: Matplotlib (backend), Plotly (frontend)
- **Language Support**: Data-translate attributes for i18n

### External Services
- **Translation**: Google Translate API (deep-translator)
- **SMS**: Twilio
- **File Handling**: Werkzeug

### Python Dependencies
```
Flask==2.3.3
Flask-WTF==1.2.1
Flask-Mail==0.9.1
Flask-Login==0.6.3
Flask-SQLAlchemy==3.1.1
deep-translator==1.11.4
APScheduler==3.10.4
folium==0.15.1
matplotlib==3.8.2
plotly==5.17.0
twilio==8.11.0
python-dotenv==1.0.0
Werkzeug==3.0.1
```

---

## 📊 Data Models

### User Model (SQLAlchemy)
```python
class User:
    - id (Integer, Primary Key)
    - email (String, Unique, Required)
    - phone (String, Optional)
    - name (String, Required)
    - is_admin (Boolean, Default: False)
    - created_at (DateTime)
    - notifications_enabled (Boolean, Default: True)
    - sms_enabled (Boolean, Default: False)
```

### Complaint Model (JSON)
```json
{
    "id": 1,
    "text": "Original complaint text",
    "translated_text": "Translated to English if needed",
    "department": "roads",
    "priority": 8.5,
    "priority_level": "high",
    "is_emergency": false,
    "acknowledgement": "Template-generated response",
    "location": [40.7128, -74.0060],
    "media_files": ["photo1.jpg", "video1.mp4"],
    "related_to": null,
    "user_email": "citizen@example.com",
    "user_phone": "+1234567890",
    "complainant_count": 1,
    "feedback": {
        "rating": 5,
        "comment": "Great service"
    },
    "work_order": {
        "id": 1,
        "status": "In progress",
        "estimated_resolution_time": "24 hours",
        "priority_level": "high",
        "location": [40.7128, -74.0060],
        "suggested_action": "Immediate inspection and repair",
        "assigned_to": null,
        "notes": "",
        "created_at": "2026-04-24",
        "escalated": false
    }
}
```

---

## 🌍 Multi-Language Support

### Supported Languages
- **English** (en) - Default
- **Hindi** (hi)
- **Marathi** (mr)

### Implementation
1. **Frontend**: Data-translate attributes on HTML elements
2. **Translation Objects**: JavaScript objects with key-value pairs
3. **Backend**: Automatic translation via Google Translator API
4. **Persistence**: Translated text stored with original

### Language Flow
```
User selects language → Session storage → All UI updates
         ↓
Backend API receives language parameter → Translates complaint
         ↓
Response returned in user's language
```

---

## 🔐 Security Features

- **Authentication**: Login required for dashboard (except public pages)
- **Authorization**: Admin checks for sensitive operations
- **File Upload**: Secure filenames via `secure_filename()`
- **File Size**: 16MB max upload limit
- **Session Management**: Flask-Login handles sessions
- **Admin Verification**: Email domain check (@city.gov)

---

## 🚀 Key Features Implemented

| Feature | Status | Details |
|---------|--------|---------|
| Automatic Categorization | ✅ | Keyword-based department assignment |
| Duplicate Detection | ✅ | Text similarity matching with threshold |
| Priority Assignment | ✅ | Multi-factor scoring system |
| Work Order Generation | ✅ | Structured JSON output |
| Real-Time Tracking | ✅ | Status progression (4 states) |
| Estimated Resolution Times | ✅ | Priority-based (24h/3d/7d) |
| Multi-Language Support | ✅ | English, Hindi, Marathi |
| Photo/Video Upload | ✅ | Media attachment support |
| GPS Location Detection | ✅ | Coordinates with map display |
| Interactive Map | ✅ | Folium-based visualization |
| Voice Complaints | ✅ | Speech recognition support |
| Citizen Feedback | ✅ | Rating and comments |
| Emergency Mode | ✅ | Instant high-priority handling |
| Email Notifications | ✅ | Status updates and alerts |
| SMS Notifications | ✅ | Twilio integration (selective) |
| Analytics Dashboard | ✅ | Admin-only reporting |
| Background Escalation | ✅ | Hourly checks via APScheduler |

---

## 🔄 API Endpoints

### Public Routes
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page |
| GET | `/login` | Login page |
| POST | `/login` | Authentication |
| GET | `/logout` | User logout |
| GET | `/map` | Map view |
| GET | `/api/nearby_complaints` | Get nearby complaints |
| GET | `/track_complaint/<id>` | Track complaint status |
| GET | `/feedback/<id>` | Feedback form |
| POST | `/feedback/<id>` | Submit feedback |

### Protected Routes (Login Required)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/citizen_dashboard` | User's complaints |
| POST | `/submit_complaint` | Create complaint |
| POST | `/emergency` | Emergency complaint |
| GET | `/analytics` | Analytics (admin only) |
| POST | `/update_status/<id>` | Update status (admin only) |

### Asset Routes
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/uploads/<filename>` | Retrieve uploaded file |
| GET | `/static/script.js` | Frontend JS |
| GET | `/static/style.css` | Frontend CSS |

---

## 🔌 Configuration & Environment Variables

```bash
# Flask Configuration
SECRET_KEY=your-secret-key
SQLALCHEMY_DATABASE_URI=sqlite:///complaints.db

# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# SMS Configuration (Twilio)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# File Upload
UPLOAD_FOLDER=uploads/
MAX_CONTENT_LENGTH=16777216  # 16MB
```

---

## 📈 Data Flow Diagram

```
CITIZEN
    ↓ (submits complaint)
Frontend (citizen_dashboard.html)
    ↓ (AJAX POST)
POST /submit_complaint
    ↓
app.py (route handler)
    ├─ File upload handling
    └─ Calls processor.process_complaint()
    ↓
ComplaintProcessor (complaint_processor.py)
    ├─ Translate text
    ├─ Check duplicates
    ├─ Categorize
    ├─ Assign priority
    ├─ Generate acknowledgement
    ├─ Create work order
    └─ Return complaint data
    ↓
Save to complaints.json
    ↓
Add user metadata
    ↓
Trigger NotificationService
    ├─ Send email to department (if high priority)
    └─ Send SMS to user (if enabled)
    ↓
Return JSON response with complaint ID
    ↓
Frontend displays confirmation
    ↓
CITIZEN views complaint in dashboard or tracks it
```

---

## 🎯 Future Enhancement Opportunities

1. **Machine Learning**
   - Implement ML model for better categorization
   - Predictive priority assignment
   - Duplicate detection using embeddings

2. **Advanced Analytics**
   - Department performance metrics
   - Citizen satisfaction trends
   - Predictive resolution time

3. **Integrations**
   - SMS gateway alternatives
   - Slack/Teams notifications
   - CRM system integration
   - GIS mapping integration

4. **User Experience**
   - Mobile app (native or progressive web app)
   - Voice-to-text complaints
   - Real-time push notifications
   - Augmented reality map features

5. **Performance**
   - Caching layer (Redis)
   - Database indexing optimization
   - Complaint search functionality
   - Pagination for large datasets

6. **Administration**
   - Department-specific dashboards
   - Role-based access control (RBAC)
   - Complaint reassignment
   - Custom priority rules

---

## 📝 Summary

The **Citizen Complaint System** is a comprehensive solution for managing citizen grievances in a municipal setting. It combines:

- **Intelligent Processing**: Automatic categorization, duplicate detection, and priority assignment
- **User-Centric Design**: Real-time tracking, multi-language support, and feedback mechanisms
- **Administrative Control**: Analytics, status management, and notification systems
- **Technical Excellence**: Clean architecture, background job processing, and external integrations

The system is built on proven technologies (Flask, SQLAlchemy) with a focus on scalability and maintainability. The modular design allows for easy extension and customization for different municipality requirements.

---

**Document Version**: 1.0  
**Last Updated**: April 24, 2026  
**System Status**: ✅ Active & Operational
