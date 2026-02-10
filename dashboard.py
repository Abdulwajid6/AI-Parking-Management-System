"""
Live Dashboard for AI Parking System
Render + Firebase compatible
"""

from flask import Flask, render_template
import firebase_admin
from firebase_admin import credentials, firestore
import json
import os

app = Flask(__name__)

# -------- FIREBASE INITIALIZATION -------- #
firebase_key = os.environ.get("FIREBASE_KEY")

if not firebase_admin._apps:
    cred = credentials.Certificate(json.loads(firebase_key))
    firebase_admin.initialize_app(cred)

db = firestore.client()

@app.route("/")
def dashboard():
    status_doc = db.collection("parking").document("current_status").get()
    status = status_doc.to_dict() if status_doc.exists else {}

    logs = (
        db.collection("parking_logs")
        .order_by("time", direction=firestore.Query.DESCENDING)
        .limit(10)
        .stream()
    )

    recent_logs = [log.to_dict() for log in logs]

    return render_template("index.html", status=status, logs=recent_logs)

if __name__ == "__main__":
    app.run()
