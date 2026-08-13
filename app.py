import os
import json
from datetime import datetime, timezone

from flask import Flask, request, jsonify

app = Flask(__name__)


@app.get("/")
def home():
    return jsonify({
        "service": "post-call-webhook",
        "status": "ok",
        "endpoint": "/post-call",
        "method": "POST"
    })


@app.get("/health")
def health():
    return jsonify({
        "status": "healthy"
    })


@app.post("/post-call")
def post_call():
    # Try to parse the incoming request as JSON
    payload = request.get_json(silent=True)

    # If it isn't JSON, capture the raw request body
    if payload is None:
        payload = request.get_data(as_text=True)

    received_at = datetime.now(timezone.utc).isoformat()
    content_type = request.headers.get("Content-Type")

    # Print the complete request to Render logs
    print("\n", flush=True)
    print("========== POST-CALL WEBHOOK RECEIVED ==========", flush=True)
    print(f"Received at: {received_at}", flush=True)
    print(f"Content-Type: {content_type}", flush=True)
    print("Payload:", flush=True)

    if isinstance(payload, (dict, list)):
        print(
            json.dumps(payload, indent=2, ensure_ascii=False, default=str),
            flush=True
        )
    else:
        print(payload, flush=True)

    print("================================================", flush=True)
    print("\n", flush=True)

    # Return the received data as part of the response too
    return jsonify({
        "success": True,
        "message": "Post-call data received",
        "received_at": received_at,
        "received": payload
    }), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(
        host="0.0.0.0",
        port=port
    )
