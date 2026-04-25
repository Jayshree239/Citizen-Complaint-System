from flask import Flask, request, jsonify, render_template, redirect, url_for, send_from_directory
import json
import os
from werkzeug.utils import secure_filename
from src.complaint_processor import ComplaintProcessor

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize the complaint processor
processor = ComplaintProcessor()

@app.route('/')
def index():
    return render_template('index.html', complaints=processor.complaints)

@app.route('/submit_complaint', methods=['POST'])
def submit_complaint():
    complaint_text = request.form.get('complaint')
    language = request.form.get('language', 'en')
    location_lat = request.form.get('location_lat')
    location_lng = request.form.get('location_lng')
    is_emergency = request.form.get('emergency') == 'true'
    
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
    
    return jsonify(result)

@app.route('/emergency', methods=['POST'])
def emergency_complaint():
    complaint_text = request.form.get('complaint', 'Emergency situation reported')
    language = request.form.get('language', 'en')
    location_lat = request.form.get('location_lat')
    location_lng = request.form.get('location_lng')
    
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
    
    return jsonify(result)

@app.route('/track_complaint/<int:complaint_id>')
def track_complaint(complaint_id):
    complaint = processor.get_complaint_status(complaint_id)
    lang = request.args.get('lang', 'en')
    if complaint:
        return render_template('track.html', complaint=complaint, lang=lang)
    else:
        return render_template('track.html', error="Complaint not found", lang=lang)

@app.route('/feedback/<int:complaint_id>', methods=['GET', 'POST'])
def feedback(complaint_id):
    lang = request.args.get('lang', 'en')
    if request.method == 'POST':
        rating = request.form.get('rating')
        comment = request.form.get('comment')
        if processor.add_feedback(complaint_id, rating, comment):
            return redirect(url_for('track_complaint', complaint_id=complaint_id, lang=lang))
        else:
            return render_template('feedback.html', complaint_id=complaint_id, error="Complaint not found", lang=lang)
    return render_template('feedback.html', complaint_id=complaint_id, lang=lang)

@app.route('/map')
def complaint_map():
    complaints = [c for c in processor.complaints if c.get('location')]
    lang = request.args.get('lang', 'en')
    return render_template('map.html', complaints=complaints, lang=lang)

@app.route('/update_status', methods=['POST'])
def update_status():
    data = request.get_json()
    complaint_id = data.get('id')
    new_status = data.get('status')
    
    if processor.update_status(complaint_id, new_status):
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'error': 'Invalid ID or status'}), 400

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)