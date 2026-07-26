import unittest

import flask_brevets


class TestFlaskBrevets(unittest.TestCase):

    def setUp(self):
        flask_brevets.app.config["TESTING"] = True
        self.client = flask_brevets.app.test_client()

    def test_calc_times_uses_query_parameters(self):
        response = self.client.get("/_calc_times", query_string={
            "km": 60,
            "brevet_dist": 200,
            "begin_date": "2017-01-01",
            "begin_time": "00:00",
        })

        self.assertEqual(response.status_code, 200)
        result = response.get_json()["result"]
        self.assertEqual(result["error"], "")
        self.assertEqual(result["open"], "2017-01-01T01:46:00+00:00")
        self.assertEqual(result["close"], "2017-01-01T04:00:00+00:00")

    def test_calc_times_reports_invalid_brevet_distance(self):
        response = self.client.get("/_calc_times", query_string={
            "km": 60,
            "brevet_dist": 250,
            "begin_date": "2017-01-01",
            "begin_time": "00:00",
        })

        self.assertEqual(response.status_code, 200)
        result = response.get_json()["result"]
        self.assertEqual(result["open"], "")
        self.assertEqual(result["close"], "")
        self.assertIn("brevet_dist_km", result["error"])


if __name__ == "__main__":
    unittest.main()
