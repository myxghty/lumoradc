import discord
from discord import app_commands
from discord.ext import commands

class Ping(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ping", description="checking ping")
    async def ping(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"latency is {self.bot.latency*1000}")

async def setup(bot):
    await bot.add_cog(Ping(bot))