"""
Database Module
Firebase Firestore Integration for AI Parking System
"""

import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime

# ---------- FIREBASE INITIALIZATION ---------- #

# Path to your Firebase service account key
cred = credentials.Certificate("firebase_key.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

# ---------- DATA INSERT FUNCTION ---------- #
def insert_data(vehicle_count, free_slots):
    time_now = datetime.now().strftime("%H:%M:%S")

    data = {
        "time": time_now,
        "vehicle_count": vehicle_count,
        "free_slots": free_slots,
    }

    # Store data in Firestore
    db.collection("parking_logs").add(data)

    # Update latest status
    db.collection("parking").document("current_status").set({
        "vehicle_count": vehicle_count,
        "free_slots": free_slots,
        "last_updated": time_now
    })
