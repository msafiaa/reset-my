from flask import Flask
from flask_cors import CORS
from config import Config

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS so frontend and dashboards can freely query the backend API
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    if test_config:
        app.config.update(test_config)

    # Register web pages blueprint (index, about)
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)

    # Register REST API blueprint (simulator, RRS score, planner, weather, community lab)
    from app.api.routes import api_bp
    app.register_blueprint(api_bp)

    return app
