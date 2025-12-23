from App.extensions import db
from datetime import datetime
import json

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    contact_info = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    history = db.relationship('MedicalHistory', backref='patient', uselist=False, lazy=True)
    diagnoses = db.relationship('Diagnosis', backref='patient', lazy=True)

class MedicalHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    conditions = db.Column(db.Text, nullable=True) # Pre-existing conditions
    medications = db.Column(db.Text, nullable=True)
    allergies = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, nullable=True) 
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Diagnosis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    file_path = db.Column(db.String(200), nullable=False)  # Path to uploaded file
    
    # Storing results as JSON string
    model_results_json = db.Column(db.Text, nullable=True) 
    
    ai_report = db.Column(db.Text, nullable=True)
    
    # Doctor's input
    doctor_diagnosis = db.Column(db.Text, nullable=True)
    doctor_notes = db.Column(db.Text, nullable=True)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def set_model_results(self, results_dict):
        self.model_results_json = json.dumps(results_dict)

    def get_model_results(self):
        if self.model_results_json:
            return json.loads(self.model_results_json)
        return {}
