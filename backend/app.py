import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from pymysql.err import DataError, IntegrityError

from auth import auth
from clients import clients
from dashboard import dashboard
from invoices import invoices
from enquiries import enquiries
from leads import leads
from projects import projects
from quotations import quotations
from services import services
from staff import staff
from tasks import tasks
from tickets import tickets

load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET"]
CORS(app, origins=["http://localhost:5173"])
JWTManager(app)
for blueprint in (auth, clients, services, enquiries, leads, quotations, projects, staff, tasks, tickets,invoices,dashboard):
    app.register_blueprint(blueprint)


@app.errorhandler(IntegrityError)
@app.errorhandler(DataError)
def bad_data(error):
    return jsonify(error="Invalid data"), 400


if __name__ == "__main__":
    app.run(debug=True)
