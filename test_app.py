import unittest
from unittest.mock import Mock, patch

from app import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.predictor = Mock(return_value=("synthetic-label", 0.625))
        self.client = create_app(self.predictor).test_client()

    def test_health_and_prediction(self):
        self.assertEqual(self.client.get("/health").json, {"status": "healthy"})
        response = self.client.post("/predict", json={"text": "A synthetic example."})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"prediction": "synthetic-label", "confidence": 0.625})
        self.predictor.assert_called_once_with("A synthetic example.")

    def test_bad_input_never_reaches_predictor(self):
        for body in ({}, [], {"text": 1}, {"text": " "}, {"text": "x" * 5001}):
            with self.subTest(body_type=type(body).__name__):
                self.assertEqual(self.client.post("/predict", json=body).status_code, 400)
        response = self.client.post("/predict", data="{", content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.predictor.assert_not_called()

    def test_oversized_body(self):
        response = self.client.post("/predict", json={"text": "x" * 65536})
        self.assertEqual(response.status_code, 413)
        self.predictor.assert_not_called()

    def test_sanitized_inference_failure(self):
        self.predictor.side_effect = RuntimeError("private path")
        with self.assertLogs("app", level="ERROR") as logs:
            response = self.client.post("/predict", json={"text": "private input"})
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json, {"error": "Prediction failed"})
        self.assertNotIn("private", "\n".join(logs.output))

    @patch.dict("os.environ", {"MINDFUL_MODEL_DIR": "/synthetic/snapshot"})
    @patch("app.load_predictor")
    def test_model_loads_once_at_startup(self, loader):
        loader.return_value = (self.predictor, ("synthetic-label",))
        client = create_app().test_client()
        client.post("/predict", json={"text": "first"})
        client.post("/predict", json={"text": "second"})
        loader.assert_called_once()


if __name__ == "__main__":
    unittest.main()
