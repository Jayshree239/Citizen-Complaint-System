from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Create a presentation object
prs = Presentation()

# Slide 1: Title Slide
slide = prs.slides.add_slide(prs.slide_layouts[0])
title = slide.shapes.title
subtitle = slide.placeholders[1]

title.text = "Citizen Complaint System"
subtitle.text = "A Comprehensive Web Application for Managing Citizen Complaints\n\nPresented by: [Your Name]\nDate: April 25, 2026"

# Slide 2: Introduction
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Introduction'
tf = body_shape.text_frame
tf.text = 'Overview of the Project'

p = tf.add_paragraph()
p.text = 'The Citizen Complaint System is a Flask-based web application designed to streamline the process of submitting, managing, and resolving citizen complaints. It provides a user-friendly interface for citizens to report issues and for administrators to oversee and respond to complaints efficiently.'

p = tf.add_paragraph()
p.text = 'Key objectives:'
p.level = 1
p = tf.add_paragraph()
p.text = '- Enable easy complaint submission'
p.level = 2
p = tf.add_paragraph()
p.text = '- Automate complaint categorization and prioritization'
p.level = 2
p = tf.add_paragraph()
p.text = '- Provide admin dashboard for management'
p.level = 2
p = tf.add_paragraph()
p.text = '- Support multi-language interface'
p.level = 2

# Slide 3: Features
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Key Features'
tf = body_shape.text_frame
tf.text = 'User Registration and Authentication'

p = tf.add_paragraph()
p.text = '- User registration with multi-language support (English, Hindi, Marathi)'
p.level = 1
p = tf.add_paragraph()
p.text = '- Secure login with password hashing'
p.level = 1
p = tf.add_paragraph()
p.text = '- Separate admin registration and login'
p.level = 1

p = tf.add_paragraph()
p.text = 'Complaint Management'
p.level = 0
p = tf.add_paragraph()
p.text = '- Submit complaints with details and attachments'
p.level = 1
p = tf.add_paragraph()
p.text = '- Automatic categorization and priority assignment'
p.level = 1
p = tf.add_paragraph()
p.text = '- Duplicate detection'
p.level = 1
p = tf.add_paragraph()
p.text = '- Escalation based on time limits'
p.level = 1

p = tf.add_paragraph()
p.text = 'Admin Dashboard'
p.level = 0
p = tf.add_paragraph()
p.text = '- View and manage all complaints'
p.level = 1
p = tf.add_paragraph()
p.text = '- Analytics and reporting'
p.level = 1
p = tf.add_paragraph()
p.text = '- Send notifications and updates'
p.level = 1

# Slide 4: Technology Stack
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Technology Stack'
tf = body_shape.text_frame
tf.text = 'Backend'

p = tf.add_paragraph()
p.text = '- Flask: Web framework for routing and session management'
p.level = 1
p = tf.add_paragraph()
p.text = '- SQLAlchemy: ORM for database interactions'
p.level = 1
p = tf.add_paragraph()
p.text = '- Flask-Login: User authentication'
p.level = 1
p = tf.add_paragraph()
p.text = '- APScheduler: Background task scheduling'
p.level = 1

p = tf.add_paragraph()
p.text = 'Frontend'
p.level = 0
p = tf.add_paragraph()
p.text = '- HTML/CSS/JavaScript: Basic web interface'
p.level = 1
p = tf.add_paragraph()
p.text = '- Jinja2: Template engine'
p.level = 1

p = tf.add_paragraph()
p.text = 'Other Libraries'
p.level = 0
p = tf.add_paragraph()
p.text = '- Deep-Translator: Multi-language support'
p.level = 1
p = tf.add_paragraph()
p.text = '- Werkzeug: Password hashing'
p.level = 1
p = tf.add_paragraph()
p.text = '- Python-PPTX: For this presentation!'
p.level = 1

# Slide 5: Architecture
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'System Architecture'
tf = body_shape.text_frame
tf.text = 'High-Level Overview'

p = tf.add_paragraph()
p.text = 'The application follows a typical Flask MVC pattern:'
p.level = 1
p = tf.add_paragraph()
p.text = '- Models: User and Complaint entities (SQLAlchemy)'
p.level = 2
p = tf.add_paragraph()
p.text = '- Views: Routes in app.py handling requests'
p.level = 2
p = tf.add_paragraph()
p.text = '- Controllers: Business logic in complaint_processor.py'
p.level = 2

p = tf.add_paragraph()
p.text = 'Database: SQLite for simplicity and portability'
p.level = 1
p = tf.add_paragraph()
p.text = 'Background Jobs: APScheduler for complaint escalation checks'
p.level = 1
p = tf.add_paragraph()
p.text = 'Notifications: Email system for updates'
p.level = 1

# Slide 6: Demo/Usage
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Demo and Usage'
tf = body_shape.text_frame
tf.text = 'How to Use the System'

p = tf.add_paragraph()
p.text = '1. User Registration: Sign up with preferred language'
p.level = 1
p = tf.add_paragraph()
p.text = '2. Login: Authenticate to access the system'
p.level = 1
p = tf.add_paragraph()
p.text = '3. Submit Complaint: Fill in details, select category'
p.level = 1
p = tf.add_paragraph()
p.text = '4. Admin Login: Access admin panel'
p.level = 1
p = tf.add_paragraph()
p.text = '5. Manage Complaints: View, update status, send responses'
p.level = 1

p = tf.add_paragraph()
p.text = 'Note: Screenshots would be included here in a full presentation'
p.level = 0

# Slide 7: Challenges and Solutions
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Challenges and Solutions'
tf = body_shape.text_frame
tf.text = 'Development Challenges'

p = tf.add_paragraph()
p.text = '- Database Schema Migration: Implemented runtime patching for existing databases'
p.level = 1
p = tf.add_paragraph()
p.text = '- Multi-Language Support: Integrated deep-translator for complaint translation'
p.level = 1
p = tf.add_paragraph()
p.text = '- Authentication Redirects: Fixed login logic for proper page redirection'
p.level = 1
p = tf.add_paragraph()
p.text = '- Admin Registration: Added secure admin signup with secret code'
p.level = 1

# Slide 8: Future Enhancements
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Future Enhancements'
tf = body_shape.text_frame
tf.text = 'Potential Improvements'

p = tf.add_paragraph()
p.text = '- Mobile App: Develop native apps for iOS and Android'
p.level = 1
p = tf.add_paragraph()
p.text = '- Advanced Analytics: Integrate data visualization tools'
p.level = 1
p = tf.add_paragraph()
p.text = '- API Integration: Add RESTful APIs for third-party access'
p.level = 1
p = tf.add_paragraph()
p.text = '- Real-time Notifications: Implement WebSockets for instant updates'
p.level = 1
p = tf.add_paragraph()
p.text = '- AI-Powered Categorization: Use ML for better complaint classification'
p.level = 1

# Slide 9: Conclusion
slide = prs.slides.add_slide(prs.slide_layouts[1])
shapes = slide.shapes
title_shape = shapes.title
body_shape = shapes.placeholders[1]

title_shape.text = 'Conclusion'
tf = body_shape.text_frame
tf.text = 'Summary'

p = tf.add_paragraph()
p.text = 'The Citizen Complaint System demonstrates a complete web application built with Flask, incorporating modern web development practices. It addresses real-world needs for efficient complaint management while providing a scalable and maintainable codebase.'

p = tf.add_paragraph()
p.text = 'Key Achievements:'
p.level = 1
p = tf.add_paragraph()
p.text = '- Full-stack application with authentication and authorization'
p.level = 2
p = tf.add_paragraph()
p.text = '- Automated complaint processing and escalation'
p.level = 2
p = tf.add_paragraph()
p.text = '- Multi-language support for accessibility'
p.level = 2
p = tf.add_paragraph()
p.text = '- Admin dashboard with analytics'
p.level = 2

p = tf.add_paragraph()
p.text = 'Thank you for your attention!'
p.level = 0

# Save the presentation
prs.save('Citizen_Complaint_System_Presentation.pptx')
print("Presentation created successfully!")