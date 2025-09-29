import asyncio
import logging
from telethon import TelegramClient, events
from telethon.tl.functions.channels import JoinChannelRequest
from googletrans import Translator
import requests
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_ID = 157697
API_HASH = '731269750fb0a94a426e1143abec69a0'
PHONE_NUMBER = '+989158326557'

SOURCE_CHANNELS = ['@SabrenNewss', '@lhamid669']
BALE_BOT_TOKEN = '1045225299:lQk4STobqqBLuQfMznCg_I9jAMCKfc_wjiM'
BALE_CHAT_ID = '@lhamid6699'

translator = Translator()
client = TelegramClient('user_session', API_ID, API_HASH)

def contains_arabic(text):
    arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
    return bool(arabic_pattern.search(text))

async def translate_arabic_to_persian(text, max_length=3000):
    try:
        if not text or len(text.strip()) < 5:
            return text
        if not contains_arabic(text):
            return text
        text_to_translate = text[:max_length]
        translated = translator.translate(text_to_translate, src='ar', dest='fa')
        result = f"🌐 متن عربی:\n{text_to_translate}\n\n"
        result += f"🇮🇷 ترجمه فارسی:\n{translated.text}"
        return result
    except Exception as e:
        logger.error(f"❌ خطا در ترجمه: {e}")
        return text

async def send_to_bale(message_text):
    try:
        if message_text and len(message_text) > 4000:
            message_text = message_text[:4000] + "..."
        payload = {
            'chat_id': BALE_CHAT_ID,
            'text': message_text if message_text else "📎 محتوای جدید از تلگرام"
        }
        url = f'https://tapi.bale.ai/bot{BALE_BOT_TOKEN}/sendMessage'
        headers = {'Content-Type': 'application/json'}
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            logger.info("✅ پیام به بله ارسال شد")
            return True
        else:
            logger.error(f"❌ خطا در ارسال: {response.text}")
            return False
    except Exception as e:
        logger.error(f"❌ خطا در ارسال: {e}")
        return False

@client.on(events.NewMessage)
async def message_handler(event):
    try:
        chat = await event.get_chat()
        if hasattr(chat, 'username') and chat.username:
            channel_identifier = f"@{chat.username}"
            if channel_identifier in SOURCE_CHANNELS:
                logger.info(f"📨 پیام از {channel_identifier}")
                message_text = event.message.text or event.message.caption or ""
                if message_text:
                    translated_text = await translate_arabic_to_persian(message_text)
                    final_message = f"{translated_text}\n\n🔗 منبع: {channel_identifier}"
                else:
                    final_message = f"📎 محتوای مدیا از: {channel_identifier}"
                success = await send_to_bale(final_message)
                if success:
                    logger.info(f"✅ ارسال شد")
    except Exception as e:
        logger.error(f"❌ خطا: {e}")

async def main():
    await client.start(phone=PHONE_NUMBER)
    logger.info("🤖 ربات فعال شد!")
    me = await client.get_me()
    logger.info(f"👤 کاربر: {me.first_name}")
    for channel in SOURCE_CHANNELS:
        try:
            await client(JoinChannelRequest(channel))
            logger.info(f"✅ عضو شدم: {channel}")
        except Exception as e:
            if "USER_ALREADY_PARTICIPANT" in str(e):
                logger.info(f"ℹ️ قبلاً عضو: {channel}")
    logger.info("🎯 منتظر پیام...")
    await client.run_until_disconnected()

if __name__ == "__main__":
    print("🚀 راه‌اندازی ربات...")
    client.loop.run_until_complete(main())
