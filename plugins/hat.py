import discord
from discord import app_commands
from discord.ext import commands
from PIL import Image, ImageDraw
import io
import db

hats = {"santa":"santa.png","top hat":"top_hat.png","antelers cap":"antler_hat.png","golden hat":"golden_hat.png","2027_hat":"hat_2027.png"}

class Hat(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="hat", description="Make your avatar wear a christmas hat")
    @app_commands.choices(item=[app_commands.Choice(name=h, value=h) for h in hats])
    async def hat(self, interaction: discord.Interaction, item:str="santa"):
        target = interaction.user
        if item in hats:
            if item == "santa" or db.fetch_item(target.id, item):
                await interaction.response.defer()
                # avatar
                ava = await target.display_avatar.read()
                avatar = Image.open(io.BytesIO(ava)).convert("RGBA").resize((256, 256))

                # circle mask: white = keep, black = cut away
                mask = Image.new("L", (256, 256), 0)
                ImageDraw.Draw(mask).ellipse((0, 0, 255, 255), fill=255)

                # blank see-through canvas, avatar goes 80px down to leave room for the hat
                canvas = Image.new("RGBA", (256, 336), (0, 0, 0, 0))
                canvas.paste(avatar, (0, 80), mask)

                # hat on top, using itself as the mask
                hat = Image.open(f"assets/hats/{hats[item]}").convert("RGBA").resize((256, 336))
                canvas.paste(hat, (0, 0), hat)

                # save to memory and send
                buf = io.BytesIO()
                canvas.save(buf, "PNG")
                buf.seek(0)
                await interaction.followup.send(file=discord.File(buf, "hat.png"))
            else:
                await interaction.response.send_message("try buying the hat first",ephemeral=True)
        else:
            await interaction.response.send_message("hat not found",ephemeral=True)
            return
async def setup(bot):
    await bot.add_cog(Hat(bot))