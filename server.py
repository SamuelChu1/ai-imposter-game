#!/usr/bin/env python3
"""Flask server for the AI Imposter Game — serves game API + static web UI."""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from game import run_game_engine

app = Flask(__name__, static_folder="web", static_url_path="")
CORS(app)


@app.route("/")
def index():
    return send_from_directory("web", "index.html")


@app.route("/api/play", methods=["POST"])
def play():
    data = run_game_engine()
    return jsonify(data)


if __name__ == "__main__":
    print("Starting AI Imposter Game server on http://localhost:5000")
    app.run(debug=True, port=5000)
