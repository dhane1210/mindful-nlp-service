import os
from pathlib import Path

from flask import Flask, jsonify, request

from model import MODEL_FILES, load_predictor

MAX_TEXT_LENGTH = 5000


def create_app(predictor=None):
    app = Flask(__name__)
    app.config.update(DEBUG=False, MAX_CONTENT_LENGTH=64 * 1024)

    if predictor is None:
        try:
            model_dir = Path(os.environ["MINDFUL_MODEL_DIR"])
            predictor, _labels = load_predictor(model_dir)
        except Exception as error:
            if isinstance(error, FileNotFoundError) and error.args and error.args[0] in MODEL_FILES:
                raise RuntimeError(
                    f"MentalBERT artifact missing or unreadable: {error.args[0]}. "
                    "Check MINDFUL_MODEL_DIR and the cache symlink targets."
                ) from None
            raise RuntimeError(
                "Could not load MentalBERT. Set MINDFUL_MODEL_DIR to a compatible cached snapshot."
            ) from None

    @app.get("/health")
    def health():
        return jsonify(status="healthy")

    @app.errorhandler(413)
    def oversized_request(_error):
        return jsonify(error="Request body is too large"), 413

    @app.post("/predict")
    def predict():
        data = request.get_json(silent=True)
        text = data.get("text") if isinstance(data, dict) else None
        if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT_LENGTH:
            return jsonify(error="Text must be a nonblank string of at most 5000 characters"), 400

        try:
            prediction, confidence = predictor(text)
            return jsonify(prediction=prediction, confidence=confidence)
        except Exception:
            app.logger.error("MentalBERT inference failed")
            return jsonify(error="Prediction failed"), 500

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5001, debug=False)
