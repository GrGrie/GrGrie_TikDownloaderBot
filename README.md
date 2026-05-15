# GrGrie TikTok Downloader Bot

A simple, asynchronous Telegram bot that allows users to download TikTok videos by simply sending a link to the bot. 

## Overview

This bot is built using `python-telegram-bot` for handling Telegram API interactions and `yt-dlp` to fetch the video data from TikTok. It runs asynchronously to handle multiple user requests efficiently without blocking.

When a user sends a message containing a TikTok URL, the bot will:
1. Acknowledge the request.
2. Download the video to a local temporary file using `yt-dlp`.
3. Upload the video back to the Telegram chat.
4. Clean up the local temporary file.

## Features

- **Easy to Use**: Just send a TikTok link.
- **Asynchronous**: Can handle multiple users concurrently.
- **Auto-Cleanup**: Doesn't leave large video files on the host machine.
- **Robust**: Powered by `yt-dlp`, which is actively maintained.

## Prerequisites

- Python 3.8+
- A Telegram Bot Token from [@BotFather](https://t.me/botfather)

## Installation & Setup

1. **Clone the repository** (or download the files):
   ```bash
   git clone <repository-url>
   cd GrGrie_TikDownloaderBot
   ```

2. **Set up the environment**:
   It is recommended to use a virtual environment. The developer uses a conda environment named `grgrie-train`.
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your Secrets**:
   Open the `.secrets` file and replace the placeholder with your actual Telegram Bot Token.
   ```env
   TELEGRAM_BOT_TOKEN=123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZ
   ```

4. **Run the Bot**:
   ```bash
   python bot.py
   ```

   The bot uses long polling, so it keeps running until you stop the process.

## Docker

You can run the bot in a Docker container on your home Linux server. Docker Compose is recommended because it makes restarts and configuration simple.

Build and start the container:

```bash
docker compose up -d --build
```

View logs:

```bash
docker compose logs -f
```

Stop the bot:

```bash
docker compose down
```

The Compose setup uses `.secrets` as an environment file. Keep this file private and never commit it.

## Usage

1. Start a chat with your newly created bot on Telegram.
2. Send the `/start` command.
3. Paste a link to a TikTok video (e.g., `https://www.tiktok.com/@username/video/1234567890123456789`).
4. The bot will download the video and send it back to you.

## Development

- `bot.py`: Contains the main logic, including Telegram message handlers and the download functionality.
- `requirements.txt`: Lists the necessary Python packages.
- `.secrets`: Used for securely storing the API token. It is ignored by Git to prevent accidental exposure.
