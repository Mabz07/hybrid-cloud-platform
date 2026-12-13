import os
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    return jsonify(
        {
            "app": os.getenv("APP_NAME", "BridgeOps Sample App"),
            "release_version": os.getenv("RELEASE_VERSION", "0.1.0-dev"),
            "environment": os.getenv("DEPLOY_ENV", "local"),
        }
    )


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)