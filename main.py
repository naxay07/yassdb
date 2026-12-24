import logging
import os
import platform
import random
import re
import time
from pathlib import Path

import asyncpraw
import discord
from discord import app_commands
from dotenv import load_dotenv
from pyfiglet import Figlet

from jojolib import jojoReactions

log = logging.getLogger("yassdb")

BASE_DIR = Path(__file__).parent
AMOGUS_FILE = BASE_DIR / "amogus_reactions.txt"
AMOGUS_MEDIA = BASE_DIR / "media" / "amogus"
ANTALYA_FILE = BASE_DIR / "antalya_reactions.txt"
ANTALYA_MEDIA = BASE_DIR / "media" / "antalya"
FIH_MEDIA = BASE_DIR / "media" / "fih"
MESSAGE_LIMIT = 2000
FAIL_CHANCE = 0.1  # how often /amogus and /fih fail for no reason
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".webp")

BANANA_IMAGES = ["https://i.imgur.com/Cx3KeTk.jpg"]


class YassBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True  # only needed for the trap in on_message
        super().__init__(
            intents=intents,
            allowed_mentions=discord.AllowedMentions.none(),
            activity=discord.Activity(type=discord.ActivityType.watching, name="çöp kod"),
        )
        self.tree = app_commands.CommandTree(self)
        self.reddit = None

    async def setup_hook(self):
        reddit_id, reddit_secret = os.getenv("reddit_id"), os.getenv("reddit_secret")
        if reddit_id and reddit_secret:
            self.reddit = asyncpraw.Reddit(
                client_id=reddit_id,
                client_secret=reddit_secret,
                user_agent="yassdb discord bot by u/naxaypu",
            )
            self.tree.add_command(programmerhumour)
            self.tree.add_command(wholesomeyuri)
        await self.tree.sync()

    async def close(self):
        if self.reddit:
            await self.reddit.close()
        await super().close()

    async def on_ready(self):
        print(f"logged in as {self.user}")

    async def on_message(self, message):
        # the old command prefix is a trap now
        if not message.author.bot and is_trap(message.content):
            await message.reply("illegal.")


def is_trap(content):
    return re.match(r"loli\b", content, re.IGNORECASE) is not None


bot = YassBot()


@bot.tree.error
async def on_command_error(interaction, error):
    log.error("command failed", exc_info=error)
    reply = "Something broke. dev fucked up something"
    if interaction.response.is_done():
        await interaction.followup.send(reply, ephemeral=True)
    else:
        await interaction.response.send_message(reply, ephemeral=True)


@bot.tree.command(description="Pong!")
async def ping(interaction: discord.Interaction):
    before = time.monotonic()
    await interaction.response.send_message("Pong! I'm here!")
    elapsed = (time.monotonic() - before) * 1000
    await interaction.edit_original_response(content=f"Pong! `{int(elapsed)}ms`")


def media_files(folder):
    if not folder.is_dir():
        return []
    return [
        path for path in sorted(folder.iterdir())
        if path.is_file() and not path.name.startswith(".")
    ]


async def send_file(interaction, path):
    await interaction.response.defer()  # uploads can take longer than 3 seconds
    await interaction.followup.send(file=discord.File(path))


def load_reactions(text_file, media_folder):
    """Text lines from the reactions file, plus every file in the media folder."""
    lines = (line.strip() for line in text_file.read_text(encoding="utf-8").splitlines())
    reactions = [line for line in lines if line and not line.startswith("#")]
    return reactions + media_files(media_folder)


@bot.tree.command(description="Random amogus shitposts and copypastas")
async def amogus(interaction: discord.Interaction):
    reactions = load_reactions(AMOGUS_FILE, AMOGUS_MEDIA)
    if not reactions or random.random() < FAIL_CHANCE:
        await interaction.response.send_message("it's among us.")
        return
    reaction = random.choice(reactions)
    if isinstance(reaction, Path):
        await send_file(interaction, reaction)
    else:
        await interaction.response.send_message(reaction)


@bot.tree.command(description="Random Antalya reactions")
async def antalya(interaction: discord.Interaction):
    reactions = load_reactions(ANTALYA_FILE, ANTALYA_MEDIA)
    if not reactions:
        await interaction.response.send_message("no antalya :(")
        return
    reaction = random.choice(reactions)
    if isinstance(reaction, Path):
        await send_file(interaction, reaction)
    else:
        await interaction.response.send_message(reaction)


@bot.tree.command(description="fih")
async def fih(interaction: discord.Interaction):
    files = media_files(FIH_MEDIA)
    if files and random.random() >= FAIL_CHANCE:
        await send_file(interaction, random.choice(files))
    else:
        await interaction.response.send_message("no fih :(")


# Gawr Gura function that is there for absolutely no apparent reason
@bot.tree.command(name="a", description="Gawr Gura")
async def gawr_gura(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Announcement Regarding Gawr Gura's Graduation",
        url="https://cover-corp.com/en/news/detail/20250416-01",
        description=(
            "> We regret to announce that Gawr Gura of hololive English will be graduating "
            "on May 1st, 2025 (JST).\n"
            "> \n"
            "> Since her debut as a member of hololive English -Myth- five years ago, Gura has "
            "touched the hearts of fans around the world, become a beloved face for VTubing in "
            "its early stages, and played an instrumental role in the growth of hololive production."
        ),
        color=0x5D81C7,
    )
    embed.set_footer(text="COVER Corporation, April 16th, 2025")
    await interaction.response.send_message(embed=embed)


# where banana
@bot.tree.command(description="where banana")
async def banana(interaction: discord.Interaction):
    size = random.randint(0, 55)
    reply = f"{interaction.user.mention}, your gel banana is {size} burger king to mcdonalds"
    if size > 10:
        reply += "\n" + random.choice(BANANA_IMAGES)
    await interaction.response.send_message(reply)


# fucking ducking jojo function that consumed shit out of my time
@bot.tree.command(description="JoJo reactions")
@app_commands.choices(
    reaction=[app_commands.Choice(name=name, value=name) for name in jojoReactions]
)
async def jojo(interaction: discord.Interaction, reaction: str):
    await interaction.response.send_message(jojoReactions[reaction])


def render_figlet(text):
    """The code block to send, or None if the font can't draw the text."""
    if not all(32 <= ord(char) <= 126 for char in text):
        return None
    return f"```\n{Figlet(font='big').renderText(text)}```"


@bot.tree.command(description="Write text in big letters")
async def figlet(interaction: discord.Interaction, text: str):
    art = render_figlet(text)
    if art is None:
        await interaction.response.send_message("Don't know that letter sir.", ephemeral=True)
    elif len(art) > MESSAGE_LIMIT:
        await interaction.response.send_message("That's too long sir.", ephemeral=True)
    else:
        await interaction.response.send_message(art)


def owoify(text):
    prefixes = ["OwO ", "<3 ", "UwU ", "uwu ", "(つ°ヮ°)つ ", "ohayo! ", "(≧∇≦) "]
    suffixes = [" 0.0", " :3", " (◡ ‿ ◡ ✿)", " (灬╹ω╹灬)", " (≧◡≦)"]
    text = re.sub("[lr]", "w", text)
    text = re.sub("[LR]", "W", text)
    return random.choice(prefixes) + text + random.choice(suffixes)


@bot.tree.command(description="OwO-ify some text")
async def owo(interaction: discord.Interaction, text: app_commands.Range[str, 1, 1900]):
    await interaction.response.send_message(owoify(text))


@bot.tree.command(description="gigachad")
async def gigachad(interaction: discord.Interaction):
    await interaction.response.send_message("https://tenor.com/view/gigachad-chad-gif-20773266")


@bot.tree.command(description="Info about the computer hosting the bot")
async def server(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Host computer info",
        description=f"OS: {platform.platform()}\nPython version: {platform.python_version()}",
    )
    await interaction.response.send_message(embed=embed)


async def send_reddit_post(interaction, subreddit_name):
    await interaction.response.defer()
    subreddit = await bot.reddit.subreddit(subreddit_name)
    posts = [
        post async for post in subreddit.hot(limit=50)
        if not post.over_18 and post.url.lower().endswith(IMAGE_EXTENSIONS)
    ]
    if not posts:
        await interaction.followup.send("Couldn't find an image post right now.")
        return
    post = random.choice(posts)
    embed = discord.Embed(
        title=f"r/{subreddit_name}",
        url=f"https://www.reddit.com{post.permalink}",
        description=post.title,
    )
    embed.set_image(url=post.url)
    embed.set_footer(text=f"Posted by u/{post.author}")
    await interaction.followup.send(embed=embed)


# These two are only registered when Reddit credentials are set, see setup_hook
@app_commands.command(description="A hot post from r/ProgrammerHumor")
async def programmerhumour(interaction: discord.Interaction):
    await send_reddit_post(interaction, "ProgrammerHumor")


@app_commands.command(description="A hot post from r/wholesomeyuri")
async def wholesomeyuri(interaction: discord.Interaction):
    await send_reddit_post(interaction, "wholesomeyuri")


def main():
    load_dotenv(BASE_DIR / ".env")
    token = os.getenv("bot_token")
    if not token:
        raise SystemExit("bot_token is missing. Copy .env.example to .env and fill it in.")
    bot.run(token, root_logger=True)


if __name__ == "__main__":
    main()
