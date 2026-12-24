import discord
from discord import app_commands
from discord.ext import commands
from PIL import Image, ImageDraw
from datetime import timedelta
import io
import asyncio

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="purge",description="delete messages")
    @app_commands.default_permissions(manage_messages=True)
    @app_commands.checks.has_permissions(manage_messages=True)
    async def purge(self, interaction:discord.Interaction, amount:app_commands.Range[int, 1, 100]):
        await interaction.response.defer(ephemeral=True)
        deleted =await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"deleted {len(deleted)} messages", ephemeral=True)

    @app_commands.command(name="timeout",description="put someone in timeout")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def timeout(self,interaction:discord.Interaction,user:discord.Member, minutes:app_commands.Range[int, 1, 100],reason:str):
        if user.id != interaction.user.id and user.id != self.bot.user.id:
            await user.timeout(timedelta(minutes=minutes), reason=reason)
            await interaction.response.send_message(f"{user} has been put in timeout for {minutes}, reason: {reason}")

async def setup(bot):
    await bot.add_cog(Moderation(bot))