import logging
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

# تنظیمات لاگ برای مشاهده خطاها
logging.basicConfig(level=logging.INFO)

# توکن ربات تلگرام
TELEGRAM_BOT_TOKEN = "7858530266:AAFYgcgbUMItCedX3tKZNGgSgAzwEdQhgkY"  # ← توکن خودت رو اینجا بذار

# فایل JSON اتصال به Google Sheets
GOOGLE_SHEET_JSON = "task-management-system-468011-f149fc757906.json"
SHEET_NAME = "Asalara Task Management"

# اتصال به Google Sheets
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEET_JSON, scope)
client = gspread.authorize(creds)
sheet = client.open(SHEET_NAME).sheet1

# هندلر پیام‌ها
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text
    sender_id = update.message.chat_id
    await update.message.reply_text(f"🔑 Chat ID شما: {sender_id}")

    try:
        # انتظار داریم پیام به این فرمت باشه:
        # Title: طراحی بنر
        # Description: طراحی بنر برای کمپین بازگشت به مدرسه
        # Assigned To: 123456789
        # Due Date: 2025-08-07

        lines = message.strip().split('\n')
        data = {}
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                data[key.strip()] = value.strip()

        # بررسی الزامات
        required_fields = ["Title", "Description", "Assigned To", "Due Date"]
        if not all(field in data for field in required_fields):
            await update.message.reply_text("⚠️ لطفاً همه‌ی اطلاعات تسک را به‌صورت کامل وارد کن:\n\nTitle:\nDescription:\nAssigned To:\nDue Date:")
            return

        # ذخیره در گوگل شیت
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sheet.append_row([
            data["Title"],
            data["Description"],
            data["Assigned To"],
            "Pending",
            data["Due Date"],
            now,
            str(sender_id)
        ])

        # ارسال پیام به Assigned To
        try:
            assigned_chat_id = int(data["Assigned To"])
            task_message = f"📌 تسک جدید برات ثبت شده:\n\n📝 {data['Title']}\n📄 {data['Description']}\n📅 موعد: {data['Due Date']}"
            await context.bot.send_message(chat_id=assigned_chat_id, text=task_message)
        except Exception as e:
            logging.error(f"خطا در ارسال پیام تسک: {e}")
            await update.message.reply_text("⚠️ تسک ثبت شد اما نتونستم پیام رو برای شخص مورد نظر بفرستم.")

        await update.message.reply_text("✅ تسک با موفقیت ثبت شد!")

    except Exception as e:
        logging.error(f"خطا در پردازش پیام: {e}")
        await update.message.reply_text("❌ خطا در ثبت تسک. لطفاً دوباره تلاش کن یا فرمت پیام رو چک کن.")

# اجرای ربات
if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ ربات در حال اجراست...")
    app.run_polling()
