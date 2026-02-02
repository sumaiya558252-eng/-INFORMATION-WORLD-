# -*- coding: utf-8 -*-
import os, json, lzma, asyncio, telebot, threading
from telethon import TelegramClient

# --- CONFIGURATION ---
MASTER_ID = 1938591484
API_ID = 37691616
API_HASH = '68516465d3e54df8ef89b39cf3115429'
BOT_TOKEN = '8529356090:AAEiOzSTE6UjYy-rrV7823eYCijN37rZIkM'
DB_FILE = "infoworld_core.bin"

# NODES: 20 PRE-CONFIGURED FREE DATA SOURCES
NODES = [
    '@TrueCallerBot', '@EyeconBot', '@SangMataInfo_bot', '@GetContactBot', 
    '@RealCallerBot', '@NID_Info_BD_Bot', '@Smart_NID_Bot', '@BD_Data_Search_Bot',
    '@User_Info_Finder_Bot', '@BD_Details_Bot', '@IP_Tracker_Bot', '@Location_Finder_Bot', 
    '@Phone_Tracker_PRO_bot', '@OSINT_Robot', '@Find_My_Device_Bot', '@Social_Search_Bot', 
    '@Email_OSINT_Bot', '@Username_Tracker_Bot', '@Insta_Data_Bot', '@Global_Records_Bot'
]

bot = telebot.TeleBot(BOT_TOKEN, threaded=True)
client = TelegramClient('iw_session', API_ID, API_HASH)
db_lock = threading.Lock()
loop = asyncio.new_event_loop()

# --- CORE DATABASE ENGINE (LZMA BINARY) ---
class IWCore:
    def __init__(self):
        self.vault = self._load()

    def _load(self):
        if os.path.exists(DB_FILE):
            try:
                with open(DB_FILE, "rb") as f:
                    return json.loads(lzma.decompress(f.read()).decode())
            except Exception:
                pass
        return {"brain": {}, "logs": []}

    def save(self):
        with db_lock:
            with open(DB_FILE, "wb") as f:
                f.write(lzma.compress(json.dumps(self.vault).encode()))

CORE = IWCore()

# --- NON-INTERACTIVE START ---
async def start_client_session():
    # This will skip interactive input if session file exists
    await client.connect()
    if not await client.is_user_authorized():
        print("⚠️ ACTION REQUIRED: Run this locally ONCE to generate iw_session.session")
    else:
        print("✅ CLIENT CONNECTED SUCCESSFULLY")

def start_telethon():
    asyncio.set_event_loop(loop)
    loop.run_until_complete(start_client_session())
    loop.run_forever()

threading.Thread(target=start_telethon, daemon=True).start()

async def hunt_target(target, chat_id):
    for node in NODES:
        try:
            await client.send_message(node, target)
            await asyncio.sleep(3.5)
            async for message in client.iter_messages(node, limit=1):
                if message.text:
                    bot.send_message(chat_id, f"📡 NODE: {node}\n📜 DATA:\n{message.text}")
        except Exception:
            continue

# --- MASTER COMMANDS ---
@bot.message_handler(commands=['hunt'])
def hunt_cmd(m):
    if m.from_user.id != MASTER_ID:
        return
    target = m.text.replace("/hunt", "").strip()
    if not target:
        return
    bot.send_message(m.chat.id, f"🌐 [ INFORMATION WORLD ]\nSCANNING: `{target}`")
    asyncio.run_coroutine_threadsafe(hunt_target(target, m.chat.id), loop)

@bot.message_handler(func=lambda m: True)
def brain_logic(m):
    if m.from_user.id != MASTER_ID:
        return
    text = m.text.lower().strip()
    if text in CORE.vault["brain"]:
        bot.reply_to(m, CORE.vault["brain"][text])
    elif "=" in text:
        k, v = text.split("=", 1)
        CORE.vault["brain"][k.strip()] = v.strip()
        CORE.save()
        bot.reply_to(m, "SUCCESS: DATA SECURED.")

if __name__ == "__main__":
    bot.infinity_polling(skip_pending=True)
    
