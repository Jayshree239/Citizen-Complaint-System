let recognition;
let isRecording = false;
let currentLocation = null;
let map = null;
let marker = null;

// Load user contact info from localStorage
function loadUserContactInfo() {
    const userEmailField = document.getElementById('user-email');
    const userPhoneField = document.getElementById('user-phone');
    const userEmail = localStorage.getItem('userEmail');
    const userPhone = localStorage.getItem('userPhone');
    if (userEmailField && userEmail) userEmailField.value = userEmail;
    if (userPhoneField && userPhone) userPhoneField.value = userPhone;
}

// Save user contact info to localStorage
function saveUserContactInfo() {
    const userEmailField = document.getElementById('user-email');
    const userPhoneField = document.getElementById('user-phone');
    if (!userEmailField && !userPhoneField) return;
    const userEmail = userEmailField ? userEmailField.value : '';
    const userPhone = userPhoneField ? userPhoneField.value : '';
    if (userEmail) localStorage.setItem('userEmail', userEmail);
    if (userPhone) localStorage.setItem('userPhone', userPhone);
}

// Translations object
const translations = {
    en: {
        title: "Citizen Complaint System",
        emergencyBtn: "🚨 Emergency Mode",
        languageLabel: "Select Language:",
        complaintPlaceholder: "Describe your complaint...",
        voiceBtn: "🎤 Record Voice",
        locationBtn: "📍 Get Location",
        uploadLabel: "📎 Attach Photos/Videos",
        submitBtn: "Submit Complaint",
        resultTitle: "Result",
        department: "Department:",
        priority: "Priority:",
        estimatedTime: "Estimated Resolution Time:",
        acknowledgement: "Acknowledgement:",
        workOrderId: "Work Order ID:",
        emergency: "EMERGENCY COMPLAINT",
        duplicateLabel: "Duplicate Complaint:",
        relatedTo: "Related Complaint ID:",
        trackTitle: "Track Your Complaint",
        trackPlaceholder: "Enter Complaint ID",
        trackBtn: "Track",
        mapLink: "View Nearby Complaints Map",
        allComplaintsTitle: "All Submitted Complaints",
        idLabel: "ID",
        department: "Department",
        status: "Status",
        complaint: "Complaint",
        noComplaints: "No complaints have been submitted yet."
    },
    hi: {
        title: "नागरिक शिकायत प्रणाली",
        emergencyBtn: "🚨 आपातकालीन मोड",
        languageLabel: "भाषा चुनें:",
        complaintPlaceholder: "अपनी शिकायत का वर्णन करें...",
        voiceBtn: "🎤 आवाज रिकॉर्ड करें",
        locationBtn: "📍 स्थान प्राप्त करें",
        uploadLabel: "📎 फोटो/वीडियो संलग्न करें",
        submitBtn: "शिकायत दर्ज करें",
        resultTitle: "परिणाम",
        department: "विभाग:",
        priority: "प्राथमिकता:",
        estimatedTime: "अनुमानित समाधान समय:",
        acknowledgement: "स्वीकारोक्ति:",
        workOrderId: "कार्य आदेश आईडी:",
        emergency: "आपातकालीन शिकायत",
        duplicateLabel: "डुप्लिकेट शिकायत:",
        relatedTo: "संबंधित शिकायत आईडी:",
        trackTitle: "अपनी शिकायत ट्रैक करें",
        trackPlaceholder: "शिकायत आईडी दर्ज करें",
        trackBtn: "ट्रैक करें",
        mapLink: "आस-पास की शिकायतों का नक्शा देखें",
        allComplaintsTitle: "सभी प्रस्तुत शिकायतें",
        idLabel: "आईडी",
        department: "विभाग",
        status: "स्थिति",
        complaint: "शिकायत",
        noComplaints: "अभी तक कोई शिकायत दर्ज नहीं की गई है।"
    },
    mr: {
        title: "नागरिक तक्रार प्रणाली",
        emergencyBtn: "🚨 आणीबाणी मोड",
        languageLabel: "भाषा निवडा:",
        complaintPlaceholder: "तुमची तक्रार वर्णन करा...",
        voiceBtn: "🎤 आवाज रेकॉर्ड करा",
        locationBtn: "📍 स्थान मिळवा",
        uploadLabel: "📎 फोटो/व्हिडिओ जोडा",
        submitBtn: "तक्रार सबमिट करा",
        resultTitle: "परिणाम",
        department: "विभाग:",
        priority: "प्राधान्य:",
        estimatedTime: "अंदाजे निराकरण वेळ:",
        acknowledgement: "पुष्टीकरण:",
        workOrderId: "कार्य आदेश आयडी:",
        emergency: "आणीबाणी तक्रार",
        duplicateLabel: "निकालिकृत तक्रार:",
        relatedTo: "संबंधित तक्रार आयडी:",
        trackTitle: "तुमची तक्रार ट्रॅक करा",
        trackPlaceholder: "तक्रार आयडी टाका",
        trackBtn: "ट्रॅक करा",
        mapLink: "जवळच्या तक्रारींचा नकाशा पहा",
        allComplaintsTitle: "सर्व सादर केलेल्या तक्रारी",
        idLabel: "आयडी",
        department: "विभाग",
        status: "स्थिती",
        complaint: "तक्रार",
        noComplaints: "अद्याप कोणतीही तक्रार सादर केलेली नाही."
    }
};

// Function to update UI language
function updateUILanguage(lang) {
    const t = translations[lang];
    document.querySelector('h1').textContent = t.title;
    document.getElementById('emergency-btn').textContent = t.emergencyBtn;
    document.getElementById('complaint-text').placeholder = t.complaintPlaceholder;
    document.getElementById('voice-btn').textContent = t.voiceBtn;
    document.getElementById('location-btn').textContent = t.locationBtn;
    document.querySelector('.upload-label').textContent = t.uploadLabel;
    document.querySelector('button[type="submit"]').textContent = t.submitBtn;
    document.querySelector('#result h2').textContent = t.resultTitle;
    document.querySelector('#track-section h2').textContent = t.trackTitle;
    document.getElementById('track-id').placeholder = t.trackPlaceholder;
    document.querySelector('#track-section button').textContent = t.trackBtn;
    document.getElementById('map-link').textContent = t.mapLink;
    document.getElementById('map-link').href = `/map?lang=${lang}`;
    document.querySelector('label[for="language-select"]').textContent = t.languageLabel;
    document.querySelector('.complaint-list h2').textContent = t.allComplaintsTitle;
    document.querySelectorAll('.complaint-list th[data-translate]').forEach(el => {
        const key = el.dataset.translate;
        if (t[key]) el.textContent = t[key];
    });
    document.querySelectorAll('.track-link').forEach(link => {
        const href = link.getAttribute('href').split('?')[0];
        link.setAttribute('href', `${href}?lang=${lang}`);
        if (t.trackBtn) link.textContent = t.trackBtn;
    });
    document.querySelectorAll('[data-translate="noComplaints"]').forEach(el => {
        if (t.noComplaints) el.textContent = t.noComplaints;
    });
    
    // Update result content if exists
    const resultDiv = document.getElementById('result');
    if (resultDiv.style.display !== 'none') {
        const content = document.getElementById('result-content');
        // Re-render result with new language
        const resultData = JSON.parse(resultDiv.dataset.result || '{}');
        if (resultData.duplicate) {
            content.innerHTML = `
                <p><strong>${t.duplicateLabel}</strong> ${resultData.message}</p>
                <p><strong>${t.department}</strong> ${resultData.department}</p>
                <p><strong>${t.priority}</strong> <span class="priority-${resultData.priority_level}">${resultData.priority_level.charAt(0).toUpperCase() + resultData.priority_level.slice(1)}</span></p>
                <p><strong>${t.workOrderId}</strong> ${resultData.work_order.id}</p>
            `;
        } else if (resultData.department) {
            content.innerHTML = `
                <p><strong>${t.department}</strong> ${resultData.department}</p>
                <p><strong>${t.priority}</strong> <span class="priority-${resultData.priority_level}">${resultData.priority_level.charAt(0).toUpperCase() + resultData.priority_level.slice(1)}</span></p>
                <p><strong>${t.estimatedTime}</strong> ${resultData.estimated_resolution_time}</p>
                <p><strong>${t.acknowledgement}</strong> ${resultData.acknowledgement}</p>
                <p><strong>${t.workOrderId}</strong> ${resultData.work_order.id}</p>
                ${resultData.is_emergency ? '<p style="color: red;"><strong>' + t.emergency + '</strong></p>' : ''}
            `;
        }
    }
}

// Initialize UI language and user contact info on page load
document.addEventListener('DOMContentLoaded', function() {
    const initialLang = document.getElementById('language-select').value;
    updateUILanguage(initialLang);
    loadUserContactInfo();
});

// Event listener for language change
document.getElementById('language-select').addEventListener('change', function() {
    const selectedLang = this.value;
    updateUILanguage(selectedLang);
    
    // Update speech recognition language
    if (recognition) {
        recognition.lang = selectedLang === 'hi' ? 'hi-IN' : 
                          selectedLang === 'mr' ? 'mr-IN' : 'en-US';
    }
});

document.getElementById('complaint-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const formData = new FormData();
    formData.append('complaint', document.getElementById('complaint-text').value);
    formData.append('language', document.getElementById('language-select').value);
    if (currentLocation) {
        formData.append('location_lat', currentLocation[0]);
        formData.append('location_lng', currentLocation[1]);
    }
    
    const mediaFiles = document.getElementById('media-upload').files;
    for (let i = 0; i < mediaFiles.length; i++) {
        formData.append('media', mediaFiles[i]);
    }

    // Add user contact info if available
    const userEmail = localStorage.getItem('userEmail');
    const userPhone = localStorage.getItem('userPhone');
    if (userEmail) formData.append('user_email', userEmail);
    if (userPhone) formData.append('user_phone', userPhone);
    
    fetch('/submit_complaint', {
        method: 'POST',
        body: formData,
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('result');
        const resultContent = document.getElementById('result-content');
        const trackSection = document.getElementById('track-section');
        
        // Store result data for language switching
        resultDiv.dataset.result = JSON.stringify(data);
        
        const lang = document.getElementById('language-select').value;
        const t = translations[lang];
        if (data.duplicate) {
            let duplicateHtml = `
                <p><strong>${t.duplicateLabel}</strong> ${data.message}</p>
                <p><strong>${t.department}</strong> ${data.department}</p>
                <p><strong>${t.priority}</strong> <span class="priority-${data.priority_level}">${data.priority_level.charAt(0).toUpperCase() + data.priority_level.slice(1)}</span></p>
                <p><strong>${t.workOrderId}</strong> ${data.work_order.id}</p>
            `;
            if (data.related_complaint_id) {
                duplicateHtml += `<p><strong>${t.relatedTo}</strong> ${data.related_complaint_id}</p>`;
            }
            resultContent.innerHTML = duplicateHtml;
        } else {
            resultContent.innerHTML = `
                <p><strong>${t.department}</strong> ${data.department}</p>
                <p><strong>${t.priority}</strong> <span class="priority-${data.priority_level}">${data.priority_level.charAt(0).toUpperCase() + data.priority_level.slice(1)}</span></p>
                <p><strong>${t.estimatedTime}</strong> ${data.estimated_resolution_time}</p>
                <p><strong>${t.acknowledgement}</strong> ${data.acknowledgement}</p>
                <p><strong>${t.workOrderId}</strong> ${data.work_order.id}</p>
                ${data.is_emergency ? '<p style="color: red;"><strong>' + t.emergency + '</strong></p>' : ''}
            `;
        }
        
        resultDiv.style.display = 'block';
        trackSection.style.display = 'block';
    })
    .catch(error => {
        console.error('Error:', error);
        alert('An error occurred. Please try again.');
    });
});

// Emergency Button
document.getElementById('emergency-btn').addEventListener('click', function() {
    if (confirm('This will submit an emergency complaint. Are you sure?')) {
        const formData = new FormData();
        formData.append('complaint', 'Emergency situation reported');
        formData.append('language', document.getElementById('language-select').value);
        formData.append('emergency', 'true');
        if (currentLocation) {
            formData.append('location_lat', currentLocation[0]);
            formData.append('location_lng', currentLocation[1]);
        }
        
        fetch('/emergency', {
            method: 'POST',
            body: formData,
        })
        .then(response => response.json())
        .then(data => {
            alert(`Emergency complaint submitted! ID: ${data.work_order.id}`);
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Emergency submission failed. Please try again.');
        });
    }
});

// Voice Recording
document.getElementById('voice-btn').addEventListener('click', function() {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        alert('Speech recognition not supported in this browser.');
        return;
    }
    
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.lang = document.getElementById('language-select').value === 'hi' ? 'hi-IN' : 
                      document.getElementById('language-select').value === 'mr' ? 'mr-IN' : 'en-US';
    recognition.continuous = false;
    recognition.interimResults = false;
    
    recognition.onstart = function() {
        isRecording = true;
        document.getElementById('voice-status').textContent = 'Recording...';
        document.getElementById('voice-btn').textContent = '⏹️ Stop Recording';
    };
    
    recognition.onresult = function(event) {
        const transcript = event.results[0][0].transcript;
        document.getElementById('complaint-text').value += ' ' + transcript;
    };
    
    recognition.onend = function() {
        isRecording = false;
        document.getElementById('voice-status').textContent = '';
        document.getElementById('voice-btn').textContent = '🎤 Record Voice';
    };
    
    if (isRecording) {
        recognition.stop();
    } else {
        recognition.start();
    }
});

// Location Detection
document.getElementById('location-btn').addEventListener('click', function() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            currentLocation = [position.coords.latitude, position.coords.longitude];
            document.getElementById('location-display').textContent = 
                `Location: ${currentLocation[0].toFixed(6)}, ${currentLocation[1].toFixed(6)}`;
            
            // Show map
            showMap(currentLocation[0], currentLocation[1]);
        }, function(error) {
            alert('Error getting location: ' + error.message);
        });
    } else {
        alert('Geolocation is not supported by this browser.');
    }
});

function showMap(lat, lng) {
    const mapDiv = document.getElementById('map');
    mapDiv.style.display = 'block';
    
    if (map) {
        map.remove();
    }
    
    map = L.map('map').setView([lat, lng], 15);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);
    
    marker = L.marker([lat, lng], {draggable: true}).addTo(map);
    marker.on('dragend', function(event) {
        const position = event.target.getLatLng();
        currentLocation = [position.lat, position.lng];
        document.getElementById('location-display').textContent = 
            `Location: ${currentLocation[0].toFixed(6)}, ${currentLocation[1].toFixed(6)}`;
    });
}

// Media Upload Preview
document.getElementById('media-upload').addEventListener('change', function(e) {
    const preview = document.getElementById('media-preview');
    preview.innerHTML = '';
    
    for (let file of e.target.files) {
        const reader = new FileReader();
        reader.onload = function(e) {
            if (file.type.startsWith('image/')) {
                preview.innerHTML += `<img src="${e.target.result}" alt="${file.name}">`;
            } else if (file.type.startsWith('video/')) {
                preview.innerHTML += `<video controls><source src="${e.target.result}" type="${file.type}"></video>`;
            }
        };
        reader.readAsDataURL(file);
    }
});

function trackComplaint() {
    const id = document.getElementById('track-id').value;
    if (id) {
        const lang = document.getElementById('language-select').value;
        window.location.href = `/track_complaint/${id}?lang=${lang}`;
    }
}