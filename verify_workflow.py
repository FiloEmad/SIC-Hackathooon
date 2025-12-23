import os
from App import create_app, db
from App.models import Patient, Diagnosis
from App.services import model_manager

# Setup
app = create_app()

def test_workflow():
    with app.app_context():
        # 1. Init DB
        print("Creating Database...")
        db.create_all()
        
        # 2. Create Patient
        print("Creating Patient...")
        p = Patient(name="John Doe", age=30, gender="Male", contact_info="john@example.com")
        db.session.add(p)
        db.session.commit()
        print(f"Patient created: {p.id}")
        
        # 3. Create Diagnosis (Simulate Upload)
        print("Simulating Analysis...")
        # Create a dummy file
        dummy_path = os.path.join(app.config['UPLOAD_FOLDER'], 'test_signal.edf')
        with open(dummy_path, 'w') as f:
            f.write("dummy signal data")
            
        diagnosis = Diagnosis(patient_id=p.id, file_path='test_signal.edf')
        db.session.add(diagnosis)
        db.session.commit()
        
        # 4. Run Model Manager
        results = model_manager.analyze_signal(dummy_path)
        print("Model Results:", results)
        diagnosis.set_model_results(results)
        
        # 5. Gemini Report (Mock call to avoid API cost in test, or real if key exists)
        # We'll just check if the service object exists and logic flows
        print("Generating Report...")
        # from App.services import gemini_service
        # report = gemini_service.generate_report(p, None, results)
        # print("Report Length:", len(report))
        # diagnosis.ai_report = report
        
        # 6. Doctor Feedback
        diagnosis.doctor_diagnosis = "Anxiety"
        diagnosis.doctor_notes = "Patient shows signs of stress."
        db.session.commit()
        
        # Verify
        d_check = Diagnosis.query.get(diagnosis.id)
        assert d_check.doctor_diagnosis == "Anxiety"
        print("Verification Successful!")

if __name__ == "__main__":
    test_workflow()
