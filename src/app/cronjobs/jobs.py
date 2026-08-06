from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.combining import OrTrigger
from app import db
from app.models.forex_pair_model import ForexPair
from datetime import datetime, time
from zoneinfo import ZoneInfo
import atexit

from app.services.jobs_service import add_update_forex_pair_record, add_eval_record, evaluate_forecast, clean_up_eval

import logging
logging.basicConfig(level=logging.INFO)
scheduler = BackgroundScheduler()
PH_TZ = ZoneInfo("Asia/Manila")

# Forex market hours: Sun 17:00 EST → Fri 17:00 EST
# In PH time (UTC+8, EST is UTC-5): Mon 06:00 → Sat 06:00
FOREX_HOURS_TRIGGER = OrTrigger([
    CronTrigger(timezone=PH_TZ, day_of_week='mon', hour='6-23'),
    CronTrigger(timezone=PH_TZ, day_of_week='tue-fri', hour='0-23'),
    CronTrigger(timezone=PH_TZ, day_of_week='sat', hour='0-5'),
])


def update_data(app):
    with app.app_context():
        add_update_forex_pair_record()


def add_eval(app):
    with app.app_context():
        add_eval_record()


def evaluate(app):
    with app.app_context():
        evaluate_forecast()


def clean_up(app):
    with app.app_context():
        clean_up_eval()


def init_scheduler(app):
    """Initialize and start the scheduler"""
    scheduler.add_job(
        func=update_data,
        args=[app],
        trigger=FOREX_HOURS_TRIGGER,
        id='update_data',
        next_run_time=datetime.now()
    )

    # Run the eval record job daily at 12:00 AM (midnight) PH time
    scheduler.add_job(
        func=add_eval,
        args=[app],
        trigger=CronTrigger(timezone=PH_TZ, hour=0, minute=0),
        id='add_eval_record',
        next_run_time=datetime.now()
    )

    # Run the forecast evaluation job daily at 11:55 PM PH time
    scheduler.add_job(
        func=evaluate,
        args=[app],
        trigger=CronTrigger(timezone=PH_TZ, hour=23, minute=55),
        id='evaluate_forecast',
        next_run_time=datetime.now()
    )

    # Run the eval cleanup job daily at 12:05 AM PH time
    scheduler.add_job(
        func=clean_up,
        args=[app],
        trigger=CronTrigger(timezone=PH_TZ, hour=0, minute=5),
        id='clean_up_eval',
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

