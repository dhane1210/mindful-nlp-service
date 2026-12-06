"""Verify the local snapshot and measure warm CPU inference."""
import os
from pathlib import Path
from statistics import median
from time import perf_counter

from model import load_predictor


def main():
    predictor, labels = load_predictor(Path(os.environ["MINDFUL_MODEL_DIR"]))
    text = "I felt nervous before a presentation, then relaxed after it ended."
    prediction, confidence = predictor(text)
    timings = []
    for _ in range(10):
        start = perf_counter()
        predictor(text)
        timings.append((perf_counter() - start) * 1000)

    for index, label in enumerate(labels):
        print(f"{index}: {label}")
    print("NLP_SERVICE_ALLOWED_PREDICTIONS=" + ",".join(labels))
    print(f"Synthetic prediction: {prediction}, confidence {confidence:.6f}")
    print(f"Warm CPU inference (10 runs): median {median(timings):.1f} ms, max {max(timings):.1f} ms")


if __name__ == "__main__":
    main()
