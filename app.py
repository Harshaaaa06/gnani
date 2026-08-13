import os
import json
import sqlite3
from datetime import datetime, timezone

from flask import Flask, request, jsonify

app = Flask(__name__)

DB_FILE = "post_call.db"


# =========================================================
# DATABASE
# =========================================================

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS call_extractions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            call_uid TEXT UNIQUE,
            received_at TEXT,

            disposition TEXT,
            promised_amount REAL,
            promised_date TEXT,

            escalation_required INTEGER,
            escalation_reason TEXT,

            callback_requested INTEGER,
            callback_datetime TEXT,

            language TEXT,
            primary_intent TEXT,
            payment_method TEXT,
            customer_sentiment TEXT,

            raw_payload TEXT
        )
    """)

    conn.commit()
    conn.close()


# IMPORTANT:
# Initialize the database when the Flask application starts.
# This works when Render starts the app using Gunicorn.
init_db()


# =========================================================
# BASIC ROUTES
# =========================================================

@app.get("/")
def home():
    return jsonify({
        "service": "post-call-webhook",
        "status": "ok",
        "endpoint": "/post-call",
        "records_endpoint": "/records",
        "health_endpoint": "/health",
        "method": "POST"
    })


@app.get("/health")
def health():
    return jsonify({
        "status": "healthy"
    })


# =========================================================
# POST-CALL WEBHOOK
# =========================================================

@app.post("/post-call")
def post_call():

    # Read incoming JSON
    payload = request.get_json(silent=True)

    # If JSON was not received, capture the raw request body
    if payload is None:
        payload = request.get_data(as_text=True)

    received_at = datetime.now(timezone.utc).isoformat()
    content_type = request.headers.get("Content-Type")

    # -----------------------------------------------------
    # LOG COMPLETE PAYLOAD
    # -----------------------------------------------------

    print("\n", flush=True)
    print("========== POST-CALL WEBHOOK RECEIVED ==========", flush=True)
    print(f"Received at: {received_at}", flush=True)
    print(f"Content-Type: {content_type}", flush=True)
    print("Payload:", flush=True)

    if isinstance(payload, (dict, list)):
        print(
            json.dumps(
                payload,
                indent=2,
                ensure_ascii=False,
                default=str
            ),
            flush=True
        )
    else:
        print(payload, flush=True)

    print("================================================", flush=True)
    print("\n", flush=True)

    # -----------------------------------------------------
    # VALIDATE JSON
    # -----------------------------------------------------

    if not isinstance(payload, dict):
        return jsonify({
            "success": False,
            "message": "Expected JSON object"
        }), 400

    # -----------------------------------------------------
    # GET CALL UID
    # -----------------------------------------------------

    call_uid = (
        payload.get("call_uid")
        or payload.get("customerCRTId")
        or payload.get("sender_id")
    )

    # -----------------------------------------------------
    # GET POST-CALL EXTRACTION
    # -----------------------------------------------------

    extraction = payload.get(
        "post_call_extraction_v2",
        {}
    )

    if not isinstance(extraction, dict):
        extraction = {}

    # -----------------------------------------------------
    # EXTRACT FIELDS
    # -----------------------------------------------------

    disposition = extraction.get("DISPOSITION")

    promised_amount = extraction.get(
        "PROMISED_AMOUNT"
    )

    promised_date = extraction.get(
        "PROMISED_DATE"
    )

    escalation_required = extraction.get(
        "ESCALATION_REQUIRED",
        False
    )

    escalation_reason = extraction.get(
        "ESCALATION_REASON"
    )

    callback_requested = extraction.get(
        "CALLBACK_REQUESTED",
        False
    )

    callback_datetime = extraction.get(
        "CALLBACK_DATETIME"
    )

    language = extraction.get(
        "LANGUAGE"
    )

    primary_intent = extraction.get(
        "PRIMARY_INTENT"
    )

    payment_method = extraction.get(
        "PAYMENT_METHOD"
    )

    customer_sentiment = extraction.get(
        "CUSTOMER_SENTIMENT"
    )

    # -----------------------------------------------------
    # SAVE TO SQLITE
    # -----------------------------------------------------

    conn = get_db()

    conn.execute("""
        INSERT OR REPLACE INTO call_extractions (
            call_uid,
            received_at,
            disposition,
            promised_amount,
            promised_date,
            escalation_required,
            escalation_reason,
            callback_requested,
            callback_datetime,
            language,
            primary_intent,
            payment_method,
            customer_sentiment,
            raw_payload
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        call_uid,
        received_at,
        disposition,
        promised_amount,
        promised_date,
        1 if escalation_required else 0,
        escalation_reason,
        1 if callback_requested else 0,
        callback_datetime,
        language,
        primary_intent,
        payment_method,
        customer_sentiment,
        json.dumps(
            payload,
            ensure_ascii=False,
            default=str
        )
    ))

    conn.commit()
    conn.close()

    # -----------------------------------------------------
    # LOG SAVED EXTRACTION
    # -----------------------------------------------------

    print("\n========== EXTRACTION SAVED ==========", flush=True)
    print(f"Call UID: {call_uid}", flush=True)
    print(f"Disposition: {disposition}", flush=True)
    print(f"Promised Amount: {promised_amount}", flush=True)
    print(f"Promised Date: {promised_date}", flush=True)
    print(
        f"Escalation Required: {escalation_required}",
        flush=True
    )
    print(
        f"Escalation Reason: {escalation_reason}",
        flush=True
    )
    print(
        f"Callback Requested: {callback_requested}",
        flush=True
    )
    print(
        f"Callback Datetime: {callback_datetime}",
        flush=True
    )
    print(f"Language: {language}", flush=True)
    print(
        f"Primary Intent: {primary_intent}",
        flush=True
    )
    print(
        f"Payment Method: {payment_method}",
        flush=True
    )
    print(
        f"Customer Sentiment: {customer_sentiment}",
        flush=True
    )
    print("======================================\n", flush=True)

    # -----------------------------------------------------
    # RESPONSE
    # -----------------------------------------------------

    return jsonify({
        "success": True,
        "message": "Post-call data received and saved",
        "call_uid": call_uid,
        "extraction": extraction,
        "received_at": received_at
    }), 200


# =========================================================
# VIEW SAVED RECORDS
# =========================================================

@app.get("/records")
def records():

    conn = get_db()

    rows = conn.execute("""
        SELECT
            id,
            call_uid,
            received_at,
            disposition,
            promised_amount,
            promised_date,
            escalation_required,
            escalation_reason,
            callback_requested,
            callback_datetime,
            language,
            primary_intent,
            payment_method,
            customer_sentiment
        FROM call_extractions
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    results = []

    for row in rows:
        results.append({
            "id": row["id"],
            "call_uid": row["call_uid"],
            "received_at": row["received_at"],
            "disposition": row["disposition"],
            "promised_amount": row["promised_amount"],
            "promised_date": row["promised_date"],
            "escalation_required": bool(
                row["escalation_required"]
            ),
            "escalation_reason": row["escalation_reason"],
            "callback_requested": bool(
                row["callback_requested"]
            ),
            "callback_datetime": row["callback_datetime"],
            "language": row["language"],
            "primary_intent": row["primary_intent"],
            "payment_method": row["payment_method"],
            "customer_sentiment": row["customer_sentiment"]
        })

    return jsonify({
        "success": True,
        "count": len(results),
        "records": results
    })


# =========================================================
# START SERVER
# =========================================================

if __name__ == "__main__":

    port = int(
        os.environ.get(
            "PORT",
            "10000"
        )
    )

    app.run(
        host="0.0.0.0",
        port=port
    )
