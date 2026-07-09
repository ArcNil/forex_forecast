from flask import Flask, request as flask_request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os
from datetime import datetime
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()
migrate = Migrate()

# enable foreigh key contraints (DELETE CASCADE) for sqlite
@event.listens_for(Engine, "connect")
def set_sqlite_pargma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL",
        "sqlite:///forex.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app)

    from app.routes.main_routes import bp as main_bp

    app.register_blueprint(main_bp)

    from app.cronjobs.jobs import init_scheduler

    

    with app.app_context():
        db.create_all()

    init_scheduler(app)

    return app

    