import unittest

from app import app


class OneRepMaxTests(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_epley_hand_calculated(self):
        cases = [(200, 5, 233.3), (100, 10, 133.3), (135, 8, 171.0), (225, 3, 247.5),
                 (185, 12, 259.0), (95, 2, 101.3), (315, 4, 357.0), (50, 6, 60.0),
                 (60.5, 5, 70.6), (150, 7, 185.0)]
        for w, r, want in cases:
            res = self.c.post("/one-rep-max", json={"weight": w, "reps": r})
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.get_json()["one_rep_max"], want, (w, r))

    def test_one_rep_returns_weight(self):
        res = self.c.post("/one-rep-max", json={"weight": 225, "reps": 1})
        self.assertEqual(res.get_json()["one_rep_max"], 225.0)

    def test_bad_reps(self):
        for reps in (0, -3, 13, 2.5, "5", None, True):
            res = self.c.post("/one-rep-max", json={"weight": 200, "reps": reps})
            self.assertEqual(res.status_code, 400, reps)
            self.assertIn("whole number from 1 to 12", res.get_json()["error"])

    def test_bad_weight_and_body(self):
        self.assertEqual(self.c.post("/one-rep-max", json={"reps": 5}).status_code, 400)
        self.assertEqual(self.c.post("/one-rep-max", json={"weight": "x", "reps": 5}).status_code, 400)
        self.assertEqual(self.c.post("/one-rep-max", data="nope").status_code, 400)

    def test_training_weights(self):
        res = self.c.post("/training-weights", json={"one_rep_max": 200, "percentages": [70, 80, 90]})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["weights"], [140.0, 160.0, 180.0])

    def test_training_weights_errors_name_the_field(self):
        bad = [{"percentages": [70]}, {"one_rep_max": 200}, {"one_rep_max": 200, "percentages": [0]},
               {"one_rep_max": 200, "percentages": [101]}, {"one_rep_max": "a", "percentages": [70]}]
        for payload in bad:
            res = self.c.post("/training-weights", json=payload)
            self.assertEqual(res.status_code, 400, payload)
            self.assertTrue("one_rep_max" in res.get_json()["error"] or "percentages" in res.get_json()["error"])

    def test_service_keeps_running_after_error(self):
        self.c.post("/one-rep-max", json={})
        self.assertEqual(self.c.get("/health").status_code, 200)


if __name__ == "__main__":
    unittest.main()
