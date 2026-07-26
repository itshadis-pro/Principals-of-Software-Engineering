# Project 1: Pageserver
**Author:** Hadi Almarzooq (halm@uoregon.edu)

## Description
A basic Python-based web server that implements a subset of the HTTP/1.0 protocol. 
The server is designed to securely serve `.html` and `.css` files from a specific 
local directory (`pages/`).

## Features
* **Security:** Blocks directory traversal attempts (using `..`, `~`, or `//`).
* **File Validation:** Only serves files with approved extensions (`.html` and `.css`).
* **Error Handling:** Returns standard HTTP status codes:
  * `200 OK` for successful requests.
  * `403 Forbidden` for security violations or invalid file types.
  * `404 Not Found` for missing files.

## How to Run
1. Start the server: `python3 pageserver/pageserver.py`
2. Run automated tests: `bash tests/tests.sh http://localhost:5000`
