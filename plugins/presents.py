import discord
from discord import app_commands
from discord.ext import commands, tasks
import os

class Presents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


    async def cog_load(self):
        self.drop.start()


    async def cog_unload(self):
        self.drop.cancel()


    @tasks.loop(seconds=30)
    async def drop(self):
        channel_id = int(os.getenv("channel"))
        channel = self.bot.get_channel(channel_id)
        await channel.send("droppin in")

    @drop.before_loop
    async def before_drop(self):
        await self.bot.wait_until_ready()



async def setup(bot):
    await bot.add_cog(Presents(bot))