import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# 🔹 Bot Token environment variable se lo (Railway ya local)
import os
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

BASE_URL = "https://emailfake.com"

# Temporary email store
user_emails = {}

# -------- Commands -------- #

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Type /newmail to get a fake email address.")

async def newmail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    r = requests.get(BASE_URL)
    if r.status_code == 200:
        start = r.text.find("value=\"") + 7
        end = r.text.find("\"", start)
        email = r.text[start:end]
        user_emails[update.effective_user.id] = email
        await update.message.reply_text(f"📧 Your fake email:\n`{email}`", parse_mode="Markdown")
    else:
        await update.message.reply_text("❌ Failed to fetch email. Try again later.")

async def inbox(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_emails:
        await update.message.reply_text("⚠️ Please use /newmail first.")
        return

    email = user_emails[user_id]
    domain = email.split("@")[1]
    username = email.split("@")[0]
    url = f"https://emailfake.com/{domain}/{username}"

    r = requests.get(url)
    if "mail-list" in r.text:
        await update.message.reply_text(f"📨 Inbox for {email}:\n🔗 {url}")
    else:
        await update.message.reply_text("📭 No new messages right now.")

# -------- Main -------- #

def main():
    if not BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN not found in environment.")
        return

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("newmail", newmail))
    app.add_handler(CommandHandler("inbox", inbox))

    print("✅ Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
