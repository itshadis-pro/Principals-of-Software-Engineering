from flask import Flask, render_template, abort, send_from_directory
import os

app = Flask(__name__)

# 1. Error Handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

# 2. The Main Route
@app.route("/")
def hello():
    return "UOCIS docker demo!"

# 3. The File Checking Route
@app.route("/<path:filename>")
def serve_file(filename):
    # Check for forbidden characters (like trying to hack into parent folders)
    if ".." in filename or "~" in filename:
        abort(403)
    
    # Check if the file actually exists in our current folder
    if not os.path.isfile(filename):
        abort(404)
    
    # If it exists and is safe, send the file back to the browser!
    return send_from_directory('.', filename)

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
