# ACP Brevet Time Calculator

This is a Flask web app for calculating ACP brevet controle opening and
closing times.  A rider or organizer enters the brevet distance, start date,
start time, and each controle distance.  The page fills in the open and close
times with AJAX.

Author: Hadi Almarzooq  
Email: halm@uoregon.edu

## What The App Does

- Converts miles to kilometers and kilometers to miles.
- Calculates controle opening and closing times without reloading the page.
- Supports ACP brevet distances of 200, 300, 400, 600, and 1000 km.
- Includes automated tests for the ACP time calculation rules and Flask AJAX
  endpoint.
- Includes a Dockerfile for running the app in a consistent environment.

## ACP Time Rules Used

The calculator follows the RUSA ACP controle time rules:

- Opening times are based on maximum allowed speeds.
- Closing times are based on minimum required speeds.
- Distances are truncated to whole kilometers before calculation.
- If the route is longer than the official brevet distance, the finish time is
  still calculated from the official brevet distance.
- Controls before 60 km use the relaxed closing rule: distance / 20 km/h plus
  one hour.
- The start controle closes one hour after the official start time.

Opening speed table:

| Distance range | Speed |
| --- | --- |
| 0-200 km | 34 km/h |
| 200-400 km | 32 km/h |
| 400-600 km | 30 km/h |
| 600-1000 km | 28 km/h |

Closing speed table:

| Distance range | Speed |
| --- | --- |
| 0-600 km | 15 km/h |
| 600-1000 km | 11.428 km/h |

Official finish closing limits:

| Brevet | Time limit |
| --- | --- |
| 200 km | 13h 30m |
| 300 km | 20h 00m |
| 400 km | 27h 00m |
| 600 km | 40h 00m |
| 1000 km | 75h 00m |

## Running Locally

From the `brevets` directory:

```bash
pip install -r requirements.txt
python flask_brevets.py
```

Then open:

```text
http://localhost:5000
```

## Running Tests

From the `brevets` directory:

```bash
nosetests
```

The project Dockerfile uses Python 3.9 because the required `nose` test runner
does not work correctly on newer Python versions.

## Running With Docker

From the `brevets` directory:

```bash
docker build -t brevets .
docker run --rm -p 5000:5000 brevets
```

Then open:

```text
http://localhost:5000
```
