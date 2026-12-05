"""One Rep Max Calculator microservice (REST API, JSON in / JSON out).

POST /one-rep-max      {"weight": 200, "reps": 5}  -> {"one_rep_max": 233.3}
POST /training-weights {"one_rep_max": 200, "percentages": [70, 80, 90]} -> {"weights": [140.0, 160.0, 180.0]}
GET  /health           -> {"status": "ok"}
Errors                 -> status 400 and {"error": "..."}
"""
import math
import os

from flask import Flask, jsonify, request

app = Flask(__name__)


def error(message, status=400):
    return jsonify({"error": message}), status


def is_number(x):
    return not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(x)


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object.")
    return data


@app.post("/one-rep-max")
def one_rep_max():
    try:
        data = body()
    except ValueError as e:
        return error(str(e))
    weight, reps = data.get("weight"), data.get("reps")
    if not is_number(weight) or weight <= 0:
        return error('Field "weight" is required and must be a number greater than 0.')
    if isinstance(reps, float) and reps.is_integer():
        reps = int(reps)
    if isinstance(reps, bool) or not isinstance(reps, int) or not 1 <= reps <= 12:
        return error('Field "reps" must be a whole number from 1 to 12.')
    estimate = float(weight) if reps == 1 else weight * (1 + reps / 30)  # Epley formula
    return jsonify({"one_rep_max": round(estimate, 1)})


@app.post("/training-weights")
def training_weights():
    try:
        data = body()
    except ValueError as e:
        return error(str(e))
    orm, pcts = data.get("one_rep_max"), data.get("percentages")
    if not is_number(orm) or orm <= 0:
        return error('Field "one_rep_max" is required and must be a number greater than 0.')
    if not isinstance(pcts, list) or not pcts:
        return error('Field "percentages" is required and must be a non-empty list of numbers from 1 to 100.')
    for p in pcts:
        if not is_number(p) or not 1 <= p <= 100:
            return error(f'Field "percentages" contains {p!r}; every percentage must be a number from 1 to 100.')
    return jsonify({"weights": [round(orm * p / 100, 1) for p in pcts]})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "one-rep-max"})


@app.after_request
def allow_browser_calls(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


@app.errorhandler(404)
def not_found(_):
    return error("Not found. Use POST /one-rep-max or POST /training-weights.", 404)


@app.errorhandler(405)
def bad_method(_):
    return error("Method not allowed for this endpoint.", 405)


@app.errorhandler(Exception)
def unexpected(_):
    return error("Unexpected server error.", 500)


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5007)))
