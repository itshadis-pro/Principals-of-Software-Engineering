import unittest

import app


class TestButtons(unittest.TestCase):

    def setUp(self):
        app.app.config["TESTING"] = True
        self.client = app.app.test_client()

    def test_submit_without_controls_returns_error(self):
        response = self.client.post("/submit", json={
            "brevet_dist": "200",
            "begin_date": "2017-01-01",
            "begin_time": "00:00",
            "controls": []
        })

        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertEqual(data["status"], "error")

    def test_display_page_loads(self):
        response = self.client.get("/display")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Saved Brevet Controle Times", response.data)


if __name__ == "__main__":
    unittest.main()
