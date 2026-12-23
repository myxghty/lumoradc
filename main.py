import discord
import os
from discord.ext import commands
import asyncio
from dotenv import load_dotenv
load_dotenv()
token = os.getenv("token")
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix = ".",intents=intents)
GUILD = discord.Object(id=os.getenv("guild"))

@bot.event
async def on_ready():
    print("syncing")
    bot.tree.copy_global_to(guild=GUILD)
    synced = await bot.tree.sync(guild=GUILD)
    bot.tree.clear_commands(guild=None)
    await bot.tree.sync()
    print(f"synced {len(synced)} commands")
    print(f"logged in as {bot.user}")

@bot.event
async def setup_hook():
    for file in os.listdir("plugins"):
        if file.endswith(".py"):
            if file.startswith("_"):
                continue
            else:
                try:
                    await bot.load_extension(f"plugins.{file[:-3]}")
                    print(f"Loaded plugins.{file}")
                except Exception as e:
                    print(f"plugin {file} has error: {e}")

bot.run(token)