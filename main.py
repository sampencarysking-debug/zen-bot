import os
import discord
from discord.ext import commands
from groq import Groq
from flask import Flask
import threading

# Flask biar Render gak matiin bot
app = Flask(__name__)
@app.route('/')
def home():
    return "Zen Bot is online!"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_flask, daemon=True).start()

# Discord Bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await bot.change_presence(activity=discord.Game(name="Chat with Zen"))

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    # Balas kalau di-mention atau DM
    if bot.user in message.mentions or isinstance(message.channel, discord.DMChannel):
        async with message.channel.typing():
            try:
                chat = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "Kamu adalah Zen, asisten AI yang santai, lucu, dan membantu. Jawab dalam Bahasa Indonesia gaul tapi sopan."},
                        {"role": "user", "content": message.content.replace(f"<@{bot.user.id}>", "").strip()}
                    ],
                    max_tokens=500
                )
                await message.reply(chat.choices[0].message.content)
            except Exception as e:
                await message.reply(f"Error: {e}")
    await bot.process_commands(message)

bot.run(os.environ.get("DISCORD_TOKEN"))
