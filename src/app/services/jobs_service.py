from app import db
from app.models.forex_pair_model import ForexPair, DailyRate
from app.models.evals import Evals

import pandas as pd
import numpy as np
import yfinance as yf
from prophet import Prophet
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from datetime import datetime, timedelta, timezone

import logging
from app.models.forex_pair_model import ForexPair

PAIRS = [
            # {"from": "USD", "to": "AED", "yfinance_code": "AED=X"},
            # {"from": "USD", "to": "ARS", "yfinance_code": "ARS=X"},
            # {"from": "USD", "to": "AUD", "yfinance_code": "AUDUSD=X"},
            # {"from": "USD", "to": "BHD", "yfinance_code": "BHD=X"},
            # {"from": "USD", "to": "BRL", "yfinance_code": "BRL=X"},
            # {"from": "USD", "to": "CAD", "yfinance_code": "CAD=X"},
            # {"from": "USD", "to": "CHF", "yfinance_code": "CHF=X"},
            # {"from": "USD", "to": "CLP", "yfinance_code": "CLP=X"},
            # {"from": "USD", "to": "CNH", "yfinance_code": "CNH=X"},
            # {"from": "USD", "to": "CNY", "yfinance_code": "CNY=X"},
            # {"from": "USD", "to": "COP", "yfinance_code": "COP=X"},
            # {"from": "USD", "to": "CZK", "yfinance_code": "CZK=X"},
            # {"from": "USD", "to": "DKK", "yfinance_code": "DKK=X"},
            # {"from": "USD", "to": "EGP", "yfinance_code": "EGP=X"},
            # {"from": "USD", "to": "EUR", "yfinance_code": "EURUSD=X"},
            # {"from": "USD", "to": "GBP", "yfinance_code": "GBP=X"},
            # {"from": "USD", "to": "HKD", "yfinance_code": "HKD=X"},
            # {"from": "USD", "to": "HUF", "yfinance_code": "HUF=X"},
            # {"from": "USD", "to": "IDR", "yfinance_code": "IDR=X"},
            # {"from": "USD", "to": "ILS", "yfinance_code": "ILS=X"},
            # {"from": "USD", "to": "INR", "yfinance_code": "INR=X"},
            # {"from": "USD", "to": "JPY", "yfinance_code": "JPY=X"},
            # {"from": "USD", "to": "KRW", "yfinance_code": "KRW=X"},
            # {"from": "USD", "to": "KWD", "yfinance_code": "KWD=X"},
            # {"from": "USD", "to": "MXN", "yfinance_code": "MXN=X"},
            # {"from": "USD", "to": "MYR", "yfinance_code": "MYR=X"},
            # {"from": "USD", "to": "NGN", "yfinance_code": "NGN=X"},
            # {"from": "USD", "to": "NOK", "yfinance_code": "NOK=X"},
            # {"from": "USD", "to": "NZD", "yfinance_code": "NZDUSD=X"},
            # {"from": "USD", "to": "OMR", "yfinance_code": "OMR=X"},
            # {"from": "USD", "to": "PEN", "yfinance_code": "PEN=X"},
            {"from": "USD", "to": "PHP", "yfinance_code": "PHP=X"},
            # {"from": "USD", "to": "PLN", "yfinance_code": "PLN=X"},
            # {"from": "USD", "to": "QAR", "yfinance_code": "QAR=X"},
            # {"from": "USD", "to": "RON", "yfinance_code": "RON=X"},
            # {"from": "USD", "to": "RUB", "yfinance_code": "RUB=X"},
            # {"from": "USD", "to": "SAR", "yfinance_code": "SAR=X"},
            # {"from": "USD", "to": "SEK", "yfinance_code": "SEK=X"},
            # {"from": "USD", "to": "SGD", "yfinance_code": "SGD=X"},
            # {"from": "USD", "to": "THB", "yfinance_code": "THB=X"},
            # {"from": "USD", "to": "TRY", "yfinance_code": "TRY=X"},
            # {"from": "USD", "to": "TWD", "yfinance_code": "TWD=X"},
            # {"from": "USD", "to": "VND", "yfinance_code": "VND=X"},
            # {"from": "USD", "to": "ZAR", "yfinance_code": "ZAR=X"},
        ]

def add_update_forex_pair_record():

    try:
        # yfinance's `end` parameter is EXCLUSIVE, so use tomorrow as the end
        # date to ensure today's actual close is included in the pull. Without
        # this, the current day is always missing and gets filled with a
        # forecast value instead of the real Yahoo rate.
        END_DATE   = (datetime.today() + timedelta(days=1)).strftime("%Y-%m-%d")
        YEAR = 1
        START_DATE = (datetime.today() - timedelta(days=365 * YEAR)).strftime("%Y-%m-%d")

        

        for pair in PAIRS:
          try:
            logging.info("Preparing for %s - %s", pair['from'], pair['to'])
            ticker = yf.Ticker(pair["yfinance_code"])
            raw = ticker.history(start=START_DATE, end=END_DATE)
            
            if raw.empty:
                logging.error(f"Error data {pair['from']} - {pair['to']}")
                continue
            
            # Keep only closing price and reset index
            df_raw = raw[["Close"]].reset_index()
            df_raw.columns = ["Date", "Rate"]
            df_raw["Date"] = pd.to_datetime(df_raw["Date"]).dt.tz_localize(None)   # strip timezone
            df_raw = df_raw.dropna().sort_values("Date").reset_index(drop=True)

            current_rate = round(df_raw.iloc[-1]["Rate"], 2)

            # prepare data for prophet
            df_prophet = df_raw.rename(columns={"Date": "ds", "Rate": "y"})

            # get all date and rate from actual records from 1st day of current month until today 
            # MonthBegin(1) rolls back to the first day of the current month
            # (MonthBegin(0) on a normalized date incorrectly jumps to next month)
            month_start = df_prophet["ds"].max().normalize() - pd.offsets.MonthBegin(1)
            actual_records = df_prophet[df_prophet["ds"] >= month_start].copy()

            VALIDATION_DAYS = 1

            cutoff       = df_prophet["ds"].max() - pd.Timedelta(days=VALIDATION_DAYS)
            df_train     = df_prophet[df_prophet["ds"] <= cutoff].copy()
            df_val       = df_prophet[df_prophet["ds"] >  cutoff].copy()

            model = Prophet(
                # ── Trend ──────────────────────────────────────
                changepoint_prior_scale   = 0.15,   # flexibility of trend changes (lower = smoother)
                n_changepoints            = 25,     # number of potential trend breakpoints
                changepoint_range         = 0.95,   # look for changepoints in first 95 % of history

                # ── Seasonality ─────────────────────────────────
                seasonality_mode          = "multiplicative",  # good for FX where variance scales with level
                yearly_seasonality        = True,
                weekly_seasonality        = True,
                daily_seasonality         = False,

                # ── Uncertainty intervals ───────────────────────
                interval_width            = 0.95,   # 95 % confidence band
            )

            # Add monthly seasonality (FX often has month-end flows)
            model.add_seasonality(name="monthly", period=30.5, fourier_order=5)
            model.fit(df_train)

            # ── Holt-Winters Exponential Smoothing (recency-weighted) ────
            # Mirrors the notebook's Cell 16b: same train/val split, additive
            # trend + additive seasonality, Box-Cox variance stabilisation.
            hw_train = df_train.set_index("ds")["y"].asfreq("B").ffill()
            hw_val   = df_val.set_index("ds")["y"].asfreq("B").ffill()

            try:
                hw_model = ExponentialSmoothing(
                    hw_train,
                    trend="add",
                    seasonal="add",
                    seasonal_periods=5,
                    use_boxcox=True,
                    initialization_method="estimated",
                )
                hw_fit = hw_model.fit(optimized=True, remove_bias=True)
                resid_std = float(np.std(hw_fit.resid))
                hw_available = True
            except Exception as hw_err:
                # Box-Cox can fail on non-positive data; fall back to Prophet only.
                logging.warning("Holt-Winters fit failed (%s); using Prophet only.", hw_err)
                hw_fit = None
                resid_std = 0.0
                hw_available = False

            # ── Validation metrics (MAPE) for both models ─────────────────
            # Compare on the held-out df_val so we can pick the winner,
            # exactly like the notebook's "Best MAPE" comparison.
            def _mape(actual, predicted):
                actual = np.asarray(actual, dtype=float)
                predicted = np.asarray(predicted, dtype=float)
                mask = actual != 0
                if not mask.any():
                    return float("inf")
                val = float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100)
                # NaN can happen for pegged/flat currencies (e.g. AED) where HW
                # produces non-finite forecasts — treat as worst possible so it
                # loses the comparison to Prophet instead of winning by default.
                return val if not np.isnan(val) else float("inf")

            # Prophet validation forecast
            prophet_val_future = model.make_future_dataframe(periods=len(hw_val), freq="B")
            prophet_val_future = prophet_val_future[prophet_val_future["ds"] > df_train["ds"].max()]
            prophet_val_fc = model.predict(prophet_val_future)
            prophet_val_merged = df_val.merge(
                prophet_val_fc[["ds", "yhat", "yhat_upper"]], on="ds", how="inner"
            )
            prophet_mape = (
                _mape(prophet_val_merged["y"], prophet_val_merged["yhat"])
                if not prophet_val_merged.empty
                else float("inf")
            )

            if hw_available:
                hw_pred_val = hw_fit.forecast(len(hw_val))
                hw_val_merged = df_val.copy()
                hw_val_merged["hw_yhat"] = hw_pred_val.values
                hw_mape = (
                    _mape(hw_val_merged["y"], hw_val_merged["hw_yhat"])
                    if not hw_val_merged.empty
                    else float("inf")
                )
            else:
                hw_mape = float("inf")

            use_prophet = prophet_mape <= hw_mape
            logging.info(
                "Validation MAPE — Prophet: %.4f%% | Holt-Winters: %.4f%% → using %s",
                prophet_mape, hw_mape, "Prophet" if use_prophet else "Holt-Winters",
            )





            FORECAST_DAYS = 180   # change this to however far ahead you want

            last_actual_date = df_prophet["ds"].max().normalize()
            future = model.make_future_dataframe(periods=FORECAST_DAYS, freq="B")  # "B" = business days
            future = future[future["ds"] > last_actual_date]

            if use_prophet:
                # Prophet path: store the point forecast (yhat) so the stored rate
                # matches the notebook's "Predicted Rate" column.
                forecasts = model.predict(future)
                forecast_norm = forecasts[["ds", "yhat"]].rename(
                    columns={"yhat": "rate"}
                ).copy()
                logging.info("Forecasting %d business days with Prophet (point forecast).", len(forecast_norm))
                
            else:
                # Holt-Winters path: forecast the same number of future business
                # days as Prophet would have, and store the point forecast (hw_yhat).
                hw_future_vals = hw_fit.forecast(len(future))
                forecast_norm = pd.DataFrame({
                    "ds": future["ds"].values,
                    "rate": hw_future_vals.values,
                })
                logging.info("Forecasting %d business days with Holt-Winters (point forecast).", len(forecast_norm))

            # Defensive: drop any non-finite rows (NaN/NaT) that can slip in for
            # pegged or near-flat currencies (e.g. AED) — these would crash the
            # DB insert with "float() argument must be a real number, not NaTType".
            forecast_norm = forecast_norm.dropna(subset=["ds", "rate"])
            forecast_norm = forecast_norm[np.isfinite(forecast_norm["rate"])]
            forecast_norm["ds"] = pd.to_datetime(forecast_norm["ds"]).dt.normalize()

            # Expand the business-day forecast to a daily calendar and fill closed
            # days (weekends/market closures) with the latest available prior value.
            calendar_dates = pd.date_range(
                start=last_actual_date + pd.Timedelta(days=1),
                periods=FORECAST_DAYS,
                freq="D",
            )
            calendar_forecast = pd.DataFrame({"ds": calendar_dates, "rate": np.nan})

            for _, row in forecast_norm.iterrows():
                row_date = pd.Timestamp(row["ds"]).normalize()
                matches = calendar_forecast["ds"] == row_date
                if matches.any():
                    calendar_forecast.loc[matches, "rate"] = float(row["rate"])

            if calendar_forecast["rate"].isna().all():
                calendar_forecast["rate"] = float(df_prophet["y"].iloc[-1])
            else:
                if pd.isna(calendar_forecast["rate"].iloc[0]):
                    calendar_forecast.loc[0, "rate"] = float(df_prophet["y"].iloc[-1])
                calendar_forecast["rate"] = calendar_forecast["rate"].ffill()

            forecast_norm = calendar_forecast.copy()


            # Normalize actual records: keep only ds and the rate (rename y -> rate)
            actual_norm = actual_records[["ds", "y"]].rename(columns={"y": "rate"}).copy()

            # forecast_norm already has ds + rate (upper bound of the winning model)

            # Combine
            final_daily_rates = pd.concat([actual_norm, forecast_norm], ignore_index=True)

            # add forex pair
            # Remove ALL existing pairs for this currency (not just the first),
            # otherwise stale duplicate pairs accumulate and .first() queries
            # keep returning the oldest one.
            existing_pairs = ForexPair.query.filter_by(
                from_currency=pair["from"], 
                to_currency=pair["to"]
            ).all()

            for existing_pair in existing_pairs:
                db.session.delete(existing_pair)

            # add
            new_pair = ForexPair(
                from_currency=pair["from"],
                to_currency=pair["to"],
                current_rate=current_rate
            )

            db.session.add(new_pair)
            db.session.flush()  # populate new_pair.id

            # add daily rates
            for _, row in final_daily_rates.iterrows():
                ds = pd.Timestamp(row["ds"]).to_pydatetime()
                if ds.tzinfo is None:
                    ds = ds.replace(tzinfo=timezone.utc)
                new_daily_rate = DailyRate(
                    date=ds,
                    rate=round(float(row["rate"]), 2),
                    forex_pair_id=new_pair.id
                )
                db.session.add(new_daily_rate)

            # Commit per-pair: SQLite locks if all 44 pairs are accumulated
            # in a single transaction before committing.
            db.session.commit()

          except Exception as pair_err:
            # Roll back only this pair's changes and keep processing the rest.
            db.session.rollback()
            logging.error("Error processing %s - %s: %s", pair["from"], pair["to"], pair_err)
            continue

        
    except Exception as e:
        db.session.rollback()
        logging.error("Upsert Forex Pair Record Error: %s", e)
        

def add_eval_record():

    try:
        for currency_pair in PAIRS:
            forex_pair_record = ForexPair.query.filter_by(
                from_currency=currency_pair["from"].upper(),
                to_currency=currency_pair["to"].upper(),
            ).first()
    
            if forex_pair_record is None:
                logging.warning("Forex pair %s to %s does not exist00", currency_pair["from"].upper(), currency_pair["to"].upper())
                continue
    
            # add next day forecast rate
    
            tomorrow = datetime.now(timezone.utc) + timedelta(days=1)
    
            next_day_forecast = (
                DailyRate.query
                .filter_by(forex_pair_id=forex_pair_record.id)
                .filter(DailyRate.date >= tomorrow)
                .order_by(DailyRate.date.asc())
                .first()
            )
    
            if next_day_forecast is not None:
                next_day_rate = float(next_day_forecast.rate)
            else:
                logging.warning("No next-day forecast for %s→%s", currency_pair["from"], currency_pair["to"])
                continue
    
    
            # add next week forecast rate (duplicate of next-day logic, 7 days out)
    
            next_week = datetime.now(timezone.utc) + timedelta(days=7)
    
            next_week_forecast = (
                DailyRate.query
                .filter_by(forex_pair_id=forex_pair_record.id)
                .filter(DailyRate.date >= next_week)
                .order_by(DailyRate.date.asc())
                .first()
            )
    
            if next_week_forecast is not None:
                next_week_rate = float(next_week_forecast.rate)
            else:
                logging.warning("No next-week forecast for %s→%s", currency_pair["from"], currency_pair["to"])
                continue
    
    
            # add next month forecast rate (duplicate of next-day logic, 30 days out)
    
            next_month = datetime.now(timezone.utc) + timedelta(days=30)
    
            next_month_forecast = (
                DailyRate.query
                .filter_by(forex_pair_id=forex_pair_record.id)
                .filter(DailyRate.date >= next_month)
                .order_by(DailyRate.date.asc())
                .first()
            )
    
            if next_month_forecast is not None:
                next_month_rate = float(next_month_forecast.rate)
            else:
                logging.warning("No next-month forecast for %s→%s", currency_pair["from"], currency_pair["to"])
                continue
    
    
            new_eval_record = Evals(
                from_to_currency=currency_pair["from"].upper()+"2"+currency_pair["to"].upper(),
                next_day_forecast_rate=next_day_rate,
                next_week_forecast_rate=next_week_rate,
                next_month_forecast_rate=next_month_rate,
            )

            # Skip if a record already exists for the same currency pair and date
            from_to_currency = currency_pair["from"].upper() + "2" + currency_pair["to"].upper()
            today = datetime.now(timezone.utc).date()

            existing_eval = (
                Evals.query
                .filter(Evals.from_to_currency == from_to_currency)
                .filter(Evals.date == today)
                .first()
            )

            if existing_eval is not None:
                logging.info(
                    "Eval record already exists for %s today; skipping.",
                    from_to_currency,
                )
                continue

            db.session.add(new_eval_record)
            db.session.commit()

    except Exception as e:
        db.session.rollback()
        logging.error("Unable to create evaluation record: %s", e)

    

def evaluate_forecast():

    try:
        today = datetime.now(timezone.utc).date()

        # An eval record created on date X stores forecasts for:
        #   - next_day_forecast_rate   → forecast for X + 1 day
        #   - next_week_forecast_rate  → forecast for X + 7 days
        #   - next_month_forecast_rate → forecast for X + 30 days
        #
        # So to score those forecasts against TODAY's actual rate we look at
        # records created yesterday, 7 days ago, and 30 days ago respectively.
        yesterday  = today - timedelta(days=1)
        last_week  = today - timedelta(days=7)
        last_month = today - timedelta(days=30)

        for currency_pair in PAIRS:
            forex_pair_record = ForexPair.query.filter_by(
                from_currency=currency_pair["from"].upper(),
                to_currency=currency_pair["to"].upper(),
            ).first()

            if forex_pair_record is None:
                logging.warning(
                    "Forex pair %s to %s does not exist",
                    currency_pair["from"].upper(),
                    currency_pair["to"].upper(),
                )
                continue

            # get today's rate (latest actual close stored on the pair)
            today_rate = float(forex_pair_record.current_rate)

            from_to_currency = currency_pair["from"].upper() + "2" + currency_pair["to"].upper()

            # get all evals record with date = yesterday, put list in list_last_day_recs
            list_last_day_recs = (
                Evals.query
                .filter(Evals.from_to_currency == from_to_currency)
                .filter(Evals.date == yesterday)
                .all()
            )

            for rec in list_last_day_recs:
                if rec.next_day_eval_diff is not None:
                    continue

                rec.next_day_eval_diff = round(
                    today_rate - float(rec.next_day_forecast_rate), 2
                )
                db.session.add(rec)

            # get all evals record with date = (today - 7 days), put list in list_last_week_recs
            list_last_week_recs = (
                Evals.query
                .filter(Evals.from_to_currency == from_to_currency)
                .filter(Evals.date == last_week)
                .all()
            )

            for rec in list_last_week_recs:
                if rec.next_week_eval_diff is not None:
                    continue

                rec.next_week_eval_diff = round(
                    today_rate - float(rec.next_week_forecast_rate), 2
                )
                db.session.add(rec)

            # get all evals record with date = (today - 30 days), put list in list_last_month_recs
            list_last_month_recs = (
                Evals.query
                .filter(Evals.from_to_currency == from_to_currency)
                .filter(Evals.date == last_month)
                .all()
            )

            for rec in list_last_month_recs:
                if rec.next_month_eval_diff is not None:
                    continue

                rec.next_month_eval_diff = round(
                    today_rate - float(rec.next_month_forecast_rate), 2
                )
                db.session.add(rec)

            db.session.commit()

    except Exception as e:
        db.session.rollback()
        logging.error("Unable to evaluate forecast: %s", e)


def clean_up_eval():
    """Delete all eval records older than 30 months."""
    try:
        cutoff = datetime.now(timezone.utc).date() - timedelta(days=30 * 30)
        deleted = Evals.query.filter(Evals.date < cutoff).delete()
        db.session.commit()
        logging.info("Cleaned up %d eval record(s) older than %s", deleted, cutoff)
    except Exception as e:
        db.session.rollback()
        logging.error("Unable to clean up eval records: %s", e)

    