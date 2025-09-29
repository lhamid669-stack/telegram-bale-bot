import asyncio
import logging
from telethon import TelegramClient, events
from telethon.tl.functions.channels import JoinChannelRequest

# تنظیمات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_ID = 157697
API_HASH = '731269750fb0a94a426e1143abec69a0'
BOT_TOKEN = '8025717537:AAHt4Qwskx71YqG1FpgDY1In7wvmFasvQIQ'

# لیست کانال‌هایی که می‌خوای ربات عضو بشه و رصد کنه
AUTO_CHANNELS = [
    '@lhamid669',
    '@SabrenNewss'
]

# آیدی گروه مقصد برای فوروارد
TARGET_GROUP_ID = 'lhamid669'  # آیدی گروه تو

client = TelegramClient('auto_bot', API_ID, API_HASH)

async def setup_bot():
    """تنظیمات اولیه ربات"""
    logger.info("🎯 در حال راه‌اندازی ربات اتوماتیک...")
    
    # عضو شدن در کانال‌ها
    for channel in AUTO_CHANNELS:
        try:
            await client(JoinChannelRequest(channel))
            logger.info(f"✅ عضو کانال شدم: {channel}")
        except Exception as e:
            if "USER_ALREADY_PARTICIPANT" in str(e):
                logger.info(f"⚠️ قبلاً عضو هستم: {channel}")
            else:
                logger.error(f"❌ خطا در عضویت {channel}: {e}")
    
    logger.info("🚀 ربات آماده کار است!")

@client.on(events.NewMessage)
async def auto_forward_handler(event):
    """هندلر اتوماتیک برای فوروارد پست‌ها"""
    try:
        # بررسی اینکه پیام از کانال‌های مورد نظر ماست
        chat = await event.get_chat()
        
        if hasattr(chat, 'username') and chat.username:
            channel_identifier = f"@{chat.username}"
            
            if channel_identifier in AUTO_CHANNELS:
                # فوروارد اتوماتیک به گروه
                await client.forward_messages(
                    TARGET_GROUP_ID,
                    event.message.id,
                    chat.id
                )
                logger.info(f"📨 پست از {channel_identifier} فوروارد شد به گروه {TARGET_GROUP_ID}")
                
    except Exception as e:
        logger.error(f"❌ خطا در فوروارد: {e}")

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    await event.reply("""
🤖 **ربات اتوماتیک فعال شد!**

⚡ **کاربری:**
- اتوماتیک به کانال‌ها عضو میشم
- اتوماتیک پست‌ها رو رصد میکنم  
- اتوماتیک به گروه فوروارد میکنم

📊 **کانال‌های تحت نظر:**
""" + "\n".join([f"• {channel}" for channel in AUTO_CHANNELS]) + f"""

🎯 **گروه مقصد:** {TARGET_GROUP_ID}

🔧 **دستورات:**
/add @کانال - اضافه کردن کانال جدید
/channels - نمایش کانال‌ها
/stats - آمار ربات
/test - تست ربات
""")

@client.on(events.NewMessage(pattern='/add'))
async def add_channel_handler(event):
    """اضافه کردن کانال جدید"""
    try:
        args = event.message.text.split()
        if len(args) < 2:
            await event.reply("❌ فرمت: `/add @کانال`")
            return
        
        new_channel = args[1]
        
        # عضو شدن در کانال جدید
        await client(JoinChannelRequest(new_channel))
        AUTO_CHANNELS.append(new_channel)
        
        await event.reply(f"✅ کانال {new_channel} اضافه شد و رصد شروع شد!")
        logger.info(f"📢 کانال جدید اضافه شد: {new_channel}")
        
    except Exception as e:
        error_msg = str(e)
        if "USER_ALREADY_PARTICIPANT" in error_msg:
            AUTO_CHANNELS.append(new_channel)
            await event.reply(f"✅ قبلاً عضو بودم! کانال {new_channel} به لیست اضافه شد")
        else:
            await event.reply(f"❌ خطا: {error_msg}")

@client.on(events.NewMessage(pattern='/channels'))
async def channels_handler(event):
    """نمایش کانال‌های تحت نظر"""
    channels_list = "\n".join([f"• {channel}" for channel in AUTO_CHANNELS])
    await event.reply(f"📢 **کانال‌های تحت نظر:**\n{channels_list}")

@client.on(events.NewMessage(pattern='/stats'))
async def stats_handler(event):
    """آمار ربات"""
    await event.reply(f"""
📊 **آمار ربات اتوماتیک:**
• تعداد کانال‌ها: {len(AUTO_CHANNELS)}
• کانال اصلی: @lhamid669
• گروه مقصد: {TARGET_GROUP_ID}
• وضعیت: فعال 🟢
• حالت: اتوماتیک ⚡
• فوروارد: فعال ✅
    """)

@client.on(events.NewMessage(pattern='/test'))
async def test_handler(event):
    """تست ربات"""
    await event.reply("✅ ربات اتوماتیک فعال و آماده کار است!")

async def main():
    await client.start(bot_token=BOT_TOKEN)
    
    # تنظیمات اولیه
    await setup_bot()
    
    # اطلاعات ربات
    me = await client.get_me()
    logger.info(f"🤖 ربات: {me.first_name} (@{me.username})")
    
    await client.run_until_disconnected()

if __name__ == "__main__":
    print("🚀 در حال راه‌اندازی ربات اتوماتیک...")
    print(f"🎯 کانال‌های تحت نظر: {AUTO_CHANNELS}")
    print(f"🎯 گروه مقصد: {TARGET_GROUP_ID}")
    client.loop.run_until_complete(main())

