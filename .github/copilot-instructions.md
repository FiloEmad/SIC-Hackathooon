# Copilot / AI Agent Instructions

This project is a small Flask application for EEG analysis and AI-assisted reporting. The goal of these instructions is to help an AI coding agent become productive quickly by highlighting architecture, key integration points, conventions, and concrete examples from the codebase.

Core architecture
- **App factory:** The Flask app is created with `create_app()` in [App/__init__.py](App/__init__.py). Use the factory when importing or running the app.
- **Database:** SQLAlchemy is used via `App/extensions.py` and models are defined in [App/models/__init__.py](App/models/__init__.py). `run.py` calls `db.create_all()` to initialize the SQLite DB (default `sqlite:///mindwave.db`).
- **Blueprints / routes:** Routes are grouped into blueprints under [App/routes/](App/routes/). Important examples:
  - `/analysis` implemented in [App/routes/analysis.py](App/routes/analysis.py) — handles uploads, runs `model_manager.analyze_signal`, stores results in `Diagnosis`, and calls `gemini_service.generate_report`.
  - Patient CRUD in [App/routes/patients.py](App/routes/patients.py).

Key services and integrations
- **ModelManager (App/services/model_manager.py):** Simulates running multiple ML models and returns a dict of `{model_name: {prediction, confidence}}`. Many parts of the app expect this shape (see `Diagnosis.set_model_results` and usage in `analysis.upload`). When changing the output shape, update consumers accordingly.
- **GeminiService (App/services/gemini_service.py):** Wraps the Google Generative AI (Gemini) client and produces a Markdown report which is converted to HTML. It requires `GEMINI_API_KEY` in environment or `Config`.
  - Call example: `gemini_service.generate_report(patient, patient.history, results)` where `results` is the dict returned from `ModelManager`.
  - The service returns HTML (uses `markdown.markdown`) and stores result in `Diagnosis.ai_report`.
- **Uploads:** Files are saved to the path configured by `Config.UPLOAD_FOLDER` (default: workspace `uploads/`). Routes save the filename in `Diagnosis.file_path` and use the full path when passing to model manager.

Project-specific conventions and patterns
- **One-to-one MedicalHistory:** `Patient.history` is a single related object (`uselist=False`). Code frequently reads `patient.history` directly.
- **Diagnosis stores JSON:** `Diagnosis.model_results_json` stores model outputs as a JSON string. Use `Diagnosis.set_model_results(dict)` and `Diagnosis.get_model_results()` to interact with it.
- **Simulated models:** `ModelManager` currently mocks predictions — treat it as the integration point where real model loading/prediction logic would be placed. Keep the same return contract to avoid breaking the UI and report generation.
- **Gemini API behavior:** The `GeminiService` will be a blocking call in current implementation; calling code (e.g., upload flow) expects synchronous behavior. If you convert it to async/queued work, update the `analysis` flow and UI accordingly.

Developer workflows / commands
- Run the app locally (development):
```bash
# Windows PowerShell example
$env:GEMINI_API_KEY = "<your-key>"
python run.py
```
- Database: `run.py` calls `db.create_all()` on startup. There are no migration scripts (Flask-Migrate) in the repo — be cautious changing models.

Files to inspect when making changes
- Routing / UI: [App/routes/analysis.py](App/routes/analysis.py), [App/routes/patients.py](App/routes/patients.py)
- Models / DB: [App/models/__init__.py](App/models/__init__.py), [App/extensions.py](App/extensions.py)
- Services: [App/services/model_manager.py](App/services/model_manager.py), [App/services/gemini_service.py](App/services/gemini_service.py)
- Configuration: [App/config.py](App/config.py)

Editing guidance for AI agents (concrete, actionable)
- When modifying model outputs, update `Diagnosis.set_model_results` and any template that reads `get_model_results()` (see [App/routes/analysis.py](App/routes/analysis.py) and [App/models/__init__.py](App/models/__init__.py)).
- If you add long-running analysis (real models or external services), prefer background processing (Celery/RQ) and change the upload flow to persist a 'processing' state in `Diagnosis` instead of blocking the request.
- For changes to the Gemini integration:
  - Ensure `GEMINI_API_KEY` remains the config entry point (see [App/config.py](App/config.py)).
  - Keep `generate_report` returning HTML or update callers and templates to accept Markdown if you change the output format.
- Templates live under `App/templates/` and expect `diagnosis` and `results` contexts in `result.html` — test UI flows after changing model/result shapes.

Examples (copy/paste snippets)
- Save analysis results and generate report (from `upload` flow):
```py
results = model_manager.analyze_signal(filepath)
diagnosis.set_model_results(results)
report = gemini_service.generate_report(patient, patient.history, results)
diagnosis.ai_report = report
db.session.commit()
```

Questions & iteration
- If any required patterns are not discoverable in code (CI, tests, deployment), tell me what you need and I will inspect additional files or update these instructions.

-- End of file
