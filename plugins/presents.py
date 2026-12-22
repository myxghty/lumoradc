import discord
from discord import app_commands
from discord.ext import commands, tasks
import os

class CatchView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
        self.caught = False

    @discord.ui.button(label="Catch!", emoji="🎁", style=discord.ButtonStyle.green)
    async def catch(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.caught == False:
            self.caught = True
            button.disabled = True
            await interaction.response.edit_message(content=f"Caught by {interaction.user.mention}!", view=self)
         
        else:
            await interaction.response.send_message("this has already been claimed",ephemeral=True)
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
        embed = discord.Embed(title="🎁 A present fell from the sky!", description="First to click **Catch!** gets it", color=discord.Color.red())
        await channel.send(embed=embed, view=CatchView())


    @drop.before_loop
    async def before_drop(self):
        await self.bot.wait_until_ready()



async def setup(bot):
    await bot.add_cog(Presents(bot))