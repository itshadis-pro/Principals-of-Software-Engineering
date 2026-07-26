import csv
import io
import os
from datetime import datetime

from flask import Flask, Response, jsonify, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError


app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://db:27017")
DATABASE_NAME = os.environ.get("MONGO_DATABASE", "brevetsdb")
COLLECTION_NAME = os.environ.get("MONGO_COLLECTION", "entries")

def parse_time(value):
    if not value:
        return datetime.max

    if isinstance(value, datetime):
        return value

    for fmt in ("%m/%d/%Y %H:%M", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(str(value), fmt)
        except ValueError:
            continue

    return datetime.max


def read_documents():
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    try:
        collection = client[DATABASE_NAME][COLLECTION_NAME]
        return list(collection.find({}, {"_id": 0}))
    finally:
        client.close()


def normalize_brevets(documents):
    brevets = []

    for document in documents:
        if "brevets" in document and isinstance(document["brevets"], list):
            brevets.extend(document["brevets"])
        elif "controls" in document and isinstance(document["controls"], list):
            brevets.append(document)
        elif "open" in document or "close" in document:
            brevets.append(
                {
                    "distance": document.get("distance"),
                    "begin_date": document.get("begin_date"),
                    "begin_time": document.get("begin_time"),
                    "controls": [document],
                }
            )

    return brevets


def flatten_controls(brevets):
    rows = []

    for brevet in brevets:
        for control in brevet.get("controls", []):
            rows.append(
                {
                    "distance": brevet.get("distance"),
                    "begin_date": brevet.get("begin_date"),
                    "begin_time": brevet.get("begin_time"),
                    "km": control.get("km"),
                    "mi": control.get("mi"),
                    "location": control.get("location"),
                    "open": control.get("open"),
                    "close": control.get("close"),
                }
            )

    return rows


def top_limit():
    raw_top = request.args.get("top")
    if raw_top is None:
        return None

    try:
        value = int(raw_top)
    except ValueError:
        return None

    return value if value >= 0 else None


def limited_rows(rows, field):
    limit = top_limit()
    sorted_rows = sorted(rows, key=lambda row: parse_time(row.get(field)))
    if limit is None:
        return sorted_rows
    return sorted_rows[:limit]


def as_csv(rows, fields):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return Response(buffer.getvalue(), mimetype="text/csv")


def rows_for(kind):
    rows = flatten_controls(normalize_brevets(read_documents()))

    if kind == "open":
        return [
            {"open": row.get("open")}
            for row in limited_rows(rows, "open")
            if row.get("open")
        ]

    if kind == "close":
        return [
            {"close": row.get("close")}
            for row in limited_rows(rows, "close")
            if row.get("close")
        ]

    limit = top_limit()
    if limit is not None:
        rows = sorted(rows, key=lambda row: parse_time(row.get("open")))[:limit]
    return rows


def json_payload(kind):
    if kind == "open":
        return {"open": [row["open"] for row in rows_for(kind)]}
    if kind == "close":
        return {"close": [row["close"] for row in rows_for(kind)]}
    return {"brevets": normalize_brevets(read_documents())}


def render(kind, representation):
    if representation not in ("json", "csv"):
        return jsonify({"error": "Representation must be json or csv"}), 404

    try:
        if representation == "csv":
            rows = rows_for(kind)
            fields = ["open"] if kind == "open" else ["close"] if kind == "close" else [
                "distance",
                "begin_date",
                "begin_time",
                "km",
                "mi",
                "location",
                "open",
                "close",
            ]
            return as_csv(rows, fields)

        return jsonify(json_payload(kind))
    except PyMongoError as error:
        return jsonify({"error": "Unable to read brevet data", "details": str(error)}), 503


@app.route("/")
def index():
    return jsonify(
        {
            "endpoints": [
                "/listAll",
                "/listOpenOnly",
                "/listCloseOnly",
                "/listAll/csv",
                "/listOpenOnly/csv?top=3",
                "/listCloseOnly/json?top=3",
            ]
        }
    )


@app.route("/listAll")
@app.route("/listAll/<representation>")
def list_all(representation="json"):
    return render("all", representation)


@app.route("/listOpenOnly")
@app.route("/listOpenOnly/<representation>")
def list_open_only(representation="json"):
    return render("open", representation)


@app.route("/listCloseOnly")
@app.route("/listCloseOnly/<representation>")
def list_close_only(representation="json"):
    return render("close", representation)


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "").lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=80, debug=debug, use_reloader=False)
