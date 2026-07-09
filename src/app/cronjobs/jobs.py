from apscheduler.schedulers.background import BackgroundScheduler
from app import db
from app.models.forex_pair_model import ForexPair
from datetime import datetime
import atexit

from app.services.jobs_service import add_update_forex_pair_record

import logging
logging.basicConfig(level=logging.INFO)
scheduler = BackgroundScheduler()

def update_data(app):
    with app.app_context():
        add_update_forex_pair_record()


def init_scheduler(app):
    """Initialize and start the scheduler"""
    scheduler.add_job(
        func=update_data,
        args=[app],
        trigger='interval',
        hours=10,
        id='update_data',
        next_run_time=datetime.now()
    )
    
    if not scheduler.running:
        scheduler.start()
        logging.info("Starting Cronjob")
    
    # turn off scheduler after exit
    atexit.register(lambda: scheduler.shutdown(wait=False))
    
    # @app.teardown_appcontext
    # def shutdown_scheduler(exception=None):
    #     if scheduler.running:
    #         scheduler.shutdown()