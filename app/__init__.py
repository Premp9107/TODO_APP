from flask import Flask, redirect
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = 'your-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # Import Blueprints
    from app.routes.auth import auth_bp
    from app.routes.tasks import tasks_bp

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    # Root URL → redirect to tasks page
    @app.route("/")
    def home_redirect():
        return redirect("/tasks/")

    return app
