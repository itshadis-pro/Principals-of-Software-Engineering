import unittest

import arrow

import acp_times


START = "2017-01-01T00:00:00-08:00"


def elapsed(iso_time):
    start = arrow.get(START)
    end = arrow.get(iso_time)
    total_minutes = int((end - start).total_seconds() / 60)
    return divmod(total_minutes, 60)


class TestAcpTimes(unittest.TestCase):

    def assert_elapsed(self, iso_time, hours, minutes):
        self.assertEqual(elapsed(iso_time), (hours, minutes))

    def test_open_times_for_200k_example_controls(self):
        self.assert_elapsed(acp_times.open_time(60, 200, START), 1, 46)
        self.assert_elapsed(acp_times.open_time(120, 200, START), 3, 32)
        self.assert_elapsed(acp_times.open_time(175, 200, START), 5, 9)

    def test_close_times_for_200k_example_controls(self):
        self.assert_elapsed(acp_times.close_time(60, 200, START), 4, 0)
        self.assert_elapsed(acp_times.close_time(120, 200, START), 8, 0)
        self.assert_elapsed(acp_times.close_time(175, 200, START), 11, 40)

    def test_finish_uses_nominal_brevet_distance(self):
        self.assert_elapsed(acp_times.open_time(205, 200, START), 5, 53)
        self.assert_elapsed(acp_times.close_time(205, 200, START), 13, 30)

    def test_open_time_uses_staged_maximum_speeds(self):
        self.assert_elapsed(acp_times.open_time(350, 600, START), 10, 34)
        self.assert_elapsed(acp_times.open_time(550, 600, START), 17, 8)
        self.assert_elapsed(acp_times.open_time(890, 1000, START), 29, 9)

    def test_close_time_uses_staged_minimum_speeds_after_600k(self):
        self.assert_elapsed(acp_times.close_time(550, 600, START), 36, 40)
        self.assert_elapsed(acp_times.close_time(890, 1000, START), 65, 23)

    def test_relaxed_close_times_for_controls_before_60k(self):
        self.assert_elapsed(acp_times.close_time(0, 200, START), 1, 0)
        self.assert_elapsed(acp_times.close_time(20, 200, START), 2, 0)
        self.assert_elapsed(acp_times.close_time(59, 200, START), 3, 57)


if __name__ == "__main__":
    unittest.main()
