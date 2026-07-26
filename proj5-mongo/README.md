Hadi Almarzooq

Email: halm@uoregon.edu

# ACP Brevet Time Calculator with MongoDB

This is a Flask web app for calculating ACP brevet controle opening and
closing times. A rider or organizer enters the brevet distance, start date,
start time, and each controle distance. The page fills in the open and close
times with AJAX.

This version also stores calculated controle times in MongoDB. The user can
submit calculated brevet controls to the database and display previously saved
entries on a separate page.

Author: Hadi Almarzooq  
Email: halm@uoregon.edu

## What The App Does

- Converts miles to kilometers and kilometers to miles.
- Calculates controle opening and closing times without reloading the page.
- Supports ACP brevet distances of 200, 300, 400, 600, and 1000 km.
- Uses AJAX for frontend-to-backend time calculation.
- Provides a **Submit** button that stores calculated controle times in MongoDB.
- Provides a **Display** button that shows saved MongoDB entries on a new page.
- Includes test cases for the Submit and Display buttons.
- Includes a Dockerfile and docker-compose.yml for running Flask with MongoDB.

## Submit and Display Features

The **Submit** button stores the currently calculated controle times in MongoDB.
Only rows with a controle distance, opening time, and closing time are saved.
Each saved entry includes the brevet distance, start date, start time, and the
list of controle rows.

The **Display** button opens a separate page that retrieves saved brevet entries
from MongoDB and shows their controle times in a table. This lets the user view
previously submitted brevet calculations after they have been stored.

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

From the `DockerMongo` directory:

```bash
pip install -r requirements.txt
python app.py

## Then open:

http://localhost:5000
