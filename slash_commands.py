"""
Flask server that handles Slack slash commands.

Register these endpoints in your Slack App dashboard under Slash Commands:
  /ping     ->  https://your-domain/slack/ping
  /status   ->  https://your-domain/slack/status
  /help     ->  https://your-domain/slack/help

For local development use ngrok to expose port 3000:
  ngrok http 3000
"""
import os
import hmac
import hashlib
import time
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from app import post_pipeline_status

load_dotenv()

app = Flask(__name__)

SLACK_SIGNING_SECRET = os.environ["SLACK_SIGNING_SECRET"]


def verify_slack_request(req):
    """
    Check that the request actually came from Slack.
    Slack signs every request with a HMAC-SHA256 signature using your
    app's signing secret. We recompute it and compare.
    """
    timestamp = req.headers.get("X-Slack-Request-Timestamp", "")

    # Reject requests older than 5 minutes to prevent replay attacks
    if abs(time.time() - int(timestamp)) > 300:
        return False

    body = req.get_data(as_text=True)
    base_string = f"v0:{timestamp}:{body}"

    expected = "v0=" + hmac.new(
        SLACK_SIGNING_SECRET.encode(),
        base_string.encode(),
        hashlib.sha256
    ).hexdigest()

    received = req.headers.get("X-Slack-Signature", "")
    return hmac.compare_digest(expected, received)


@app.route("/slack/ping", methods=["POST"])
def ping():
    """Simple health check command. Usage: /ping"""
    if not verify_slack_request(request):
        return jsonify({"error": "Unauthorized"}), 401

    user = request.form.get("user_name", "there")
    return jsonify({
        "response_type": "in_channel",
        "text": f":wave: pong! Hey {user}, the bot is up and running."
    })


@app.route("/slack/status", methods=["POST"])
def status():
    """Post a pipeline status update. Usage: /status"""
    if not verify_slack_request(request):
        return jsonify({"error": "Unauthorized"}), 401

    user = request.form.get("user_name", "unknown")
    channel = request.form.get("channel_name", "general")

    post_pipeline_status(
        channel=f"#{channel}",
        pipeline="deploy-prod",
        status="success",
        branch="main",
        triggered_by=user,
    )

    return jsonify({
        "response_type": "ephemeral",
        "text": ":white_check_mark: Status posted to channel."
    })


@app.route("/slack/help", methods=["POST"])
def help_command():
    """List available commands. Usage: /help"""
    if not verify_slack_request(request):
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify({
        "response_type": "ephemeral",
        "text": (
            "*Available commands:*\n"
            "`/ping`    Check the bot is running\n"
            "`/status`  Post a pipeline status update to the channel\n"
            "`/help`    Show this message"
        )
    })


if __name__ == "__main__":
    app.run(port=3000, debug=True)
