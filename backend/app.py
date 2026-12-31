import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from auth import auth
from db import query

load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET"]
CORS(app, origins=["http://localhost:5173"])
JWTManager(app)
app.register_blueprint(auth)


@app.get("/api/services")
def services():
    return jsonify(query("SELECT * FROM services WHERE is_visible=TRUE"))


if __name__ == "__main__":
    app.run(debug=True)
