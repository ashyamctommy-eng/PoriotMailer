import telebot
import requests
import re
import os
import random
import uvicorn
import threading
from fastapi import FastAPI, Request

# --- SECURE CONFIGURATION VIA RENDER ---
BOT_TOKEN = os.environ.get("BOT_TOKEN")

if not BOT_TOKEN:
    print("[!] Error: BOT_TOKEN environment variable is missing!")
    import sys
    sys.exit(1)

try:
    bot = telebot.TeleBot(BOT_TOKEN)
except Exception as e:
    print(f"[!] Critical bot initialization failure: {e}")

app = FastAPI()
active_routing_matrix = {}

@app.get("/")
def home():
    return {"status": "PORIOT Core Active", "backbone": "NativeCodes"}

# --- TELEGRAM COMMAND HANDLERS ---
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "✨ *PORIOT区分 Premium Mail Engine 🥷*\n\n"
        "Powered by isolated high-velocity developer nodes.\n\n"
        "⚡ `/gen` - Spin up a smooth, instant-delivery inbox\n"
        "⚡ `/stop` - Destroy your active session routing\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "*Status:* Connected to NativeCodes Backbone"
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

@bot.message_handler(commands=['gen'])
def generate_premium_inbox(message):
    chat_id = message.chat.id
    
    for mailbox_id, cid in list(active_routing_matrix.items()):
        if cid == chat_id:
            del active_routing_matrix[mailbox_id]

    bot.send_message(chat_id, "⏳ Allocating high-retention email pipeline...", parse_mode="Markdown")

    try:
        # Automatically detects your live server URL assigned by Render
        render_external_url = os.environ.get('RENDER_EXTERNAL_URL', '').lower()
        if not render_external_url:
            bot.send_message(chat_id, "❌ Server hostname missing. Verify deployment settings.")
            return
            
        webhook_target_url = f"{render_external_url}/mail-incoming"
            
        api_response = requests.post(
            "https://api.telegamail.com/v1/mailboxes",
            json={"webhook_url": webhook_target_url},
            timeout=8
        )
        
        if api_response.status_code == 201:
            data = api_response.json()
            mailbox_id = data.get("id")
            allocated_email = data.get("address")
            
            active_routing_matrix[mailbox_id] = chat_id
            
            success_msg = (
                f"🎯 *YOUR TEMP INBOX IS LIVE!*\n\n"
                f"📧 `{allocated_email}`\n\n"
                f"⚡ _No polling loops. Messages will stream here instantly._"
            )
            bot.send_message(chat_id, success_msg, parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "⚠️ Backend pipeline rejected hook configuration. Try again.")
            
    except Exception as e:
        bot.send_message(chat_id, "❌ Infrastructure link timeout. Please hit `/gen` again.")

@bot.message_handler(commands=['stop'])
def stop_session(message):
    chat_id = message.chat.id
    purged = False
    for mailbox_id, cid in list(active_routing_matrix.items()):
        if cid == chat_id:
            del active_routing_matrix[mailbox_id]
            purged = True
    if purged:
        bot.reply_to(message, "🛑 *Session dropped.* Pipeline cleared cleanly.")
    else:
        bot.reply_to(message, "No active mail stream found to terminate.")

# --- FASTAPI LIVE WEBHOOK CORRIDOR ---
@app.post("/mail-incoming")
async def handle_incoming_webhook_payload(request: Request):
    try:
        payload = await request.json()
        mailbox_id = payload.get("mailbox_id")
        
        if mailbox_id in active_routing_matrix:
            target_chat_id = active_routing_matrix[mailbox_id]
            
            sender = payload.get("from", "Unknown Sender")
            subject = payload.get("subject", "No Subject")
            body = payload.get("text") or payload.get("html", "Empty Content")
            
            alert = (
                f"📩 *NEW MAIL RECEIVED!*\n"
                f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
                f"👤 *From:* `{sender}`\n"
                f"🏷️ *Subject:* {subject}\n\n"
                f"📝 *Content:*\n`{body[:800]}`"
            )
            if len(body) > 800:
                alert += "..."
                
            otp_match = re.search(r'\b\d{4,8}\b', body)
            if otp_match:
                alert += f"\n\n🚨 *EXTRACTED CODE:* `{otp_match.group()}`"
                
            bot.send_message(target_chat_id, alert, parse_mode="Markdown")
            return {"status": "success"}
            
        return {"status": "unrecognized_mailbox"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def launch_polling():
    bot.remove_webhook()
    print("[+] Telegram Long-Polling Thread Active")
    bot.infinity_polling(skip_pending=True)

if __name__ == "__main__":
    threading.Thread(target=launch_polling, daemon=True).start()
    print("[+] Launching Webhook Pipeline Gateway...")
    # Port must read dynamically from the environment for hosting platforms
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
          
