import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv

load_dotenv()

client = WebClient(token=os.environ["SLACK_BOT_TOKEN"])


def post_message(channel, text):
    """Post a plain text message to a Slack channel."""
    try:
        response = client.chat_postMessage(channel=channel, text=text)
        print(f"[OK] Message sent to {channel}")
        return response.data
    except SlackApiError as e:
        print(f"[ERROR] {e.response['error']}")
        raise


def post_alert(channel, title, message, level="info"):
    """
    Post a formatted alert to a Slack channel.
    level: 'info', 'warning', or 'error'
    """
    colour_map = {
        "info":    "#3498DB",
        "warning": "#F39C12",
        "error":   "#E74C3C",
        "success": "#2ECC71",
    }
    colour = colour_map.get(level, "#3498DB")

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": title},
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": message},
        },
        {"type": "divider"},
    ]

    try:
        response = client.chat_postMessage(
            channel=channel,
            text=title,
            blocks=blocks,
            attachments=[{"color": colour, "blocks": []}],
        )
        print(f"[OK] Alert sent to {channel} (level={level})")
        return response.data
    except SlackApiError as e:
        print(f"[ERROR] {e.response['error']}")
        raise


def post_pipeline_status(channel, pipeline, status, branch, triggered_by):
    """Post a CI/CD pipeline status update to a Slack channel."""
    emoji_map = {
        "success":   ":white_check_mark:",
        "failed":    ":x:",
        "running":   ":arrows_counterclockwise:",
        "cancelled": ":no_entry_sign:",
    }
    emoji = emoji_map.get(status, ":grey_question:")

    message = (
        f"{emoji} *Pipeline:* {pipeline}\n"
        f"*Branch:* `{branch}`\n"
        f"*Status:* `{status.upper()}`\n"
        f"*Triggered by:* {triggered_by}"
    )

    alert_level = "error" if status == "failed" else "info"
    return post_alert(channel, f"Pipeline: {pipeline}", message, level=alert_level)


if __name__ == "__main__":
    CHANNEL = "#general"

    post_message(CHANNEL, "Bot is live.")

    post_pipeline_status(
        channel=CHANNEL,
        pipeline="deploy-prod",
        status="success",
        branch="main",
        triggered_by="Gideon Odutayo",
    )
