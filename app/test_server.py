import unittest

from server import evaluate, route


class RulesTest(unittest.TestCase):
    def test_above_threshold(self):
        self.assertEqual(evaluate(31, 30)["action"], "cooling_on")

    def test_at_threshold(self):
        self.assertFalse(evaluate(30, 30)["alert"])

    def test_health(self):
        self.assertEqual(route("/health/live", "")[0], 200)
        self.assertEqual(route("/health/ready", "")[0], 200)

    def test_bad_input(self):
        self.assertEqual(route("/api/evaluate", "temp_c=abc")[0], 400)

    def test_unknown_path(self):
        self.assertEqual(route("/nope", "")[0], 404)


if __name__ == "__main__":
    unittest.main()
