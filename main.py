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
    print(f"synced {len(synced)} commands")
    print(f"logged in as {bot.user}")

@bot.tree.command(name="ping",description="checking ping")
async def ping(interaction:discord.Interaction):
    await interaction.response.send_message(f"pong, ping is {bot.latency*1000}")



bot.run(token)