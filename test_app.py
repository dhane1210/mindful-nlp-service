# # test_app.py
# import pytest
# import json
# from app import app  # Import your Flask app


# # ---------- FIXTURE ----------
# @pytest.fixture
# def client():
#     app.config["TESTING"] = True
#     with app.test_client() as client:
#         yield client


# # ---------- UNIT TESTS ----------
# def test_health_check(client):
#     """Test health endpoint returns 200 OK and correct JSON"""
#     response = client.get("/health")
#     assert response.status_code == 200
#     data = response.get_json()
#     assert data["status"] == "healthy"


# def test_predict_valid_text(client):
#     """Test predict endpoint with valid input"""
#     response = client.post(
#         "/predict",
#         data=json.dumps({"text": "I feel very anxious today"}),
#         content_type="application/json"
#     )
#     assert response.status_code == 200
#     data = response.get_json()
#     assert "prediction" in data
#     assert "confidence" in data
#     assert isinstance(data["confidence"], float)


# def test_predict_missing_text(client):
#     """Test predict endpoint with empty input"""
#     response = client.post(
#         "/predict",
#         data=json.dumps({}),
#         content_type="application/json"
#     )
#     assert response.status_code == 400
#     data = response.get_json()
#     assert data["error"] == "Text is required"


# def test_predict_malformed_json(client):
#     """Test predict endpoint with malformed JSON"""
#     response = client.post(
#         "/predict",
#         data="{bad json",
#         content_type="application/json"
#     )
#     assert response.status_code == 400 or response.status_code == 500
