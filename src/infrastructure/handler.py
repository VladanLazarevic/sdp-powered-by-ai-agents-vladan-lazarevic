"""HTTP Handler - Flask application"""

from flask import Flask, request, jsonify

from src.application.mission_service import MissionService

app = Flask(__name__)
mission_service = MissionService()


@app.route("/v1/missions", methods=["POST"])
def create_mission():
    mission_input = request.get_json()
    result = mission_service.create_mission(mission_input)
    return jsonify(result), 201
