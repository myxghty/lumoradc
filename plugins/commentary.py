import discord
from discord import app_commands
from discord.ext import commands
import time
import os
import db


class Commentary(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="commentary", description="to check dev's commentary")
    async def Commentary(self, interaction: discord.Interaction):
        embed = discord.Embed(title="Commentary on my project", color=discord.Color.gold())
        embed.add_field(name="Introduction", value="This is a commentary explaining how the different parts of this bot work, and how I grew it up to this point.", inline=False)
        embed.add_field(name="main.py", value="I was brainstorming ideas for a project, and that's when I looked at where I could really put my skills to use. The love of making Discord bots stuck around, so I started creating Lumora, a fun moderation bot that still lacks a face and bio (that might have been updated by the time you, the reader, see this).", inline=False)
        embed.add_field(name="plugins", value="Plugins are modules you can add or delete to customise the bot to your liking. As this is fully open source, you can make your own plugin and add it to the bot. To see how, refer to the README. When main.py is run, it goes through every .py file in the plugins folder and tries to load its commands. If one fails, it prints the error and moves on.", inline=False)
        embed.add_field(name="db.py", value="Obviously, every project that has an inventory and items needs a database, so I use SQLite to store users' items, presents, monis and streaks. This way I can access them easily and quickly.", inline=False)
        embed.add_field(name="presents.py", value="This was the most time-consuming file in the entire bot, and it kinda deserves its spot, as it has the most commands and is packed with fun: /buy, /shop, /work, money and a whole ecosystem. I built it piece by piece over 2 ish weeks so it now has /daily /level leaderboard fun games and so much more to explore ", inline=False)
        embed.add_field(name="moderation.py", value="This hosts all the moderation commands, with safety nets so no junior mod can ban, kick or timeout a mod higher than them. It currently has 7 commands and is very easy to use.", inline=False)
        embed.add_field(name="hat.py", value="hat.py holds hats. Yes, hats. Try /hat and see its magic :p, hats used to be a computer drawn hat which then I used kleki to draw hats of my own and use them took about an hr in total I will admit, altho not the best I'm getting better slowly", inline=False)
        embed.add_field(name="Super secret command", value="It's too secretive, I can't talk about it here.", inline=False)
        embed.add_field(name="basic.py", value="basic.py holds all the normal essentials an everyday bot needs.", inline=False)
        embed.add_field(name="ping", value="Created to first test the bot, but now it also has a hidden debug menu to check stats if I ever need to. I thought of making the menu interactive, but giving everyone that permission would be very bad, hence scrapped.", inline=False)
        embed.add_field(name="commentary.py", value="To be completely honest, this is here because of the Battletown quest, but I found it quite fun to explain my project in detail like this. I'd really like to thank Battletown for giving me a chance at this, I'm very grateful.", inline=False)
        embed.add_field(name="Extra notes", value="There were so many things I thought were good one day but changed my mind about the next, so this project has kept me happy, sad, angry and everything in between. I never thought I'd be able to create a Discord bot like this. I'd like to thank Battletown and Hack Club for this chance.", inline=False)
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Commentary(bot))