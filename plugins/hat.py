import discord
from discord import app_commands
from discord.ext import commands
from PIL import Image, ImageDraw
import io

class Hat(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="hat",description="Make your avatar wear a christmas hat")
    async def hat(self, interaction: discord.Interaction, user: discord.Member = None):
        await interaction.response.defer()
        target = user or interaction.user
        ava = await target.display_avatar.read()
        avatar = Image.open(io.BytesIO(ava)).convert("RGBA").resize((256, 256))
        canvas = Image.new("RGBA", (256, 336), (0, 0, 0, 0))
        mask = Image.new("L", (1024, 1024), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 1024, 1024), fill=255)
        mask = mask.resize((256,256))
        canvas.paste(avatar, (0, 80), mask)
        draw = ImageDraw.Draw(canvas)
        draw.polygon([(40, 130), (216, 130), (190, 15)], fill="red")
        draw.rounded_rectangle((30, 115, 226, 150), radius=15, fill="white")
        draw.ellipse((172, 0, 208, 36), fill="white")
        buf = io.BytesIO()
        canvas.save(buf, "PNG")
        buf.seek(0)
        await interaction.followup.send(file=discord.File(buf, "hat.png"))


async def setup(bot):
    await bot.add_cog(Hat(bot))