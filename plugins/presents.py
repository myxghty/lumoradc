import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
import db
import random

items = {"coal":40,"pencil":25,"coin":20,"shovel":10,"laptop":4,"gold bar":1}

class CatchView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=30)
        self.caught = False
        self.dropper = None

    @discord.ui.button(label="Catch!", emoji="🎁", style=discord.ButtonStyle.green)
    async def catch(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.dropper is None or self.dropper != interaction.user.id:
            if self.caught == False:
                self.caught = True
                button.disabled = True
                db.add_score(interaction.user.id, 1)
                embed = discord.Embed(title="Present has been caught!", description=f"Present has been caught by {interaction.user.mention}", color=discord.Color.green())
                await interaction.response.edit_message(embed=embed, view=self)
         
            else:
                await interaction.response.send_message("this has already been claimed",ephemeral=True)
        else:
            await interaction.response.send_message("you can't claim your own drop", ephemeral=True)
    async def on_timeout(self):
        if self.caught:
            return
        for item in self.children:
            item.disabled = True
        embed=discord.Embed(title="Present has melted", description="The present melted away... 🫠", color=discord.Color.green())
        await self.message.edit(embed=embed, view=self)
class Presents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def present_drop(self, dropper=None):
        channel_id = int(os.getenv("channel"))
        channel = self.bot.get_channel(channel_id)
        embed = discord.Embed(title="🎁 A present has been found!", description="First to click **Catch!** gets it", color=discord.Color.red())
        view = CatchView()
        view.dropper = dropper
        view.message = await channel.send(embed=embed, view=view)


    async def cog_load(self):
        self.drop.start()


    async def cog_unload(self):
        self.drop.cancel()
    
    async def cog_app_command_error(self, interaction:discord.Interaction,error:app_commands.AppCommandError):
        if isinstance(error, app_commands.CommandOnCooldown):
            if error.retry_after > 60:
                await interaction.response.send_message(f"try again in {round(error.retry_after/60)} mins", ephemeral=True)
            else:
                await interaction.response.send_message(f"try again in {round(error.retry_after)} secs", ephemeral=True)
        else:
            print(error)



    @tasks.loop(minutes=60)
    async def drop(self):
        await self.present_drop()


    @drop.before_loop
    async def before_drop(self):
        await self.bot.wait_until_ready()
    
    @app_commands.command(name="leaderboard",description="shows the leaderboard")
    async def leaderboard(self, interaction:discord.Interaction):
        embed = discord.Embed(title="🏆 LeaderBoard", description=db.top_10(), color=discord.Color.gold())
        embed.set_footer(text="Catch presents and climb the leaderboard")
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="drop",description="to drop in a present")
    @app_commands.checks.cooldown(1, 300)
    async def present(self, interaction:discord.Interaction):
        await self.present_drop(interaction.user.id)
        await interaction.response.send_message("the present has been dropped", ephemeral=True)

    @app_commands.command(name="stats",description="check your stats")
    async def stats(self,interaction:discord.Interaction, user:discord.User=None):
        b = user or interaction.user
        a = db.fetch_score(b.id)
        await interaction.response.send_message(f"{b.mention} has {a} presents")

    @app_commands.command(name="gift",description="give your presents to another user")
    async def gift(self, interaction:discord.Interaction,user:discord.User, * ,amount:int):
        a=db.fetch_score(interaction.user.id)
        if user.bot:
            await interaction.response.send_message("cannot send presents to bots", ephemeral=True)
        else:
            if amount <1:
                await interaction.response.send_message("enter a valid number of presents to be sent",ephemeral=True)
            else:
                if a<amount:
                    await interaction.response.send_message(f"you only have {a} presents",ephemeral=True)
                else:
                    if user.id == interaction.user.id:
                        await interaction.response.send_message("can't send your presents to yourself", ephemeral=True)
                    else:
                        db.gift(interaction.user.id, amount, user.id)
                        await interaction.response.send_message(f"sent {user.mention} {amount} presents")

    @app_commands.command(name="open",description="open your presents")
    async def open(self,interaction:discord.Interaction):
        b= db.fetch_score(interaction.user.id)
        if b > 0:
            a = random.choices(list(items), weights= items.values())[0]
            db.add_items(interaction.user.id,a,1)
            db.remove_score(interaction.user.id,1)
            await interaction.response.send_message(f"you got {a}!")
        else:
            await interaction.response.send_message("you don't have any presents",ephemeral=True)
    
    @app_commands.command(name="inventory",description="see the items you own")
    async def inv(self,interaction:discord.Interaction,user:discord.User=None):
        a = user or interaction.user
        b = db.fetch_items(a.id)
        embed=discord.Embed(title=f"{a.display_name}'s Inventory", description=b, color=discord.Color.purple())
        await interaction.response.send_message(embed=embed)
async def setup(bot):
    await bot.add_cog(Presents(bot))