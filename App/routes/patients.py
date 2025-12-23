from flask import Blueprint, render_template, request, redirect, url_for, flash
from App.extensions import db
from App.models import Patient, MedicalHistory

bp = Blueprint('patients', __name__, url_prefix='/patients')

@bp.route('/dashboard')
def dashboard():
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    return render_template('dashboard.html', patients=patients)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        age = request.form.get('age')
        gender = request.form.get('gender')
        contact = request.form.get('contact')
        
        # Medical History Fields (One-to-One creation)
        conditions = request.form.get('conditions')
        medications = request.form.get('medications')
        allergies = request.form.get('allergies')
        notes = request.form.get('notes')
        
        new_patient = Patient(name=name, age=age, gender=gender, contact_info=contact)
        db.session.add(new_patient)
        db.session.flush() # Get ID
        
        history = MedicalHistory(
            patient_id=new_patient.id,
            conditions=conditions, 
            medications=medications, 
            allergies=allergies, 
            notes=notes
        )
        db.session.add(history)
        db.session.commit()
        
        flash('Patient registered successfully!', 'success')
        return redirect(url_for('patients.dashboard'))
    
    return render_template('patient_register.html')

@bp.route('/<int:id>')
def view(id):
    patient = Patient.query.get_or_404(id)
    return render_template('patient_view.html', patient=patient)
