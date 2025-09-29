import asyncio
import requests
from telethon import TelegramClient, events
from telethon.tl.functions.channels import JoinChannelRequest
import googletrans

print("🤖 در حال راه‌اندازی ربات با ترجمه...")

# تنظیمات
API_ID = 157697
API_HASH = '731269750fb0a94a426e1143abec69a0'
PHONE_NUMBER = '+989158326557'

SOURCE_CHANNELS = ['@SabrenNewss', '@lhamid669']
BALE_BOT_TOKEN = '1045225299:lQk4STobqqBLuQfMznCg_I9jAMCKfc_wjiM'
BALE_CHAT_ID = '@lhamid6699'

# مترجم
translator = googletrans.Translator()
client = TelegramClient('user_session', API_ID, API_HASH)

def contains_arabic(text):
    """بررسی وجود حروف عربی در متن"""
    if not text:
        return False
    arabic_chars = "ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىي"
    arabic_count = sum(1 for char in text if char in arabic_chars)
    return arabic_count > 2  # اگر حداقل ۳ حرف عربی داشته باشد

async def translate_arabic_to_persian(text):
    """ترجمه عربی به فارسی"""
    try:
        if not text or len(text.strip()) < 5:
            return text
            
        if not contains_arabic(text):
            return text
            
        print("🔍 متن عربی تشخیص داده شد - در حال ترجمه...")
        
        # محدود کردن طول متن برای ترجمه
        text_to_translate = text[:2000]
        
        # ترجمه
        result = translator.translate(text_to_translate, src='ar', dest='fa')
        
        print("✅ ترجمه موفق")
        print(f"📖 عربی: {text_to_translate[:100]}...")
        print(f"🔄 فارسی: {result.text[:100]}...")
        
        # فرمت نهایی
        final_message = f"🌐 متن عربی:\n{text_to_translate}\n\n"
        final_message += f"🇮🇷 ترجمه فارسی:\n{result.text}"
        
        return final_message
        
    except Exception as e:
        print(f"❌ خطا در ترجمه: {e}")
        return text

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
            print("✅ ارسال به بله موفق")
            return True
        else:
            print(f"❌ خطا در بله: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ خطا در ارسال: {e}")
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
                original_text = event.message.text or event.message.caption or ""
                
                if original_text:
                    print(f"📝 متن اصلی ({len(original_text)} کاراکتر): {original_text[:100]}...")
                    
                    # ترجمه متن
                    final_text = await translate_arabic_to_persian(original_text)
                    
                    # اگر ترجمه انجام شد
                    if final_text != original_text:
                        message_to_send = f"{final_text}\n\n🔗 منبع: {channel}"
                        print("✅ متن ترجمه شد")
                    else:
                        message_to_send = f"📰 {original_text}\n\n🔗 منبع: {channel}"
                        print("ℹ️ متن ترجمه نشد (عربی نبود)")
                else:
                    message_to_send = f"📎 محتوای مدیا\n\n🔗 منبع: {channel}"
                    print("📎 پیام مدیا (بدون متن)")
                
                # ارسال به بله
                success = await send_to_bale(message_to_send)
                
                if success:
                    print("✅ ارسال موفق به بله")
                else:
                    print("❌ ارسال ناموفق به بله")
                
                print("─" * 50)
                
    except Exception as e:
        print(f"❌ خطا در پردازش پیام: {e}")

async def main():
    await client.start(phone=PHONE_NUMBER)
    print("✅ ربات تلگرام به بله با ترجمه فعال شد!")
    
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
                print(f"⚠️ خطا در عضویت {channel}: {e}")
    
    print("\n" + "🎯" * 20)
    print("🎯 ربات آماده است!")
    print("📡 کانال‌های تحت نظر:")
    for channel in SOURCE_CHANNELS:
        print(f"   • {channel}")
    print(f"🎯 مقصد: بله ({BALE_CHAT_ID})")
    print("🔤 قابلیت: ترجمه خودکار عربی به فارسی")
    print("🎯" * 20)
    print("\n⏳ منتظر پیام‌های جدید از کانال‌ها...")
    
    await client.run_until_disconnected()

if __name__ == "__main__":
    client.loop.run_until_complete(main())
