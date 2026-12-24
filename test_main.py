import asyncio
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import discord
import pytest

import main


@pytest.fixture(autouse=True)
def no_random_failures():
    with patch.object(main, "FAIL_CHANCE", 0):
        yield


def send(content, is_bot=False):
    message = SimpleNamespace(
        content=content, author=SimpleNamespace(bot=is_bot), reply=AsyncMock()
    )
    asyncio.run(main.bot.on_message(message))
    return message.reply


@pytest.mark.parametrize("content", ["loli helo", "loli", "Loli amogus", "loli jojo shocked"])
def test_trap_triggers(content):
    send(content).assert_awaited_once_with("illegal.")


@pytest.mark.parametrize("content", ["", "hello", "lolipop", "what is a loli"])
def test_trap_ignores_other_messages(content):
    send(content).assert_not_awaited()


def test_trap_ignores_bots():
    send("loli helo", is_bot=True).assert_not_awaited()


def test_commands():
    names = {command.name for command in main.bot.tree.get_commands()}
    assert names == {
        "ping", "amogus", "a", "banana", "jojo", "figlet", "owo", "gigachad", "server",
        "fih", "antalya",
    }


def test_command_payloads_serialize():
    for command in [*main.bot.tree.get_commands(), main.programmerhumour, main.wholesomeyuri]:
        assert command.to_dict(main.bot.tree)["description"]


def test_gura_links_announcement():
    interaction = AsyncMock()
    asyncio.run(main.gawr_gura.callback(interaction))
    embed = interaction.response.send_message.await_args.kwargs["embed"]
    assert embed.url == "https://cover-corp.com/en/news/detail/20250416-01"
    assert "May 1st, 2025" in embed.description


def test_amogus_reactions_are_sendable():
    reactions = main.load_reactions(main.AMOGUS_FILE, main.AMOGUS_MEDIA)
    assert reactions
    for reaction in reactions:
        if isinstance(reaction, str):
            assert len(reaction) <= main.MESSAGE_LIMIT
            assert "discordapp" not in reaction


def test_amogus_picks_up_files(tmp_path):
    (tmp_path / "sus.png").write_bytes(b"x")
    (tmp_path / ".gitkeep").touch()
    with patch.object(main, "AMOGUS_MEDIA", tmp_path):
        files = [r for r in main.load_reactions(main.AMOGUS_FILE, main.AMOGUS_MEDIA) if isinstance(r, Path)]
        assert files == [tmp_path / "sus.png"]
        interaction = AsyncMock()
        with patch.object(main.random, "choice", return_value=files[0]):
            asyncio.run(main.amogus.callback(interaction))
        assert isinstance(interaction.followup.send.await_args.kwargs["file"], discord.File)


def test_fih_sends_a_file():
    interaction = AsyncMock()
    asyncio.run(main.fih.callback(interaction))
    sent = interaction.followup.send.await_args.kwargs["file"]
    assert sent.filename in {path.name for path in main.media_files(main.FIH_MEDIA)}


def test_fih_with_no_files(tmp_path):
    interaction = AsyncMock()
    with patch.object(main, "FIH_MEDIA", tmp_path):
        asyncio.run(main.fih.callback(interaction))
    interaction.response.send_message.assert_awaited_once_with("no fih :(")


@pytest.mark.parametrize(
    "name, reply", [("fih", "no fih :("), ("amogus", "it's among us.")]
)
def test_random_failure(name, reply):
    interaction = AsyncMock()
    with patch.object(main, "FAIL_CHANCE", 1):
        asyncio.run(getattr(main, name).callback(interaction))
    interaction.response.send_message.assert_awaited_once_with(reply)
    interaction.followup.send.assert_not_awaited()


def test_antalya_sends_its_own_reaction():
    interaction = AsyncMock()
    with patch.object(main, "ANTALYA_MEDIA", main.BASE_DIR / "does-not-exist"):
        asyncio.run(main.antalya.callback(interaction))
    sent = interaction.response.send_message.await_args.args[0]
    assert sent in main.ANTALYA_FILE.read_text(encoding="utf-8").splitlines()


def test_figlet():
    assert main.render_figlet("ğ") is None
    assert main.render_figlet("hi there").count("```") == 2


def test_owo():
    assert "hewwo WOWWD" in main.owoify("hello WORLD")
