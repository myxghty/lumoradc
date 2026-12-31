#  Lumora

A Discord bot for server fun, games and moderation.


---

## Try it

1. Join the test server: [server](https://discord.gg/KEcuBbxmYe)
2. Run `/drop` to drop a present instantly(once every 5 mins, but you can't claim it) or wait for one to fall on its own.
3. Click Catch! before anyone else, then check `/leaderboard`.
4. Try `/hat` on yourself
5. added  /open, /gift, /inventory, /leaderboard, /super-secret-command,/items




## How it works

- discord.py for slash commands, buttons and the background drop loop
- SQLite stores scores: one row per player (by user ID), with an upsert to add points
- Pillow draws the Santa hat in code (no image assets yet)
- Plugin system: `main.py` only starts the bot and loads every file in `plugins/`


---

## Write your own plugin

Drop a `.py` file into `plugins/` and restart the bot.

A plugin is a cog with a `setup` function:

```python
# plugins/hello.py
import discord
from discord import app_commands
from discord.ext import commands

class Hello(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="hello", description="Say hi")
    async def hello(self, interaction: discord.Interaction):
        await interaction.response.send_message("Hi! 👋")

async def setup(bot):
    await bot.add_cog(Hello(bot))
```


- Plugins can `import db` to use the scores database.

> **Only install plugins you trust.** 
A plugin is real Python code running inside your bot, with access to its token and database. Read it before you add it.

---

## Run it yourself

1. Create a bot in the [Discord Developer Portal](https://discord.com/developers/applications) and copy its token.
2. Invite it with the `bot` scope and these permissions: View Channels, Send Messages, Embed Links, Attach Files.
3. Clone this repo and install the requirements:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
4. Create a `.env` file (never commit this!):
   ```
   token=your-bot-token
   guild=your-server-id
   channel=channel-id-where-presents-drop
   ```
5. Start it from the project folder:
   ```bash
   python main.py
   ```
---
## Working on adding
- i can't quite put my finger on what else to add, suggetions are always welcome!
---
## commands added 

- `/work`
- `/coinflip`
- `/shop`
- `/buy`
- `/sell`
- `/drop`
- `/open`
- `/inventory`
- `/gift`
- `/stats`
- `/leaderboard`
- `/hat`
- `/whois`
- `/ping`
- `/purge`
- `/timeout`
- `/kick`
- `/ban`
- `/warn`
- `/warning`
- `/clearwarn`
- `/level`
- `/daily`
- `rps`

---
## Updates

- added assests for hats
- added different hand drawn hats
- added /daily
- added /pay
- added new year claim (1 per person)
- added stats for nerds
- added commentary
- added working rps with buttons

## AI usage

I used AI to help debug errors, understand certain concepts and explore possible ways to implement things. Most of the remaining research was done through Google searches and developer forums, especially Stack Overflow.

---

Made with 🎁 by [myxghty](https://github.com/myxghty)