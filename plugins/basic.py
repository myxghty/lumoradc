import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
import db
import random

activities = [
    discord.Game("a totally fair coinflip"),
    discord.Game("hide and seek with presents"),
    discord.Activity(type=discord.ActivityType.watching, name="cats meow"),
    discord.Activity(type=discord.ActivityType.watching, name="you lose your monis"),
    discord.Activity(type=discord.ActivityType.listening, name="Spotify"),
    discord.Activity(type=discord.ActivityType.competing, name="the naughty list"),
    discord.activity.Streaming(name="everything is flooding oh no",url="https://www.twitch.tv/js_ncs"),
    discord.CustomActivity(name="🎁 try /drop"),
    discord.CustomActivity(name="at /work, do not disturb"),
]

def get_progress(exp):
    needed = 3
    while exp >= needed:
        exp -= needed
        needed *= 2
    return exp, needed 

def get_level(exp):
    level = 0
    needed = 3
    while exp >= needed:
        level += 1
        exp -= needed
        needed *= 2
    return level

class Basic(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    async def cog_load(self):
        self.status.start()


    async def cog_unload(self):
        self.status.cancel()

    @tasks.loop(minutes=5)
    async def status(self):
        await self.bot.change_presence(activity = random.choice(activities))

    @status.before_loop
    async def before_status(self):
        await self.bot.wait_until_ready()
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or message.guild is None:
            return

        a = get_level(db.fetch_levels(message.author.id))
        db.add_levels(message.author.id, 1)
        exp = db.fetch_levels(message.author.id)
        c = get_level(exp) 

        if c > a:
            embed = discord.Embed(title=f"{message.author.display_name} LEVELED UP", description=f"{message.author.mention} has leveled up to level {c}!", color=discord.Color.teal())
            embed.set_thumbnail(url=message.author.display_avatar.url)
            a = 3 * c
            db.add_items(message.author.id,"money",a)
            embed.set_footer(text=f"and earned {a} monis")
            await message.channel.send(embed=embed)           

    @app_commands.command(name="level", description="check your level")
    async def level(self, interaction: discord.Interaction, user: discord.User = None):
        target = user or interaction.user
        exp = db.fetch_levels(target.id)
        have, need = get_progress(exp)
        current = get_level(exp)

        filled = int(have / need * 10)
        bar = "🟩" * filled + "⬛" * (10 - filled)

        embed = discord.Embed(
            title=f"⭐ Level {current}",
            description=f"{target.mention}\n\n{bar}\n**{have}/{need}** messages to level {current + 1}",
            color=discord.Color.gold(),
        )
        embed.set_thumbnail(url=target.display_avatar.url)
        embed.set_footer(text=f"{exp} messages in total")
        await interaction.response.send_message(embed=embed)

    

async def setup(bot):
    await bot.add_cog(Basic(bot))