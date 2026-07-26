import os
import logging

import arrow
import flask
from flask import request
from pymongo import MongoClient

import acp_times
import config


app = flask.Flask(__name__)
CONFIG = config.configuration()
app.secret_key = CONFIG.SECRET_KEY

mongo_host = os.environ.get("DB_PORT_27017_TCP_ADDR", "db")
client = MongoClient(mongo_host, 27017)
db = client.brevetdb
entries = db.entries


@app.route("/")
@app.route("/index")
def index():
    return flask.render_template("calc.html")


@app.route("/_calc_times")
def _calc_times():
    km = request.args.get("km", 999, type=float)
    brevet_dist = request.args.get("brevet_dist", 200, type=int)
    begin_date = request.args.get("begin_date", "")
    begin_time = request.args.get("begin_time", "")
    brevet_start_time = "{}T{}:00".format(begin_date, begin_time)

    try:
        arrow.get(brevet_start_time)
        open_time = acp_times.open_time(km, brevet_dist, brevet_start_time)
        close_time = acp_times.close_time(km, brevet_dist, brevet_start_time)
        result = {"open": open_time, "close": close_time, "error": ""}
    except (ValueError, arrow.parser.ParserError) as err:
        result = {"open": "", "close": "", "error": str(err)}

    return flask.jsonify(result=result)


@app.route("/submit", methods=["POST"])
def submit():
    data = request.get_json() or {}
    controls = data.get("controls", [])

    valid_controls = [
        control for control in controls
        if control.get("km") and control.get("open") and control.get("close")
    ]

    if not valid_controls:
        return flask.jsonify({
            "status": "error",
            "message": "No controle times to submit"
        }), 400

    brevet_entry = {
        "brevet_dist": data.get("brevet_dist"),
        "begin_date": data.get("begin_date"),
        "begin_time": data.get("begin_time"),
        "controls": valid_controls,
    }

    result = entries.insert_one(brevet_entry)

    return flask.jsonify({
        "status": "ok",
        "inserted_id": str(result.inserted_id)
    })


@app.route("/display")
def display():
    saved_entries = list(entries.find())

    for entry in saved_entries:
        entry["_id"] = str(entry["_id"])

    return flask.render_template("display.html", entries=saved_entries)


@app.errorhandler(404)
def page_not_found(error):
    flask.session["linkback"] = flask.url_for("index")
    return flask.render_template("404.html"), 404


app.debug = CONFIG.DEBUG
if app.debug:
    app.logger.setLevel(logging.DEBUG)


if __name__ == "__main__":
    app.run(port=CONFIG.PORT, host="0.0.0.0")
