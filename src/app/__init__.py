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
    # Use a separate database per environment: forex.db in development,
    # forex_prod.db in production. An explicit DATABASE_URL always wins.
    flask_env = os.environ.get("FLASK_ENV", "development")
    default_db = "forex_prod.db" if flask_env == "production" else "forex.db"
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{default_db}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app,db)

    from app.routes.main_routes import bp as main_bp
    from app.services.jobs_service import add_update_forex_pair_record, add_eval_record

    app.register_blueprint(main_bp)

    from app.cronjobs.jobs import init_scheduler

    @app.cli.command("update-forex")
    def update_forex_command():
        """Manually trigger the forex data update job."""
        add_update_forex_pair_record()
        print("Forex update job completed")

    @app.cli.command("add-eval")
    def add_eval_command():
        """Manually trigger the eval record job."""
        add_eval_record()
        print("Eval record job completed")

    with app.app_context():
        db.create_all()

    init_scheduler(app)

    return app

    