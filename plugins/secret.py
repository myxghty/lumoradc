import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
import db
import random


class Secret(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
@app_commands.command(name="super secret special admin comamnd",description="a very secretive command i wonder what it does")
async def secret(self,interaction:discord.Interaction):
    await interaction.response.send_message("[def not a rickroll, please click](https://youtu.be/dQw4w9WgXcQ?si=gXw7GdHE1Ig5-zo7)")


async def setup(bot):
    await bot.add_cog(Secret(bot))