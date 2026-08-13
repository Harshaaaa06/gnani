# Post-Call Webhook

A minimal public HTTP endpoint for testing a post-call API trigger.

## Endpoint

POST `/post-call`

It accepts JSON (or raw request data), prints the received payload to the server logs, and returns HTTP 200 with a JSON success response.

## Deploy on Render

1. Create a GitHub repository and upload these two files:
   - `app.py`
   - `requirements.txt`
2. In Render, choose **New → Web Service** and connect the repository.
3. Use:
   - Language: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Instance: Free is sufficient for initial testing.
4. After deployment, Render gives you a URL such as:
   `https://your-service-name.onrender.com`
5. In the calling platform, configure:
   - Method: `POST`
   - URL: `https://your-service-name.onrender.com/post-call`
   - Headers: OFF initially
6. Run a test call.
7. In Render, open the service logs and look for:
   `POST_CALL_RECEIVED`

## Important

This starter is for integration testing. It does not permanently store call data.
Do not put API keys, passwords, or other secrets in the URL.
