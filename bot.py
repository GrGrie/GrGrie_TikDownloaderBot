import asyncio
import logging
import os
import re
import shutil
import tempfile
from pathlib import Path

import yt_dlp
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

# Load secrets from .secrets file
load_dotenv(".secrets")
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Setup logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Regexes to find URLs in messages and accept TikTok hosts only.
URL_REGEX = r"(https?://[^\s]+)"
TIKTOK_HOST_REGEX = re.compile(r"https?://(?:www\.|vm\.|vt\.)?tiktok\.com/", re.IGNORECASE)


def download_video_sync(url: str, output_dir: str = "downloads") -> Path:
    """Download a TikTok video with yt-dlp and return the local file path."""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    download_dir = Path(tempfile.mkdtemp(dir=output_path))

    ydl_opts = {
        "outtmpl": str(download_dir / "%(id)s.%(ext)s"),
        "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best",
        "merge_output_format": "mp4",
        # Telegram bot uploads can fail with large files; keep a practical safety limit.
        "max_filesize": 45 * 1024 * 1024,
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return Path(ydl.prepare_filename(info))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    welcome_text = (
        "Hello! I am a TikTok Downloader Bot.\n"
        "Send me a link to a TikTok video, and I will download it and send it back to you!"
    )
    await update.message.reply_text(welcome_text)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming messages and look for TikTok URLs."""
    text = update.message.text or ""
    urls = re.findall(URL_REGEX, text)
    tiktok_urls = [url for url in urls if TIKTOK_HOST_REGEX.match(url)]

    if not tiktok_urls:
        return

    for url in tiktok_urls:
        status_message = await update.message.reply_text(
            f"Downloading video from: {url}\nPlease wait..."
        )
        file_path = None

        try:
            # Run yt-dlp in a separate thread so Telegram polling stays responsive.
            file_path = await asyncio.to_thread(download_video_sync, url)

            await update.message.reply_chat_action(action=ChatAction.UPLOAD_VIDEO)
            with open(file_path, "rb") as video_file:
                await update.message.reply_video(video=video_file, caption="Here is your video!")

            await status_message.delete()

        except Exception as e:
            logger.exception("Error downloading %s", url)
            await status_message.edit_text(f"Sorry, I couldn't download the video. Error: {e}")
        finally:
            if file_path:
                shutil.rmtree(file_path.parent, ignore_errors=True)


def main():
    if not TOKEN or TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        logger.error("Please set a valid TELEGRAM_BOT_TOKEN in your .secrets file.")
        return

    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    main()
