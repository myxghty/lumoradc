import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
import db
import random
import asyncio

shop_items = {"coal":2,"pencil":4,"old coin":6,"anteler hat":10,"top hat":13,"laptop":20,"golden hat":50,"worker":100}
openable = {"coal":40,"pencil":25,"old coin":20,"shovel":10,"laptop":4,"gold bar":1}
questions = ["What must break before you use it?","I grow shorter as I burn and start out tall. What am I?","Which month contains 28 days?","What holds water despite being full of holes?","What question can never be answered with 'yes'?","What stays ahead of you yet remains invisible?","I respond without ears, speak without a mouth, and wake with wind. What am I?"]
answers = ["egg","candle","all","sponge","are you asleep","future","echo"]
riddles = dict(zip(questions, answers))
excuses = [
    "the coin landed on its side. that counts as a loss. i checked.",
    "a pigeon stole the coin mid-air. the pigeon thanks you for your monis.",
    "it was heads. no wait, tails. whichever one you didn't pick.",
    "the coin is still in the air. we've decided not to wait.",
    "santa saw you gambling. santa is disappointed.",
    "you won, just kidding.",
    "the coin rolled under the fridge. the house keeps the monis until it's found.",
    "an elf caught the coin and ran. we don't chase elves.",
    "the coin asked for a lawyer. your monis are covering the fees.",
    "it landed on the correct side, but with a bad attitude.",
    "your guess was right, just in a different universe.",
    "the coin melted. you know how the air is around here.",
    "we flipped it again, just to be sure. you lost both times.",
    "bad luck, it's a very lucky coin. for me.",
    "your monis have gone to a better place. my pocket.",
]

beats = {"rock": "scissors", "paper": "rock", "scissors": "paper"}

class ChallengeView(discord.ui.View):
    def __init__(self, challenger, opponent, bet):
        super().__init__(timeout=60)
        self.challenger = challenger
        self.opponent = opponent
        self.bet = bet
    
    @discord.ui.button(label="Accept",style=discord.ButtonStyle.green)
    async def accept(self,interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id == self.opponent.id:
            view = PickView(self.challenger, self.opponent, self.bet)
            view.message = interaction.message
            await interaction.response.edit_message(content="Opponent has accepted, Pick your pick!",view=view)
            self.stop()
        else:
            await interaction.response.send_message("it is not your game",ephemeral=True)

    @discord.ui.button(label="Decline",style=discord.ButtonStyle.red)
    async def decline(self,interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id == self.opponent.id:
            await interaction.response.edit_message(content="Opponent has declined",view=None)
            self.stop()
        else:
            await interaction.response.send_message("it is not your game",ephemeral=True)

class PickView(discord.ui.View):
    def __init__(self, challenger, opponent, bet):
        super().__init__(timeout=60)
        self.challenger = challenger
        self.opponent = opponent
        self.bet = bet
        self.picks = {}

    async def on_timeout(self):
        await self.message.edit(content="time's up, no monis lost", view=None)

    async def picker(self,interaction:discord.Interaction,choice):
        if interaction.user.id in (self.challenger.id, self.opponent.id):
            if interaction.user.id not in self.picks:
                self.picks[interaction.user.id]= choice
                if len(self.picks) == 2:
                    if self.picks[self.challenger.id] == self.picks[self.opponent.id]:
                        await interaction.response.edit_message(content=f"{self.challenger.mention} has picked {self.picks[self.challenger.id]} and {self.opponent.mention} has picked {self.picks[self.opponent.id]}, it's a draw",view=None)
                        self.stop()
                    elif beats[self.picks[self.challenger.id]] == self.picks[self.opponent.id]:
                        db.remove_items(self.opponent.id,"money",self.bet)
                        db.add_items(self.challenger.id,"money",self.bet)
                        await interaction.response.edit_message(content=f"{self.challenger.mention} has picked {self.picks[self.challenger.id]} and {self.opponent.mention} has picked {self.picks[self.opponent.id]}, {self.challenger.mention} wins",view=None)
                        self.stop()
                    else:
                        db.remove_items(self.challenger.id,"money",self.bet)
                        db.add_items(self.opponent.id,"money",self.bet)
                        await interaction.response.edit_message(content=f"{self.challenger.mention} has picked {self.picks[self.challenger.id]} and {self.opponent.mention} has picked {self.picks[self.opponent.id]}, {self.opponent.mention} wins",view=None)
                        self.stop()
                else:
                    await interaction.response.send_message("waiting for opponent to pick", ephemeral=True)
            else:
                await interaction.response.send_message("you've already chosen",ephemeral=True)
        else:
            await interaction.response.send_message("this is not your game",ephemeral=True)

    @discord.ui.button(label="🪨", style=discord.ButtonStyle.grey)
    async def rock(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.picker(interaction, "rock")

    @discord.ui.button(label="📄", style=discord.ButtonStyle.grey)
    async def paper(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.picker(interaction, "paper")

    @discord.ui.button(label="✂️", style=discord.ButtonStyle.grey)
    async def scissors(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.picker(interaction, "scissors")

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
            if error.retry_after > 3600:
                await interaction.response.send_message(f"try again in {round(error.retry_after/3600)} hours", ephemeral=True)
            else:
                if error.retry_after > 60:
                    await interaction.response.send_message(f"try again in {round(error.retry_after/60)} mins", ephemeral=True)
                else:
                    await interaction.response.send_message(f"try again in {round(error.retry_after)} secs", ephemeral=True)
        else:
            print(error)

    def adding_streak(self, user:discord.Member):
        a=db.fetch_streak(user.id)+1
        db.set_streaks(user.id, a)
        return a


    @tasks.loop(minutes=2)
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
        c = db.fetch_item_quan(b.id,"money")
        d = db.fetch_items(b.id)
        embed = discord.Embed(title=f"{b.display_name}'s Profile", color=discord.Color.teal())
        embed.set_thumbnail(url=b.display_avatar.url)
        embed.add_field(name="monis", value=c, inline=True)
        embed.add_field(name="presents", value=a, inline=True)
        embed.add_field(name="Inventory",value=d,inline=False) 
        await interaction.response.send_message(embed=embed)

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
            a = random.choices(list(openable), weights= openable.values())[0]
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
        embed.set_footer(text=f"you have {db.fetch_item_quan(a.id,"money")} monis")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="sell",description="sell your stuff")    
    async def sell(self,interaction:discord.Interaction, item:str, amount:app_commands.Range[int, 1]):
        a = db.fetch_item(interaction.user.id, item)
        if item in shop_items:
            if a:
                a=db.fetch_item_quan(interaction.user.id,item)
                if a<amount:
                    await interaction.response.send_message("Not enough items in inventory",ephemeral=True)
                else:
                    db.remove_items(interaction.user.id,item,amount)
                    db.add_items(interaction.user.id,"money",(shop_items[item]//2)*amount)
                    await interaction.response.send_message(f"succesfully sold {amount} {item}")
            else:
                await interaction.response.send_message("item not found in inventory",ephemeral=True)
        else:
            await interaction.response.send_message(f"cannot sell {item}",ephemeral=True)

    @app_commands.command(name="shop",description="somewhere to use your monis")
    async def shop(self,interaction:discord.Interaction):
        lines = [f"{name} - {price} monis" for name, price in shop_items.items()]
        embed=discord.Embed(title="shop", description="\n".join(lines), color=discord.Color.blurple())
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="buy",description="to buy the item from the shop")
    async def buy(self, interaction:discord.Interaction,item:str,amount:app_commands.Range[int, 1]=1):
        a=db.fetch_item_quan(interaction.user.id,"money")
        if item not in shop_items:
            await interaction.response.send_message(f"{item} is not in the shop",ephemeral=True)
        else:
            if a < shop_items[item]*amount:
                await interaction.response.send_message("you don't have enough monis",ephemeral=True)
            else:
                db.remove_items(interaction.user.id,"money",shop_items[item]*amount)
                db.add_items(interaction.user.id,item,amount)
                await interaction.response.send_message(f"bought {amount} {item} successfully")

    @app_commands.command(name="work",description="work and get monis")
    @app_commands.checks.cooldown(1,30)
    async def work(self,interaction:discord.Interaction):
        a = db.fetch_item(interaction.user.id,"laptop")
        def check(message):
            return message.author == interaction.user and message.channel == interaction.channel
        question = random.choice(list(riddles))
        answer = riddles[question]

        await interaction.response.send_message(f"'{question}' you have 30 secs ")
        try:
            reply = await self.bot.wait_for("message", check=check,timeout=30)
        except asyncio.TimeoutError:
            streak = db.fetch_streak(interaction.user.id)
            db.set_streaks(interaction.user.id, 0)
            await interaction.followup.send(f"time's up! streak broken at {streak}")
            return
        if answer in reply.content.lower():
            streak = self.adding_streak(interaction.user)
            bonus = min(streak - 1, 5)
            if a:
                db.add_items(interaction.user.id, "money", 6+bonus)
                await reply.reply(f"correct! you got 6 monis, you've reached a streak of {streak} and {bonus} monis extra")
            else:
                db.add_items(interaction.user.id, "money", 3+bonus)
                await reply.reply(f"correct! you got 3 monis, you've reached a streak of {streak} and {bonus} monis extra")
        else:
            streak = db.fetch_streak(interaction.user.id)
            db.set_streaks(interaction.user.id, 0)
            await reply.reply(f"nope, it was: {answer}. streak broken at {streak}")
    
    @app_commands.command(name="coinflip",description="flip a coin to possibly double your monis")
    async def coinflip(self,interaction:discord.Interaction, amount:app_commands.Range[int,1]):
        def check(message):
            return message.author == interaction.user and message.channel == interaction.channel
        a = db.fetch_item_quan(interaction.user.id,"money")
        if a >= amount:
            await interaction.response.send_message("bet heads or tails?")
            try:
                reply = await self.bot.wait_for("message",check=check,timeout=30)
            except asyncio.TimeoutError:
                await interaction.followup.send("exiting betting")
                return
            b = random.random()
            if reply.content.lower()=="tails" or reply.content.lower()=="heads":
                if b > 0.2:
                    await reply.reply(f"{random.choice(excuses)}, you've lost {amount} monis")
                    db.remove_items(interaction.user.id,"money",amount)
                else:
                    db.add_items(interaction.user.id,"money",amount)
                    await reply.reply(f"you won, really, here is your prize {amount*2} monis")
            else:
                await reply.reply("please enter heads or tails")
                return
        else:
            await interaction.response.send_message("you don't have enough coins to bet")

    @app_commands.command(name="daily",description="get your daily monis")
    @app_commands.checks.cooldown(1,3600*24-20)
    async def daily(self,interaction:discord.Interaction):
        db.add_items(interaction.user.id,"money",5)
        await interaction.response.send_message("you got 5 monis")
    
    @app_commands.command(name="pay",description="pay someone monis")
    async def pay(self, interaction:discord.Interaction, user:discord.Member, amount:app_commands.Range[int,1]):
        if interaction.user.id != user.id or user.id != self.bot.user.id:
            if amount > db.fetch_item_quan(interaction.user.id,"money"):
                await interaction.response.send_message("you don't have enough money to send",ephemeral=True)
            else:
                db.add_items(user.id,"money",amount)
                db.remove_items(interaction.user.id,"money",amount)
                await interaction.response.send_message(f"successfully sent {user} {amount} monis")
        else:
            await interaction.response.send_message("can't send money to yourself or me", ephemeral=True)
    
    @app_commands.command(name="claim",description="claim your new year gift")
    async def claim(self,interaction:discord.Interaction):
        a = db.fetch_item(interaction.user.id,"2027_hat")
        if a == 0:
            db.add_items(interaction.user.id,"2027_hat",1)
            db.add_items(interaction.user.id,"money",27)
            await interaction.response.send_message("Claimed! you earned a 2027_hat and 27 monis, Happy new year<3")
        else:
            await interaction.response.send_message("This reward was already claimed",ephemeral=True)
        
    @app_commands.command(name="rps",description="play rock paper scissor with someone")
    async def rps(self,interaction:discord.Interaction,user:discord.Member,amount:app_commands.Range[int,1]):
        if interaction.user.id != user.id and user.id != self.bot.user.id:
            if amount > db.fetch_item_quan(interaction.user.id,"money") or amount > db.fetch_item_quan(user.id,"money"):
                await interaction.response.send_message("Either of the player does not have enough monis",ephemeral=True)
            else:
               await interaction.response.send_message(f"{user.mention} has been challenged by {interaction.user.mention} for {amount} monis on rps, does {user.mention} agree to this?", view=ChallengeView(interaction.user, user, amount))
        else:
            await interaction.response.send_message("can't challenge yourself or me", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Presents(bot))