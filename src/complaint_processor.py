import json
import os
import difflib
from deep_translator import GoogleTranslator

class ComplaintProcessor:
    def __init__(self):
        # Departments
        self.departments = ['roads', 'sanitation', 'water', 'electricity', 'parks', 'illegal construction']
        
        # Keywords for each department
        self.keywords = {
            'roads': ['road', 'pothole', 'street', 'highway', 'traffic', 'asphalt', 'lane'],
            'sanitation': ['garbage', 'trash', 'waste', 'sewage', 'clean', 'dirty', 'dump'],
            'water': ['water', 'leak', 'pipe', 'supply', 'drain', 'flood', 'tap'],
            'electricity': ['power', 'electric', 'light', 'outage', 'wire', 'pole', 'bulb'],
            'parks': ['park', 'grass', 'tree', 'bench', 'playground', 'garden'],
            'illegal construction': ['building', 'construct', 'illegal', 'unauthorized', 'demolish']
        }
        
        # Emergency keywords
        self.emergency_keywords = ['fallen electric wires', 'burst water pipelines', 'fire hazards', 'emergency', 'urgent', 'danger']
        
        # Statuses
        self.statuses = ['Complaint received', 'Work assigned', 'In progress', 'Completed']
        
        # Estimated resolution times
        self.resolution_times = {
            'high': '24 hours',
            'medium': '3 days',
            'low': '7 days'
        }
        
        # Supported languages
        self.supported_languages = ['en', 'hi', 'mr']
        
        # In-memory storage for complaints (for demo, use a list)
        self.complaints = []
        
        # Load existing complaints if any
        self.load_complaints()
    
    def load_complaints(self):
        if os.path.exists('complaints.json'):
            with open('complaints.json', 'r') as f:
                self.complaints = json.load(f)
                # Ensure all complaints have required fields for backward compatibility
                for complaint in self.complaints:
                    if 'priority_level' not in complaint:
                        # Assign priority level based on existing priority score
                        priority = complaint.get('priority', 1)
                        if priority >= 8:
                            complaint['priority_level'] = 'high'
                        elif priority >= 5:
                            complaint['priority_level'] = 'medium'
                        else:
                            complaint['priority_level'] = 'low'
                    if 'acknowledgement' not in complaint:
                        complaint['acknowledgement'] = f"Thank you for your complaint. It has been forwarded to the {complaint.get('department', 'relevant').title()} Department."
                    if 'translated_text' not in complaint:
                        complaint['translated_text'] = complaint.get('text', '')
                    if 'location' not in complaint:
                        complaint['location'] = None
                    if 'media_files' not in complaint:
                        complaint['media_files'] = []
                    if 'is_emergency' not in complaint:
                        complaint['is_emergency'] = False
                    if 'related_to' not in complaint:
                        complaint['related_to'] = None
                    if 'feedback' not in complaint:
                        complaint['feedback'] = None
                    # Update work_order structure if needed
                    if 'work_order' in complaint and 'estimated_resolution_time' not in complaint['work_order']:
                        complaint['work_order']['estimated_resolution_time'] = self.get_estimated_resolution_time(complaint.get('priority_level', 'low'))
                    if 'work_order' in complaint and 'priority_level' not in complaint['work_order']:
                        complaint['work_order']['priority_level'] = complaint.get('priority_level', 'low')
                    if 'work_order' in complaint and 'location' not in complaint['work_order']:
                        complaint['work_order']['location'] = complaint.get('location')
                    if 'work_order' in complaint and 'suggested_action' not in complaint['work_order']:
                        complaint['work_order']['suggested_action'] = f"Investigate and resolve the reported {complaint.get('department', 'issue')}."
                    if 'work_order' in complaint and 'created_at' not in complaint['work_order']:
                        complaint['work_order']['created_at'] = '2026-04-24'  # Current date
    
    def save_complaints(self):
        with open('complaints.json', 'w') as f:
            json.dump(self.complaints, f, indent=4)
    
    def translate_complaint(self, text, source_lang='auto'):
        try:
            translated = GoogleTranslator(source=source_lang, target='en').translate(text)
            return translated
        except:
            return text  # Fallback to original if translation fails
    
    def categorize_complaint(self, text):
        text_lower = text.lower()
        scores = {}
        for dept, words in self.keywords.items():
            score = sum(1 for word in words if word in text_lower)
            scores[dept] = score
        # Return department with highest score, or default to roads
        best_dept = max(scores, key=scores.get)
        if scores[best_dept] == 0:
            best_dept = 'roads'  # default
        return best_dept
    
    def check_duplicate(self, text, location=None, threshold=0.8, location_threshold=0.01):
        """Check for duplicate complaints with location awareness
        
        Args:
            text: Complaint text to check
            location: [lat, lng] coordinates (optional)
            threshold: Text similarity threshold (default 0.8 = 80%)
            location_threshold: Location proximity in degrees (default 0.01 ≈ 1km)
        
        Returns:
            (is_duplicate, similar_complaint, complainant_count)
        """
        if not self.complaints:
            return False, None, 1
        
        # Check similarity with existing
        for complaint in self.complaints:
            similarity = difflib.SequenceMatcher(None, text.lower(), complaint['text'].lower()).ratio()
            
            # If text is similar
            if similarity > threshold:
                # If location is provided, also check proximity
                if location and complaint.get('location'):
                    comp_lat, comp_lng = complaint['location']
                    location_lat, location_lng = location
                    
                    # Calculate distance in degrees
                    lat_diff = abs(location_lat - comp_lat)
                    lng_diff = abs(location_lng - comp_lng)
                    
                    # Check if within threshold
                    if lat_diff <= location_threshold and lng_diff <= location_threshold:
                        # Increment complainant count
                        if 'complainant_count' not in complaint:
                            complaint['complainant_count'] = 1
                        complaint['complainant_count'] += 1
                        return True, complaint, complaint['complainant_count']
                elif not complaint.get('location') and not location:
                    # Both have no location, treat as duplicate
                    if 'complainant_count' not in complaint:
                        complaint['complainant_count'] = 1
                    complaint['complainant_count'] += 1
                    return True, complaint, complaint['complainant_count']
        
        return False, None, 1
    
    def assign_priority(self, text, department):
        # Enhanced priority scoring system
        severity_keywords = {
            'high': ['accident', 'fire', 'open manhole', 'fallen wires', 'burst pipe', 'danger', 'emergency', 'hazard'],
            'medium': ['broken', 'damaged', 'leak', 'flood', 'power outage', 'traffic jam', 'inconvenience', 'dirty'],
            'low': ['minor', 'small', 'cosmetic', 'flickering', 'slow']
        }
        
        # Risk level keywords
        risk_keywords = {
            'high': ['accident', 'fire', 'hazard', 'danger', 'emergency'],
            'medium': ['flood', 'power outage', 'traffic', 'leak'],
            'low': ['cosmetic', 'minor', 'small']
        }
        
        text_lower = text.lower()
        
        # Determine severity level
        severity_level = 'low'
        for level, words in severity_keywords.items():
            if any(word in text_lower for word in words):
                severity_level = level
                break
        
        # Determine risk level
        risk_level = 'low'
        for level, words in risk_keywords.items():
            if any(word in text_lower for word in words):
                risk_level = level
                break
        
        # Count affected residents
        affected = 1  # Default
        if 'many' in text_lower or 'community' in text_lower or 'neighborhood' in text_lower:
            affected = 10
        elif 'several' in text_lower or 'group' in text_lower:
            affected = 5
        
        # Count number of similar complaints (for this department)
        similar_count = sum(1 for c in self.complaints if c['department'] == department)
        
        # Calculate priority score
        severity_score = {'high': 3, 'medium': 2, 'low': 1}[severity_level]
        risk_score = {'high': 3, 'medium': 2, 'low': 1}[risk_level]
        affected_score = min(affected, 10)  # Cap at 10
        volume_score = min(similar_count, 5)  # Cap at 5
        
        total_score = severity_score * 2 + risk_score * 1.5 + affected_score * 0.5 + volume_score * 0.5
        
        # Determine final priority level
        if total_score >= 8:
            priority_level = 'high'
        elif total_score >= 5:
            priority_level = 'medium'
        else:
            priority_level = 'low'
        
        return int(total_score), priority_level
        for level, words in severity_keywords.items():
            if any(word in text.lower() for word in words):
                if level == 'high':
                    severity = 3
                    priority_level = 'high'
                elif level == 'medium':
                    severity = 2
                    priority_level = 'medium'
                break
        
        # Priority = severity * affected
        priority = severity * affected
        
        return priority, priority_level
    
    def get_estimated_resolution_time(self, priority_level):
        return self.resolution_times.get(priority_level, '7 days')
    
    def draft_acknowledgement(self, complaint_text, department, priority, estimated_time, priority_level):
        # Enhanced automated acknowledgement system
        department_names = {
            'roads': 'Roads Department',
            'sanitation': 'Sanitation Department',
            'water': 'Water Supply Department',
            'electricity': 'Electricity Department',
            'parks': 'Parks and Gardens Department',
            'illegal construction': 'Building Control Department'
        }
        
        dept_name = department_names.get(department, f'{department.title()} Department')
        
        priority_icons = {
            'high': '🔴 High Priority',
            'medium': '🟡 Medium Priority',
            'low': '🟢 Low Priority'
        }
        
        priority_display = priority_icons.get(priority_level, priority_level.title())
        
        template = f"Thank you for your complaint. It has been registered and forwarded to the {dept_name}. Priority: {priority_display}. Estimated resolution time: {estimated_time}. We will address this issue promptly."
        
        return template
    
    def generate_work_order(self, complaint_text, department, priority, estimated_time, location=None, priority_level='low'):
        # Enhanced work order generation
        suggested_actions = {
            'roads': {
                'high': 'Immediate inspection and repair of road hazards',
                'medium': 'Schedule road maintenance within 3 days',
                'low': 'Plan road resurfacing in upcoming maintenance cycle'
            },
            'sanitation': {
                'high': 'Emergency waste removal and sanitation cleanup',
                'medium': 'Regular garbage collection and area cleaning',
                'low': 'Monitor and maintain cleanliness standards'
            },
            'water': {
                'high': 'Urgent pipe repair and water supply restoration',
                'medium': 'Leak inspection and repair scheduling',
                'low': 'Routine water system maintenance'
            },
            'electricity': {
                'high': 'Emergency electrical hazard removal and power restoration',
                'medium': 'Electrical system inspection and repair',
                'low': 'Regular electrical maintenance checks'
            },
            'parks': {
                'high': 'Immediate safety hazard removal in park area',
                'medium': 'Park maintenance and landscaping work',
                'low': 'Routine park upkeep and beautification'
            },
            'illegal construction': {
                'high': 'Immediate inspection and enforcement action',
                'medium': 'Building permit verification and follow-up',
                'low': 'Regular monitoring of construction activities'
            }
        }
        
        action = suggested_actions.get(department, {}).get(priority_level, 'Investigate and resolve the reported issue')
        
        work_order = {
            'id': len(self.complaints) + 1,
            'complaint': complaint_text,
            'department': department,
            'priority': priority,
            'priority_level': priority_level,
            'status': 'Complaint received',
            'estimated_resolution_time': estimated_time,
            'location': location,
            'suggested_action': action,
            'assigned_to': None,
            'notes': '',
            'created_at': '2026-04-24'  # Current date
        }
        return work_order
    
    def update_status(self, complaint_id, new_status):
        for complaint in self.complaints:
            if complaint['id'] == complaint_id:
                if new_status in self.statuses:
                    complaint['work_order']['status'] = new_status
                    self.save_complaints()
                    return True
        return False
    
    def get_complaint_status(self, complaint_id):
        for complaint in self.complaints:
            if complaint['id'] == complaint_id:
                return complaint
        return None
    
    def is_emergency(self, text):
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.emergency_keywords)
    
    # Analytics and Escalation Methods
    def get_department_metrics(self):
        """Get performance metrics for each department"""
        metrics = {}
        for dept in self.departments:
            dept_complaints = [c for c in self.complaints if c['department'] == dept]
            total = len(dept_complaints)
            completed = len([c for c in dept_complaints if c['work_order']['status'] == 'Completed'])
            high_priority = len([c for c in dept_complaints if c.get('priority_level') == 'high'])
            avg_resolution_time = self._calculate_avg_resolution_time(dept_complaints)
            
            metrics[dept] = {
                'total_complaints': total,
                'completed': completed,
                'completion_rate': (completed / total * 100) if total > 0 else 0,
                'high_priority': high_priority,
                'avg_resolution_time': avg_resolution_time
            }
        return metrics
    
    def get_complaint_trends(self, days=30):
        """Get complaint trends over time"""
        from datetime import datetime, timedelta
        trends = {}
        
        # This is a simplified version - in real implementation, you'd use actual timestamps
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            trends[date] = len([c for c in self.complaints if c.get('work_order', {}).get('created_at', '').startswith(date[:7])])
        
        return trends
    
    def get_hotspots(self):
        """Get complaint hotspots based on location"""
        hotspots = {}
        for complaint in self.complaints:
            location = complaint.get('location')
            if location:
                key = f"{location[0]:.2f},{location[1]:.2f}"
                if key not in hotspots:
                    hotspots[key] = {'count': 0, 'complaints': []}
                hotspots[key]['count'] += 1
                hotspots[key]['complaints'].append(complaint['id'])
        
        # Return top hotspots
        return sorted(hotspots.items(), key=lambda x: x[1]['count'], reverse=True)[:10]
    
    def check_escalation_needed(self):
        """Check for complaints that need escalation (overdue complaints)"""
        from datetime import datetime, timedelta
        escalated = []
        
        # Resolution time map
        time_hours = {
            'high': 24,      # 1 day
            'medium': 72,    # 3 days
            'low': 168       # 7 days
        }
        
        for complaint in self.complaints:
            # Skip if already completed or escalated
            if complaint['work_order']['status'] == 'Completed':
                continue
            if complaint['work_order'].get('escalated', False):
                continue
            
            # Get creation time
            created_at = complaint.get('work_order', {}).get('created_at', datetime.now().strftime('%Y-%m-%d'))
            priority_level = complaint.get('priority_level', 'low')
            
            # Calculate if overdue
            try:
                created_date = datetime.strptime(created_at, '%Y-%m-%d')
                hours_allowed = time_hours.get(priority_level, 168)
                deadline = created_date + timedelta(hours=hours_allowed)
                
                if datetime.now() > deadline:
                    escalated.append(complaint)
            except:
                pass
        
        return escalated
    
    def get_resolution_time_analytics(self):
        """Get resolution time analytics"""
        completed_complaints = [c for c in self.complaints if c['work_order']['status'] == 'Completed']
        
        if not completed_complaints:
            return {'avg_resolution_days': 0, 'fastest': 0, 'slowest': 0}
        
        # Simplified - in real implementation, calculate actual time differences
        resolution_times = [7] * len(completed_complaints)  # Mock data
        
        return {
            'avg_resolution_days': sum(resolution_times) / len(resolution_times),
            'fastest': min(resolution_times),
            'slowest': max(resolution_times),
            'total_completed': len(completed_complaints)
        }
    
    def _calculate_avg_resolution_time(self, complaints):
        """Helper method to calculate average resolution time"""
        completed = [c for c in complaints if c['work_order']['status'] == 'Completed']
        if not completed:
            return 0
        # Mock calculation - in real implementation, use actual timestamps
        return len(completed) * 5  # Mock average days
    
    def add_feedback(self, complaint_id, rating, comment):
        for complaint in self.complaints:
            if complaint['id'] == complaint_id:
                complaint['feedback'] = {'rating': rating, 'comment': comment}
                self.save_complaints()
                return True
        return False
    
    def get_nearby_complaints(self, lat, lng, radius=1.0):
        # Simple distance calculation (in km, approximate)
        nearby = []
        for complaint in self.complaints:
            if 'location' in complaint and complaint['location']:
                comp_lat, comp_lng = complaint['location']
                distance = ((lat - comp_lat)**2 + (lng - comp_lng)**2)**0.5 * 111  # rough km
                if distance <= radius:
                    nearby.append(complaint)
        return nearby
    
    def process_complaint(self, complaint_text, language='en', location=None, media_files=None, is_emergency=False):
        # Check if language is supported
        if language not in self.supported_languages:
            language = 'en'
        
        # Translate if not English
        if language != 'en':
            translated_text = self.translate_complaint(complaint_text, language)
        else:
            translated_text = complaint_text
        
        # Check for emergency
        if not is_emergency:
            is_emergency = self.is_emergency(translated_text)
        
        # Categorize
        department = self.categorize_complaint(translated_text)
        
        # Check duplicate with location awareness
        is_duplicate, similar_complaint, complainant_count = self.check_duplicate(translated_text, location)
        related_to = None
        if is_duplicate:
            related_to = similar_complaint['id']
            similar_complaint['complainant_count'] = complainant_count
            similar_complaint['related_to'] = similar_complaint.get('related_to') or similar_complaint['id']
            self.save_complaints()

            work_order = similar_complaint['work_order']
            priority = similar_complaint['priority']
            priority_level = similar_complaint['priority_level']
            estimated_time = similar_complaint['work_order'].get('estimated_resolution_time', self.get_estimated_resolution_time(priority_level))
            ack_message = self.draft_acknowledgement(complaint_text, department, priority, estimated_time, priority_level)
            ack_message += f" (This issue has been reported by {complainant_count} people in your area)"

            response = {
                'duplicate': True,
                'department': department,
                'priority': priority,
                'priority_level': priority_level,
                'work_order': work_order,
                'complaint_id': similar_complaint['id'],
                'is_emergency': is_emergency,
                'complainant_count': complainant_count,
                'related_complaint_id': similar_complaint['id'],
                'message': f'This issue has already been reported; your report is linked to the existing work order. ({complainant_count} people have reported this issue)'
            }
            return response
        
        # Assign priority - emergency gets high priority
        if is_emergency:
            priority_level = 'high'
            priority = 30  # High base
        else:
            priority, priority_level = self.assign_priority(translated_text, department)

        # Get estimated time
        estimated_time = self.get_estimated_resolution_time(priority_level)

        # Draft acknowledgement
        ack_message = self.draft_acknowledgement(complaint_text, department, priority, estimated_time, priority_level)

        # Generate work order
        work_order = self.generate_work_order(complaint_text, department, priority, estimated_time, location, priority_level)

        # Store complaint
        complaint_data = {
            'id': len(self.complaints) + 1,
            'text': complaint_text,
            'translated_text': translated_text,
            'department': department,
            'priority': priority,
            'priority_level': priority_level,
            'work_order': work_order,
            'location': location,
            'media_files': media_files or [],
            'is_emergency': is_emergency,
            'related_to': None,
            'feedback': None,
            'acknowledgement': ack_message,
            'complainant_count': 1
        }
        self.complaints.append(complaint_data)
        self.save_complaints()
        
        response = {
            'duplicate': False,
            'department': department,
            'priority': priority,
            'priority_level': priority_level,
            'work_order': work_order,
            'complaint_id': complaint_data['id'],
            'is_emergency': is_emergency,
            'complainant_count': 1,
            'estimated_resolution_time': estimated_time,
            'acknowledgement': ack_message
        }

        return response