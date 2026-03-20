# Slack Notification Bot

A Python bot that posts formatted alerts and CI/CD pipeline status updates to Slack. Built with the Slack SDK and Flask for slash command handling.

## What it does

- Posts plain text or block-formatted messages to any channel
- Sends pipeline status notifications with colour-coded severity (info, warning, error)
- Handles slash commands: `/ping`, `/status` and `/help`
- Verifies every incoming Slack request using HMAC-SHA256 signature validation

## Project structure

```
Slack-Notification-Bot/
├── app.py               # Core functions: post_message, post_alert, post_pipeline_status
├── slash_commands.py    # Flask server handling /ping, /status and /help
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

**1. Clone and install dependencies**
```bash
git clone https://github.com/your-username/Slack-Notification-Bot.git
cd Slack-Notification-Bot
pip install -r requirements.txt
```

**2. Create a Slack App**

- Go to https://api.slack.com/apps and click **Create New App**
- Choose **From scratch**, give it a name and pick your workspace
- Under **OAuth and Permissions**, add these Bot Token Scopes: `chat:write`, `chat:write.public`, `commands`
- Install the app to your workspace and copy the **Bot User OAuth Token**
- Under **Basic Information**, copy the **Signing Secret**

**3. Set up your environment**
```bash
cp .env.example .env
# Add your tokens to .env
```

**4. Run the bot**
```bash
# Send a test message
python app.py

# Start the slash command server
python slash_commands.py
```

**5. Register slash commands**

In your Slack App dashboard under **Slash Commands**, create:

| Command  | Request URL                        |
|----------|------------------------------------|
| /ping    | https://your-domain/slack/ping     |
| /status  | https://your-domain/slack/status   |
| /help    | https://your-domain/slack/help     |

For local development, use [ngrok](https://ngrok.com) to get a public URL:
```bash
ngrok http 3000
```

## Usage

```python
from app import post_message, post_alert, post_pipeline_status

# Plain message
post_message("#general", "Deployment finished.")

# Formatted alert
post_alert("#alerts", "Disk Warning", "Storage at 85% on prod-server-01", level="warning")

# Pipeline status
post_pipeline_status(
    channel="#deployments",
    pipeline="deploy-prod",
    status="failed",
    branch="main",
    triggered_by="Gideon"
)
```

## Stack

- Python 3.11+
- slack-sdk (official Slack Python client)
- Flask (slash command endpoint server)
- python-dotenv
