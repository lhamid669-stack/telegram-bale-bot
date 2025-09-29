import asyncio
import logging
from telethon import TelegramClient, events
from telethon.tl.functions.channels import JoinChannelRequest

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_ID = 157697
API_HASH = '731269750fb0a94a426e1143abec69a0'
PHONE_NUMBER = '+989158326557'

SOURCE_CHANNELS = ['@SabrenNewss', '@lhamid669']
TARGET_CHAT = '@lhamid668'

client = TelegramClient('user_session', API_ID, API_HASH)

@client.on(events.NewMessage)
async def message_handler(event):
    try:
        chat = await event.get_chat()
        
        if hasattr(chat, 'username') and chat.username:
            channel_identifier = f"@{chat.username}"
            
            if channel_identifier in SOURCE_CHANNELS:
                print(f"📨 پیام جدید از {channel_identifier}")
                
                await client.forward_messages(
                    TARGET_CHAT,
                    event.message.id,
                    chat.id
                )
                print(f"✅ فوروارد شد به {TARGET_CHAT}")
                
    except Exception as e:
        print(f"❌ خطا: {e}")

async def main():
    await client.start(phone=PHONE_NUMBER)
    print("🤖 UserBot فعال شد!")
    
    me = await client.get_me()
    print(f"👤 کاربر: {me.first_name}")
    
    for channel in SOURCE_CHANNELS:
        try:
            await client(JoinChannelRequest(channel))
            print(f"✅ عضو شدم در: {channel}")
        except Exception as e:
            if "USER_ALREADY_PARTICIPANT" in str(e):
                print(f"ℹ️ قبلاً عضو هستم: {channel}")
            else:
                print(f"⚠️ خطا در عضویت {channel}: {e}")
    
    print("🎯 منتظر پیام‌های جدید...")
    await client.run_until_disconnected()

if __name__ == "__main__":
    print("🚀 در حال راه‌اندازی UserBot...")
    client.loop.run_until_complete(main())
