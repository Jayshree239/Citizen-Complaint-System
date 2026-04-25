from flask_mail import Mail, Message
from twilio.rest import Client
import os
from datetime import datetime

class NotificationService:
    def __init__(self, app):
        self.mail = Mail(app)
        self.twilio_client = None
        if os.getenv('TWILIO_ACCOUNT_SID') and os.getenv('TWILIO_AUTH_TOKEN'):
            self.twilio_client = Client(
                os.getenv('TWILIO_ACCOUNT_SID'),
                os.getenv('TWILIO_AUTH_TOKEN')
            )

    def send_email(self, to_email, subject, body):
        """Send email notification"""
        try:
            msg = Message(
                subject=subject,
                recipients=[to_email],
                body=body,
                sender=os.getenv('MAIL_USERNAME')
            )
            self.mail.send(msg)
            return True
        except Exception as e:
            print(f"Email sending failed: {e}")
            return False

    def send_sms(self, to_phone, message):
        """Send SMS notification"""
        try:
            if self.twilio_client:
                self.twilio_client.messages.create(
                    body=message,
                    from_=os.getenv('TWILIO_PHONE_NUMBER'),
                    to=to_phone
                )
                return True
            return False
        except Exception as e:
            print(f"SMS sending failed: {e}")
            return False

    def notify_status_change(self, complaint, old_status, new_status, user_email=None, user_phone=None):
        """Notify about complaint status change"""
        subject = f"Complaint #{complaint['id']} Status Update"
        body = f"""
Your complaint has been updated:

Complaint ID: {complaint['id']}
Department: {complaint['department'].title()}
Status: {old_status} → {new_status}
Priority: {complaint.get('priority_level', 'low').title()}

Description: {complaint['text'][:100]}...

Thank you for using our Citizen Complaint System.
"""

        # Send email if user email available
        if user_email:
            self.send_email(user_email, subject, body)

        # Send SMS if user phone available and SMS enabled
        if user_phone and complaint.get('priority_level') == 'high':
            sms_body = f"Complaint #{complaint['id']} status: {new_status}. Priority: {complaint.get('priority_level', 'low').title()}"
            self.send_sms(user_phone, sms_body)

    def notify_department_high_priority(self, complaint):
        """Notify department about high priority complaint"""
        subject = f"URGENT: High Priority Complaint #{complaint['id']}"
        body = f"""
HIGH PRIORITY COMPLAINT ALERT

Complaint ID: {complaint['id']}
Department: {complaint['department'].title()}
Priority: {complaint.get('priority_level', 'low').title()}

Description: {complaint['text']}

Location: {complaint.get('location', 'Not specified')}
Media files: {len(complaint.get('media_files', []))} attached

Please address this complaint immediately.
"""

        # Send to department email (placeholder - would need department email mapping)
        dept_emails = {
            'roads': 'roads@city.gov',
            'sanitation': 'sanitation@city.gov',
            'water': 'water@city.gov',
            'electricity': 'electricity@city.gov',
            'parks': 'parks@city.gov',
            'illegal construction': 'building@city.gov'
        }

        dept_email = dept_emails.get(complaint['department'], 'admin@city.gov')
        self.send_email(dept_email, subject, body)

    def notify_escalation(self, complaint):
        """Notify about complaint escalation"""
        subject = f"ESCALATION: Complaint #{complaint['id']} Overdue"
        body = f"""
COMPLAINT ESCALATION ALERT

Complaint ID: {complaint['id']} has exceeded its estimated resolution time.

Department: {complaint['department'].title()}
Priority: {complaint.get('priority_level', 'low').title()}
Status: {complaint['work_order']['status']}
Estimated Time: {complaint['work_order'].get('estimated_resolution_time', 'Unknown')}

Description: {complaint['text'][:200]}...

Immediate attention required.
"""

        # Send to supervisor
        supervisor_email = 'supervisor@city.gov'
        self.send_email(supervisor_email, subject, body)

    def notify_citizen_followup(self, complaint, user_email=None, user_phone=None):
        """Send follow-up reminder to citizen"""
        subject = f"Follow-up: Complaint #{complaint['id']}"
        body = f"""
We hope your complaint has been resolved satisfactorily.

Complaint ID: {complaint['id']}
Department: {complaint['department'].title()}
Status: {complaint['work_order']['status']}

If your issue is not yet resolved, please contact us or submit a follow-up complaint.

Thank you for your patience.
"""

        if user_email:
            self.send_email(user_email, subject, body)

        if user_phone:
            sms_body = f"Follow-up on Complaint #{complaint['id']}: Status - {complaint['work_order']['status']}"
            self.send_sms(user_phone, sms_body)
    
    def notify_supervisor(self, complaint):
        """Notify supervisor about high priority or escalated complaints"""
        subject = f"URGENT: Supervisor Action Needed - Complaint #{complaint['id']}"
        body = f"""
SUPERVISOR NOTIFICATION

Complaint ID: {complaint['id']} requires immediate attention.

Department: {complaint['department'].title()}
Priority: {complaint.get('priority_level', 'low').title()}
Status: {complaint['work_order']['status']}
Time Escalated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Description: {complaint['text'][:200]}...

Please review and take appropriate action.
"""

        supervisor_email = 'supervisor@city.gov'
        self.send_email(supervisor_email, subject, body)