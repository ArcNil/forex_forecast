from app.models.forex_pair_model import ForexPair, DailyRate
from app.models.evals import Evals
import logging
from datetime import datetime, timedelta, timezone

def _get_pair_rates(from_currency: str, to_currency: str):
    """Return (ForexPair, [DailyRate]) for a direct USD→X pair, or None."""
    pair = (
        ForexPair.query
        .filter_by(
            from_currency=from_currency.upper(),
            to_currency=to_currency.upper(),
        )
        .order_by(ForexPair.id.desc())
        .first()
    )
    if pair is None:
        return None, None
    rates = DailyRate.query.filter_by(forex_pair_id=pair.id).all()
    return pair, rates

def get_forex_info(from_currency: str, to_currency: str):
    try:
        from_c = from_currency.upper()
        to_c = to_currency.upper()

        # 1) Direct pair stored (e.g. USD→PHP)
        pair, rates = _get_pair_rates(from_c, to_c)
        if pair is not None:
            return {
                "from": from_currency,
                "to": to_currency,
                "current_rate": float(pair.current_rate),
                "rates": [dr.to_dict() for dr in rates],
            }

        # 2) Inverse pair stored (e.g. user wants PHP→USD, we have USD→PHP)
        pair, rates = _get_pair_rates(to_c, from_c)
        if pair is not None:
            inv_current = 1.0 / float(pair.current_rate) if float(pair.current_rate) else 0.0
            return {
                "from": from_currency,
                "to": to_currency,
                "current_rate": round(inv_current, 6),
                "rates": [
                    {"date": dr.date.isoformat(), "rate": round(1.0 / float(dr.rate), 6) if float(dr.rate) else 0.0}
                    for dr in rates
                ],
            }

        # 3) Cross-rate via USD (e.g. EUR→PHP using USD→EUR and USD→PHP)
        usd_from_pair, usd_from_rates = _get_pair_rates("USD", from_c)
        usd_to_pair, usd_to_rates = _get_pair_rates("USD", to_c)
        if usd_from_pair is not None and usd_to_pair is not None:
            # Build a lookup of date -> rate for the "from" leg
            from_map = {dr.date.date(): float(dr.rate) for dr in usd_from_rates}
            # Cross rate = (USD→to) / (USD→from)  [per 1 unit of from]
            cross_rates = []
            for dr in usd_to_rates:
                d = dr.date.date()
                from_rate = from_map.get(d)
                if from_rate and from_rate != 0:
                    cross_rates.append({"date": dr.date.isoformat(), "rate": round(float(dr.rate) / from_rate, 6)})
            cross_current = (float(usd_to_pair.current_rate) / float(usd_from_pair.current_rate)
                             if float(usd_from_pair.current_rate) else 0.0)
            return {
                "from": from_currency,
                "to": to_currency,
                "current_rate": round(cross_current, 6),
                "rates": cross_rates,
            }

        logging.error("Unable to get forex data with from=%s, to=%s", from_currency, to_currency)
        return None
    except Exception as e:
        logging.error("Unable to get forex data: %s", e)


def _stats(values):
    """Return {mean, max, min, count} for a list of numeric values."""
    if not values:
        return {"mean": None, "max": None, "min": None, "count": 0}
    return {
        "mean": round(sum(values) / len(values), 4),
        "max": round(max(values), 4),
        "min": round(min(values), 4),
        "count": len(values),
    }


def get_eval_stats():
    """Compute mean/max/min of the eval diffs for each horizon.

    Only records where the diff column is NOT NULL are considered.
    Returns a dict keyed by horizon ("day", "week", "month") with the
    stats plus the raw diff values (for the bell curve).
    """
    try:
        records = Evals.query.all()

        day_vals = [float(r.next_day_eval_diff) for r in records if r.next_day_eval_diff is not None]
        week_vals = [float(r.next_week_eval_diff) for r in records if r.next_week_eval_diff is not None]
        month_vals = [float(r.next_month_eval_diff) for r in records if r.next_month_eval_diff is not None]

        return {
            "day": {**_stats(day_vals), "values": day_vals},
            "week": {**_stats(week_vals), "values": week_vals},
            "month": {**_stats(month_vals), "values": month_vals},
        }
    except Exception as e:
        logging.error("Unable to get eval stats: %s", e)
        return None