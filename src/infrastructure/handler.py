"""HTTP Handler - Flask application"""

from flask import Flask, request, jsonify

from src.application.mission_service import MissionService
from src.domain.plateau import InvalidPlateauError

app = Flask(__name__)
mission_service = MissionService()


@app.route("/v1/missions", methods=["POST"])
def create_mission():
    try:
        mission_input = request.get_json()
        result = mission_service.create_mission(mission_input)
        return jsonify(result), 201
    except InvalidPlateauError as e:
        return jsonify({"error": "InvalidPlateauError", "message": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": "ValueError", "message": str(e)}), 400
