from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.combining import OrTrigger
from app import db
from app.models.forex_pair_model import ForexPair
from datetime import datetime, time
from zoneinfo import ZoneInfo
import atexit

from app.services.jobs_service import add_update_forex_pair_record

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


def init_scheduler(app):
    """Initialize and start the scheduler"""
    scheduler.add_job(
        func=update_data,
        args=[app],
        trigger=FOREX_HOURS_TRIGGER,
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