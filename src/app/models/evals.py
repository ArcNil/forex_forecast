from app import db
from datetime import datetime, timezone

class Evals(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    from_to_currency = db.Column(db.String(10), nullable=False) # eg "USD2PHP"
    date = db.Column(db.Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    next_day_forecast_rate = db.Column(db.Numeric(10, 2), nullable=False)
    next_week_forecast_rate = db.Column(db.Numeric(10, 2), nullable=False)
    next_month_forecast_rate = db.Column(db.Numeric(10, 2), nullable=False)

    next_day_eval_diff = db.Column(db.Numeric(10, 2))
    next_week_eval_diff = db.Column(db.Numeric(10, 2))
    next_month_eval_diff = db.Column(db.Numeric(10, 2))


    allowed_direction = [
        "up", "down", "flat"
    ]

    @db.validates("next_day_eval_direction", "next_week_eval_direction", "next_month_eval_direction")
    def validate_direction(self, key, value):
        if value not in self.allowed_direction:
            raise ValueError(f"Invalid {key} '{value}'. Allowed values: {self.allowed_direction}")
        return value