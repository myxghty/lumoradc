import discord
import os
from discord.ext import commands
import asyncio
from dotenv import load_dotenv
load_dotenv()
token = os.getenv("token")

bot = commands.Bot(command_prefix = ".",intents=discord.Intents.default())

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"logged in as {bot.user}")

@bot.tree.command(name="ping",description="checking ping")
async def ping(self, interaction:discord.Interaction):
    await interaction.response.send_message(f"pong, ping is {bot.latency}")

bot.run(token)