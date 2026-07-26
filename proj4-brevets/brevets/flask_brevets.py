"""
Replacement for RUSA ACP brevet time calculator
(see https://rusa.org/octime_acp.html)

"""

import flask
from flask import request
import arrow  # Replacement for datetime, based on moment.js
import acp_times  # Brevet time calculations
import config

import logging

###
# Globals
###
app = flask.Flask(__name__)
CONFIG = config.configuration()
app.secret_key = CONFIG.SECRET_KEY

###
# Pages
###


@app.route("/")
@app.route("/index")
def index():
    app.logger.debug("Main page entry")
    return flask.render_template('calc.html')


@app.errorhandler(404)
def page_not_found(error):
    app.logger.debug("Page not found")
    flask.session['linkback'] = flask.url_for("index")
    return flask.render_template('404.html'), 404


###############
#
# AJAX request handlers
#   These return JSON, rather than rendering pages.
#
###############
@app.route("/_calc_times")
def _calc_times():
    """
    Calculates open/close times from kilometers, using rules
    described at https://rusa.org/octime_alg.html.
    Expects URL-encoded arguments for control distance, brevet distance,
    and brevet start time.
    """
    app.logger.debug("Got a JSON request")
    km = request.args.get('km', 999, type=float)
    brevet_dist = request.args.get('brevet_dist', 200, type=int)
    begin_date = request.args.get('begin_date', "")
    begin_time = request.args.get('begin_time', "")
    brevet_start_time = "{}T{}:00".format(begin_date, begin_time)
    app.logger.debug("km={}, brevet_dist={}, start={}".format(
        km, brevet_dist, brevet_start_time))
    app.logger.debug("request.args: {}".format(request.args))

    try:
        arrow.get(brevet_start_time)
        open_time = acp_times.open_time(km, brevet_dist, brevet_start_time)
        close_time = acp_times.close_time(km, brevet_dist, brevet_start_time)
        result = {"open": open_time, "close": close_time, "error": ""}
    except (ValueError, arrow.parser.ParserError) as err:
        result = {"open": "", "close": "", "error": str(err)}

    return flask.jsonify(result=result)


#############

app.debug = CONFIG.DEBUG
if app.debug:
    app.logger.setLevel(logging.DEBUG)

if __name__ == "__main__":
    print("Opening for global access on port {}".format(CONFIG.PORT))
    app.run(port=CONFIG.PORT, host="0.0.0.0")
