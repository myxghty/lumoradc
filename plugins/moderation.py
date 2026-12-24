import discord
from discord import app_commands
from discord.ext import commands
from PIL import Image, ImageDraw
from datetime import timedelta
import io
import asyncio
import db



class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def checks(self,mod:discord.Member,target:discord.Member):
        if mod.id != target.id and target.id != self.bot.user.id:
            if mod.top_role > target.top_role or mod.id == mod.guild.owner_id:
                return 1
            else:
                return 2
        else:
            return 0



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
        result = self.checks(interaction.user, user)
        if result==1:
            await user.timeout(timedelta(minutes=minutes), reason=reason)
            await interaction.response.send_message(f"{user.mention} has been put in timeout for {minutes} minute(s), reason: {reason}")
        elif result == 2:
            await interaction.response.send_message("they are of same or higher role")
        else:
            await interaction.response.send_message("can't do that to yourself or me")

    @app_commands.command(name="kick",description="kick someone out of the server")
    @app_commands.default_permissions(kick_members=True)
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(self,interaction:discord.Interaction,user:discord.Member,reason:str):
        result = self.checks(interaction.user, user)
        if result==1:
            await user.kick(reason=reason)
            await interaction.response.send_message(f"{user.mention} has been kicked for {reason}")
        elif result == 2:
            await interaction.response.send_message("they are of same or higher role")
        else:
            await interaction.response.send_message("can't do that to yourself or me")

    @app_commands.command(name="ban",description="ban someone from the server")
    @app_commands.default_permissions(ban_members=True)
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(self,interaction:discord.Interaction,user:discord.Member,reason:str):
        result = self.checks(interaction.user, user)
        if result==1:
            await user.ban(reason=reason)
            await interaction.response.send_message(f"{user.mention} has been banned for {reason}")
        elif result == 2:
            await interaction.response.send_message("they are of same or higher role")
        else:
            await interaction.response.send_message("can't do that to yourself or me")

    @app_commands.command(name="warn",description="warn someone")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def warn(self,interaction:discord.Interaction,user:discord.Member,reason:str):
        result = self.checks(interaction.user, user)
        if result==1:
            db.add_warning(user.id,interaction.user.id,reason=reason)
            await interaction.response.send_message(f"{user.mention} has been warned for {reason}")
        elif result == 2:
            await interaction.response.send_message("they are of same or higher role")
        else:
            await interaction.response.send_message("can't do that to yourself or me")
    
    @app_commands.command(name="warning",description="check your warnings count")
    async def warning(self,interaction:discord.Interaction,user:discord.Member=None):
        b= user or interaction.user
        a=len(db.fetch_warning(b.id))
        await interaction.response.send_message(f"{b.mention} has {a} warnings")

    @app_commands.command(name="clearwarn",description="clear someone's warnings")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def clearwarn(self,interaction:discord.Interaction,user:discord.Member,amount:app_commands.Range[int,1]=1):
        result = self.checks(interaction.user, user)
        if result==1:
            a = db.remove_warning(user.id,amount=amount)
            await interaction.response.send_message(f"removed {a} warns from {user.mention}")
        elif result == 2:
            await interaction.response.send_message("they are of same or higher role")
        else:
            await interaction.response.send_message("can't do that to yourself or me")
    
    @app_commands.command(name="whois",description="check who that user is")
    async def whois(self,interaction:discord.Interaction,user:discord.Member=None):
        d = user or interaction.user
        a = discord.utils.format_dt(d.joined_at, "D")
        names = [role.mention for role in d.roles[1:]]
        text = " ".join(names) or "none"
        b = text
        c = discord.utils.format_dt(d.created_at, "D")
        embed=discord.Embed(title=f"{d.display_name}",description=d.mention,color=discord.Color.random())
        embed.set_thumbnail(url=d.display_avatar.url)
        embed.add_field(name="joined date", value=a,inline=False)
        embed.add_field(name="account created on",value=c,inline=False)
        embed.add_field(name="roles",value=b,inline=False)
        await interaction.response.send_message(embed=embed)
async def setup(bot):
    await bot.add_cog(Moderation(bot))