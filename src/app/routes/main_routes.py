from flask import Blueprint, render_template, request, jsonify
from app.services.main_service import get_forex_info, get_eval_stats

bp = Blueprint("main", __name__)

# from services.main_services import get_info

@bp.route("/")
def hello():
    return render_template("index.html")

@bp.route("/evals")
def evals():
    return render_template("evals.html")

@bp.route("/evals-data")
def evals_data():
    result = get_eval_stats()
    if result is None:
        return jsonify({"error": "Unable to fetch eval stats"}), 500
    return jsonify(result)

@bp.route("/get-info")
def get_info():
    # Query string params: /get-info?pair=USD_PHP&limit=10
    from_currency = request.args.get("from")
    to_currency = request.args.get("to")

    result = get_forex_info(
        from_currency=from_currency,
        to_currency=to_currency
    )

    if result is None:
        return jsonify({
            "error": "Unable to fetch forex data"
        }), 404

    return jsonify(result)
