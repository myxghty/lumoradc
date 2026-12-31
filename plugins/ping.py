import discord
from discord import app_commands
from discord.ext import commands
import time
import os
import db


started = discord.utils.utcnow()

class NerdView(discord.ui.View):
    @discord.ui.button(label="🤓", style=discord.ButtonStyle.grey)
    async def nerd(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed=discord.Embed(title="stats for nerds",description="stats for operation of the bot and health of db")
        embed.add_field(name="latency",value=f"Client: {round(interaction.client.latency*1000)}ms")
        embed.add_field(name="server count",value=len(interaction.client.guilds))
        embed.add_field(name="number of operational commands",value=len(interaction.client.tree.get_commands(guild=discord.Object(id=int(os.getenv("guild"))))))
        embed.add_field(name="version",value=discord.__version__)
        embed.add_field(name="made by",value="<@773412208515612692>")
        try:
            start = time.perf_counter()
            db.top_10()
            health = f"OK, {(time.perf_counter() - start) * 1000:.1f}ms"
        except Exception:
            health = "down"
        embed.add_field(name="database health", value=health)
        embed.add_field(name="online since", value=discord.utils.format_dt(started, "R"))
        await interaction.response.send_message(embed=embed, ephemeral=True)

class Ping(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ping", description="checking ping")
    async def ping(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"latency is {round(self.bot.latency*1000)}ms",view=NerdView())

async def setup(bot):
    await bot.add_cog(Ping(bot))