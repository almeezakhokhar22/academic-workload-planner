
from flask import Flask, jsonify
from flask_cors import CORS

from backend.config import Config
from backend.database import init_app as init_database

from backend.routes.auth_routes import auth_bp
from backend.routes.course_routes import course_bp
from backend.routes.task_routes import task_bp
from backend.routes.availability_routes import availability_bp
from backend.routes.workload_routes import workload_bp
from backend.routes.schedule_routes import schedule_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app)
    init_database(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(availability_bp)
    app.register_blueprint(workload_bp)
    app.register_blueprint(schedule_bp)

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "message": "Academic Workload Planner API is running!",
            "status": "success"
        }), 200

    return app
