import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
import db

class CatchView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=30)
        self.caught = False

    @discord.ui.button(label="Catch!", emoji="🎁", style=discord.ButtonStyle.green)
    async def catch(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.caught == False:
            self.caught = True
            button.disabled = True
            db.add_score(interaction.user.id, 1)
            await interaction.response.edit_message(content=f"Caught by {interaction.user.mention}!", view=self)
         
        else:
            await interaction.response.send_message("this has already been claimed",ephemeral=True)
    async def on_timeout(self):
        if self.caught:
            return
        for item in self.children:
            item.disabled = True
        await self.message.edit(content="The present melted away... 🫠", view=self)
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
        embed = discord.Embed(title="🎁 A present has been found!", description="First to click **Catch!** gets it", color=discord.Color.red())
        view = CatchView()
        view.message = await channel.send(embed=embed, view=view)


    @drop.before_loop
    async def before_drop(self):
        await self.bot.wait_until_ready()
    
    @app_commands.command(name="leaderboard",description="shows the leaderboard")
    async def leaderboard(self, interaction:discord.Interaction):
        embed = discord.Embed(title="🏆 LeaderBoard", description=db.top_10(), color=discord.Color.gold())
        embed.set_footer(text="Catch presents and climb the leaderboard")
        await interaction.response.send_message(embed=embed)



async def setup(bot):
    await bot.add_cog(Presents(bot))