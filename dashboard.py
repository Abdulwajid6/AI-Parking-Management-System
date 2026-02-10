"""
Live Dashboard for AI Parking System
Fetches real-time data from Firebase
"""

from flask import Flask, render_template
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(__name__)

# Firebase initialization (only once)
cred = credentials.Certificate("firebase_key.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

@app.route("/")
def dashboard():
    status_doc = db.collection("parking").document("current_status").get()
    status = status_doc.to_dict() if status_doc.exists else {}

    logs = db.collection("parking_logs").order_by(
        "time", direction=firestore.Query.DESCENDING
    ).limit(10).stream()

    recent_logs = [log.to_dict() for log in logs]

    return render_template(
        "index.html",
        status=status,
        logs=recent_logs
    )

if __name__ == "__main__":
    app.run(debug=True)
