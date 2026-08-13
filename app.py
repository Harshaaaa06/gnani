import os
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
    return jsonify({"status": "healthy"})

@app.post("/post-call")
def post_call():
    payload = request.get_json(silent=True)

    if payload is None:
        payload = request.get_data(as_text=True)

    event = {
        "received_at": datetime.now(timezone.utc).isoformat(),
        "content_type": request.headers.get("Content-Type"),
        "payload": payload,
    }

    print("\n========== POST-CALL DATA ==========", flush=True)
    print("Content-Type:", event["content_type"], flush=True)
    print("Payload:", flush=True)
    print(event["payload"], flush=True)
    print("====================================\n", flush=True)

    return jsonify({
        "success": True,
        "message": "Post-call data received",
        "received_at": event["received_at"]
    }), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
