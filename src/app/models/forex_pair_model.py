from app import db
from datetime import datetime, timezone

class ForexPair(db.Model):
    __tablename__ = "forex_pair"

    id = db.Column(db.Integer, primary_key=True)
    from_currency = db.Column(db.String(5), nullable=False)
    to_currency = db.Column(db.String(5), nullable=False)
    current_rate = db.Column(db.Numeric(10, 2), nullable=False)

class DailyRate(db.Model):
    __tablename__ = "daily_rate"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    rate = db.Column(db.Numeric(10, 2), nullable=False)

    forex_pair_id = db.Column(db.Integer, db.ForeignKey("forex_pair.id"), nullable=False)
    forex_pair = db.relationship("ForexPair", backref=db.backref("daily_rates", cascade="all, delete-orphan"))

    def to_dict(self):
        return {
            "date": self.date.isoformat(),
            "rate": float(self.rate)
        }
