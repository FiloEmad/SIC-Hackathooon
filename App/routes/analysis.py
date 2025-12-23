import os
from flask import Blueprint, render_template, request, jsonify, current_app, redirect, url_for, flash
from App.extensions import db
from App.models import Patient, Diagnosis
from App.services import model_manager, gemini_service
import json

bp = Blueprint('analysis', __name__, url_prefix='/analysis')

@bp.route('/select_patient', methods=['GET'])
def select_patient():
    patients = Patient.query.all()
    return render_template('select_patient.html', patients=patients)

@bp.route('/upload/<int:patient_id>', methods=['GET', 'POST'])
def upload(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'error')
            return redirect(request.url)
            
        if file:
            filename = file.filename
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Create Diagnosis Record
            diagnosis = Diagnosis(patient_id=patient.id, file_path=filename)
            db.session.add(diagnosis)
            db.session.commit()
            
            # Run Analysis
            results = model_manager.analyze_signal(filepath)
            diagnosis.set_model_results(results)
            
            # Generate Report
            report = gemini_service.generate_report(patient, patient.history, results)
            diagnosis.ai_report = report
            
            db.session.commit()
            
            return redirect(url_for('analysis.view_result', id=diagnosis.id))

    return render_template('upload.html', patient=patient)

@bp.route('/result/<int:id>', methods=['GET', 'POST'])
def view_result(id):
    diagnosis = Diagnosis.query.get_or_404(id)
    if request.method == 'POST':
        # Update doctor notes
        diagnosis.doctor_diagnosis = request.form.get('doctor_diagnosis')
        diagnosis.doctor_notes = request.form.get('doctor_notes')
        db.session.commit()
        flash('Diagnosis updated successfully', 'success')
        return redirect(request.url)
        
    results = diagnosis.get_model_results()
    return render_template('result.html', diagnosis=diagnosis, results=results, patient=diagnosis.patient)

@bp.route('/live_process', methods=['POST'])
def live_process():
    # Placeholder for live signal processing
    # In a real app, this might receive a stream or blob
    return jsonify({"status": "received", "message": "Live signal processed"})
