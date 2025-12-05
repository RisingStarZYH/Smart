from flask import Flask
from flask_socketio import SocketIO
import logging
import eventlet
from config import Config
from app.models.database import init_db, get_db_connection

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

socketio = SocketIO(async_mode='eventlet', cors_allowed_origins="*")

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    socketio.init_app(app)

    # Database Initialization
    init_db()

    # Register Blueprints
    from app.views.main import main_bp
    from app.views.collection import collection_bp
    from app.views.auth import auth_bp
    from app.views.admin import admin_bp
    from app.views.dashboard import dashboard_bp
    from app.views.monitoring import monitoring_bp
    from app.views.ai_engine import ai_engine_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(collection_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(monitoring_bp)
    app.register_blueprint(ai_engine_bp)

    # Import socket events to ensure they are registered
    from app.views import events
    
    # Context Processor to inject settings into all templates
    @app.context_processor
    def inject_settings():
        conn = get_db_connection()
        settings_rows = conn.execute('SELECT * FROM settings').fetchall()
        conn.close()
        settings = {row['key']: row['value'] for row in settings_rows}
        return dict(settings=settings)

    return app
