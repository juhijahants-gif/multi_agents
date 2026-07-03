"""
Firebase Admin SDK initialization for ResearchPilot AI.

NOTE: The Firebase *Web* SDK config (apiKey, authDomain, etc.) you get from
the Firebase console is meant for browser/JS apps. Streamlit runs on the
Python server side, so we connect using the **Firebase Admin SDK** instead,
authenticated with a service account key (a JSON file), not the web apiKey.

Setup steps:
1. Go to Firebase Console -> Project Settings -> Service Accounts
2. Click "Generate new private key" -> downloads a serviceAccountKey.json
3. Place that file in your project root (DO NOT commit it to git / DO NOT
   put it in public repos - add it to .gitignore)
4. Make sure Firestore is enabled for your project (researchai-59e65)
"""

import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

# Your project ID, taken from the config you shared
FIREBASE_PROJECT_ID = "researchai-59e65"

# Path to the service account key JSON (Admin SDK credentials)
SERVICE_ACCOUNT_PATH = "serviceAccountKey.json"


@st.cache_resource
def init_firebase():
    """
    Initializes the Firebase Admin app exactly once (Streamlit re-runs the
    script on every interaction, so we cache this) and returns a Firestore
    client.
    """
    if not firebase_admin._apps:
        cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
        firebase_admin.initialize_app(cred, {
            "projectId": FIREBASE_PROJECT_ID,
        })

    return firestore.client()


def save_report(db, topic: str, notes: str, critique: str, final_report: str):
    """Saves a completed research run to the 'reports' Firestore collection."""
    doc_ref = db.collection("reports").document()
    doc_ref.set({
        "topic": topic,
        "notes": notes,
        "critique": critique,
        "final_report": final_report,
        "created_at": firestore.SERVER_TIMESTAMP,
    })
    return doc_ref.id


def get_recent_reports(db, limit: int = 10):
    """Fetches the most recent reports, newest first."""
    docs = (
        db.collection("reports")
        .order_by("created_at", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]
