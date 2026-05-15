import logging
import os
import re
import asyncio
import yt_dlp
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# Load secrets from .secrets file
load_dotenv('.secrets')
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Regex to find URLs in message
URL_REGEX = r'(https?://[^\s]+)'

def download_video_sync(url: str, output_dir: str = "downloads") -> str:
    """Synchronous function to download video using yt-dlp."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    ydl_opts = {
        'outtmpl': os.path.join(output_dir, '%(id)s.%(ext)s'),
        'format': 'mp4/best',
        'quiet': True,
        'no_warnings': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    welcome_text = (
        "Hello! I am a TikTok Downloader Bot. 🎥\n"
        "Send me a link to a TikTok video, and I will download it and send it back to you!"
    )
    await update.message.reply_text(welcome_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming messages and look for URLs."""
    text = update.message.text
    urls = re.findall(URL_REGEX, text)
    
    tiktok_urls = [url for url in urls if 'tiktok.com' in url.lower()]

    if not tiktok_urls:
        # Ignore messages without tiktok URLs
        return

    for url in tiktok_urls:
        status_message = await update.message.reply_text(f"⏳ Downloading video from: {url}\nPlease wait...")
        try:
            # Run the synchronous download in a separate thread to avoid blocking the async event loop
            file_path = await asyncio.to_thread(download_video_sync, url)
            
            # Send the video back
            await update.message.reply_chat_action(action="upload_video")
            with open(file_path, 'rb') as video_file:
                await update.message.reply_video(video=video_file, caption="Here is your video! 🎬")
            
            # Clean up the file
            os.remove(file_path)
            await status_message.delete()
            
        except Exception as e:
            logger.error(f"Error downloading {url}: {e}")
            await status_message.edit_text(f"❌ Sorry, I couldn't download the video. Error: {str(e)}")

def main():
    if not TOKEN or TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        logger.error("Please set a valid TELEGRAM_BOT_TOKEN in your .secrets file.")
        return

    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot is starting...")
    application.run_polling()

if __name__ == '__main__':
    main()
