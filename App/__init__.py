from flask import Flask
from .config import Config
from .extensions import db
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Flask extensions
    db.init_app(app)

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register Blueprints
    from .routes import main, patients, analysis
    app.register_blueprint(main.bp)
    app.register_blueprint(patients.bp)
    app.register_blueprint(analysis.bp)

    return app
