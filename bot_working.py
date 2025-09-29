import asyncio
import requests
from telethon import TelegramClient, events
from telethon.tl.functions.channels import JoinChannelRequest

print("🤖 در حال راه‌اندازی ربات...")

# تنظیمات
API_ID = 157697
API_HASH = '731269750fb0a94a426e1143abec69a0'
PHONE_NUMBER = '+989158326557'

SOURCE_CHANNELS = ['@SabrenNewss', '@lhamid669']
BALE_BOT_TOKEN = '1045225299:lQk4STobqqBLuQfMznCg_I9jAMCKfc_wjiM'
BALE_CHAT_ID = '@lhamid6699'

client = TelegramClient('user_session', API_ID, API_HASH)

async def send_to_bale(message):
    """ارسال پیام به بله"""
    try:
        if len(message) > 4000:
            message = message[:4000] + "..."
        
        payload = {
            'chat_id': BALE_CHAT_ID,
            'text': message
        }
        
        url = f'https://tapi.bale.ai/bot{BALE_BOT_TOKEN}/sendMessage'
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ ارسال به بله")
            return True
        else:
            print(f"❌ خطا: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ خطا: {e}")
        return False

@client.on(events.NewMessage)
async def message_handler(event):
    try:
        chat = await event.get_chat()
        
        if hasattr(chat, 'username') and chat.username:
            channel = f"@{chat.username}"
            
            if channel in SOURCE_CHANNELS:
                print(f"\n📨 پیام جدید از {channel}")
                
                # دریافت متن پیام
                text = event.message.text or event.message.caption or ""
                
                if text:
                    print(f"📝 متن: {text[:100]}...")
                    message_to_send = f"📰 {text}\n\n🔗 منبع: {channel}"
                else:
                    message_to_send = f"📎 محتوای مدیا\n\n🔗 منبع: {channel}"
                    print("📎 پیام مدیا")
                
                # ارسال به بله
                success = await send_to_bale(message_to_send)
                
                if success:
                    print("✅ ارسال موفق")
                else:
                    print("❌ ارسال ناموفق")
                
                print("---")
                
    except Exception as e:
        print(f"❌ خطا: {e}")

async def main():
    await client.start(phone=PHONE_NUMBER)
    print("✅ ربات فعال شد!")
    
    # اطلاعات کاربر
    me = await client.get_me()
    print(f"👤 کاربر: {me.first_name}")
    
    # عضو شدن در کانال‌ها
    for channel in SOURCE_CHANNELS:
        try:
            await client(JoinChannelRequest(channel))
            print(f"✅ عضو شدم: {channel}")
        except Exception as e:
            if "USER_ALREADY_PARTICIPANT" in str(e):
                print(f"ℹ️ قبلاً عضو: {channel}")
            else:
                print(f"⚠️ خطا در {channel}: {e}")
    
    print("\n🎯 ربات آماده است!")
    print("📡 کانال‌های تحت نظر:")
    for channel in SOURCE_CHANNELS:
        print(f"   • {channel}")
    print(f"🎯 مقصد: بله ({BALE_CHAT_ID})")
    print("\n⏳ منتظر پیام‌های جدید...")
    
    await client.run_until_disconnected()

if __name__ == "__main__":
    client.loop.run_until_complete(main())
