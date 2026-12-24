# yassdb

**y**et **a**nother server-specific **s**tupid **d**iscord **b**ot

This is my first project, a Discord bot written in Python with discord.py. Now modernized for discord.py 2 and slash commands.

Code of it probably sucks because it was written by a programming newbie, not by a gigachad. Though with the recent advancements in the AI technology, it's "modernized". Code probably sucks even more but every command works properly now*.

## Setup

1. In the [Discord developer portal](https://discord.com/developers/applications), open your application's **Bot** page and turn on **Message Content Intent**. The bot won't start without it.
2. Invite the bot with the `bot` and `applications.commands` scopes.
3. Install and run:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # then paste your bot token into it
.venv/bin/python main.py
```

*The Reddit commands will be removed due to API changes.

## Adding reaction images to various commands

Add a line to `xx_reactions.txt`, or drop a file into `media/xx/`. No restart needed. Prefer files because links to Discord attachments expire.
