"""
Telegram Translator Bot
------------------------
Reply to any message in a group (or DM) with:

    /translate English
    /translate Russian
    /translate Arabic
    /translate Turkish
    /translate Chinese

The bot auto-detects the source language of the message you replied to
and returns a clean, formatted translation.

Uses Google Translate (via deep-translator) — free, no API key required.

Setup:
    1. pip install -r requirements.txt
    2. Copy .env.example to .env and fill in your Telegram bot token
    3. python bot.py
"""

import os
import logging
import html
from dotenv import load_dotenv

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

from deep_translator import GoogleTranslator
from langdetect import detect as detect_lang

load_dotenv()

TELEGRAM_TOKEN = os.getenv("8832985634:AAFHVR8zpvhmYOT3QK2XVhmf9ReNbVIRUQ4")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("translator-bot")

# Flag emoji + Google Translate language codes for our supported languages
LANG_INFO = {
    "english": {"flag": "🇬🇧", "code": "en"},
    "russian": {"flag": "🇷🇺", "code": "ru"},
    "arabic": {"flag": "🇸🇦", "code": "ar"},
    "turkish": {"flag": "🇹🇷", "code": "tr"},
    "chinese": {"flag": "🇨🇳", "code": "zh-CN"},
}

# langdetect ISO codes -> friendly display names (covers common cases beyond our 5)
ISO_TO_NAME = {
    "en": "English",
    "ru": "Russian",
    "ar": "Arabic",
    "tr": "Turkish",
    "zh-cn": "Chinese",
    "zh-tw": "Chinese",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "it": "Italian",
    "pt": "Portuguese",
    "hi": "Hindi",
    "ur": "Urdu",
    "fa": "Persian",
    "ja": "Japanese",
    "ko": "Korean",
}

SUPPORTED_TARGETS = set(LANG_INFO.keys())


def flag_for(language_name: str) -> str:
    info = LANG_INFO.get(language_name.strip().lower())
    return info["flag"] if info else "🌐"


def detect_and_translate(text: str, target_language: str) -> dict:
    """
    Detects the source language with langdetect, then translates with
    Google Translate (deep-translator). No API key required for either.
    """
    target_code = LANG_INFO[target_language.lower()]["code"]

    try:
        iso = detect_lang(text).lower()
        detected_name = ISO_TO_NAME.get(iso, iso.upper())
    except Exception:
        detected_name = "Unknown"

    translation = GoogleTranslator(source="auto", target=target_code).translate(text)

    return {"detected_language": detected_name, "translation": translation or ""}


def build_card(detected_language: str, target_language: str, original: str, translation: str) -> str:
    """Builds a clean HTML-formatted Telegram message."""
    from_flag = flag_for(detected_language)
    to_flag = flag_for(target_language)

    original_snippet = html.escape(original.strip())
    if len(original_snippet) > 300:
        original_snippet = original_snippet[:300].rstrip() + "…"

    translation_escaped = html.escape(translation.strip())

    return (
        f"<b>{from_flag} {html.escape(detected_language)}  →  {to_flag} {html.escape(target_language)}</b>\n"
        f"<i>{original_snippet}</i>\n"
        f"┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈\n"
        f"{translation_escaped}"
    )


async def translate_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message

    if not context.args:
        await message.reply_text(
            "Usage: reply to a message with /translate <language>\n"
            "Supported: English, Russian, Arabic, Turkish, Chinese"
        )
        return

    target_language = " ".join(context.args).strip().title()

    if target_language.lower() not in SUPPORTED_TARGETS:
        await message.reply_text(
            f"⚠️ \"{target_language}\" isn't supported yet.\n"
            "Try: English, Russian, Arabic, Turkish, or Chinese."
        )
        return

    replied = message.reply_to_message
    if not replied or not (replied.text or replied.caption):
        await message.reply_text(
            "Reply to the message you want translated, then send /translate <language>."
        )
        return

    source_text = replied.text or replied.caption

    thinking_msg = await message.reply_text("🌐 Translating…")

    try:
        result = detect_and_translate(source_text, target_language)
        card = build_card(
            detected_language=result.get("detected_language", "Unknown"),
            target_language=target_language,
            original=source_text,
            translation=result.get("translation", ""),
        )
        await thinking_msg.edit_text(card, parse_mode=ParseMode.HTML)
    except Exception:
        logger.exception("Translation failed")
        await thinking_msg.edit_text("❌ Something went wrong translating that. Please try again.")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "👋 <b>Translator Bot</b>\n\n"
        "Reply to any message with:\n"
        "<code>/translate English</code>\n"
        "<code>/translate Russian</code>\n"
        "<code>/translate Arabic</code>\n"
        "<code>/translate Turkish</code>\n"
        "<code>/translate Chinese</code>\n\n"
        "I'll detect the source language automatically and send back a clean translation.",
        parse_mode=ParseMode.HTML,
    )


def main() -> None:
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set. Check your .env file.")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("translate", translate_command))

    logger.info("Bot starting…")
    app.run_polling()


if __name__ == "__main__":
    main()
