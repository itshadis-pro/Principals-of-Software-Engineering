"""
Open and close time calculations
for ACP-sanctioned brevets
following rules described at https://rusa.org/octime_alg.html
and https://rusa.org/pages/rulesForRiders
"""
import math

import arrow

OPEN_SPEEDS = (
    (200, 34),
    (400, 32),
    (600, 30),
    (1000, 28),
)

CLOSE_SPEEDS = (
    (600, 15),
    (1000, 80 / 7),
)

FINISH_LIMITS_MINUTES = {
    200: 13 * 60 + 30,
    300: 20 * 60,
    400: 27 * 60,
    600: 40 * 60,
    1000: 75 * 60,
}


def _validated_brevet_distance(brevet_dist_km):
    brevet_dist = int(brevet_dist_km)
    if brevet_dist not in FINISH_LIMITS_MINUTES:
        raise ValueError("brevet_dist_km must be one of 200, 300, 400, 600, 1000")
    return brevet_dist


def _control_distance(control_dist_km, brevet_dist_km):
    """ACP calculations use whole kilometers and the nominal finish distance."""
    control_dist = math.floor(float(control_dist_km))
    if control_dist < 0:
        raise ValueError("control_dist_km must be non-negative")
    return min(control_dist, brevet_dist_km)


def _minutes_for_distance(distance_km, speed_table):
    remaining = distance_km
    previous_bound = 0
    hours = 0.0

    for bound, speed in speed_table:
        if remaining <= 0:
            break
        segment_distance = min(remaining, bound - previous_bound)
        hours += segment_distance / speed
        remaining -= segment_distance
        previous_bound = bound

    return int(hours * 60 + 0.5)


def _start_time(brevet_start_time):
    return arrow.get(brevet_start_time)


def _finish_time(brevet_start_time, minutes):
    return _start_time(brevet_start_time).shift(minutes=minutes).isoformat()


def open_time(control_dist_km, brevet_dist_km, brevet_start_time):
    """
    Args:
       control_dist_km:  number, the control distance in kilometers
       brevet_dist_km: number, the nominal distance of the brevet
           in kilometers, which must be one of 200, 300, 400, 600,
           or 1000 (the only official ACP brevet distances)
       brevet_start_time:  An ISO 8601 format date-time string indicating
           the official start time of the brevet
    Returns:
       An ISO 8601 format date string indicating the control open time.
       This will be in the same time zone as the brevet start time.
    """
    brevet_dist = _validated_brevet_distance(brevet_dist_km)
    control_dist = _control_distance(control_dist_km, brevet_dist)
    minutes = _minutes_for_distance(control_dist, OPEN_SPEEDS)
    return _finish_time(brevet_start_time, minutes)


def close_time(control_dist_km, brevet_dist_km, brevet_start_time):
    """
    Args:
       control_dist_km:  number, the control distance in kilometers
          brevet_dist_km: number, the nominal distance of the brevet
          in kilometers, which must be one of 200, 300, 400, 600, or 1000
          (the only official ACP brevet distances)
       brevet_start_time:  An ISO 8601 format date-time string indicating
           the official start time of the brevet
    Returns:
       An ISO 8601 format date string indicating the control close time.
       This will be in the same time zone as the brevet start time.
    """
    brevet_dist = _validated_brevet_distance(brevet_dist_km)
    control_dist = _control_distance(control_dist_km, brevet_dist)

    if control_dist >= brevet_dist:
        minutes = FINISH_LIMITS_MINUTES[brevet_dist]
    elif control_dist < 60:
        minutes = int((control_dist / 20) * 60 + 60 + 0.5)
    else:
        minutes = _minutes_for_distance(control_dist, CLOSE_SPEEDS)

    return _finish_time(brevet_start_time, minutes)
