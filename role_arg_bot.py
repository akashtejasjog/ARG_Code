# ==============================
# role_arg_bot_dm.py
# ARG bot using DMs for answers
# Roles control progression
# ==============================

import discord
from discord.ext import commands

TOKEN = "Token Here"

ROLE_TREE = {
    "role_intro": {
        "prompt": "You are at the beginning. Reply ENTER.",
        "answers": {
            "enter": "role_1"
        },
        "fail": "Nothing happens."
    },
    "role_1": {
        "prompt": "Stage 1. Reply NEXT.",
        "answers": {
            "next": "role_2"
        },
        "fail": "That is not correct."
    },
    "role_2": {
        "prompt": "Stage 2. Reply CONTINUE.",
        "answers": {
            "continue": "role_3"
        },
        "fail": "The path remains closed."
    },
    "role_3": {
        "prompt": "Final stage. Reply FINISH.",
        "answers": {
            "finish": "role_end"
        },
        "fail": "The end does not accept you yet."
    }
}

START_ROLE = "role_intro"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Bot online as {bot.user}")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Ignore server messages completely
    if message.guild is not None:
        return

    content = message.content.lower().strip()
    user = message.author

    # Find the mutual guild
    guild = None
    for g in bot.guilds:
        member = g.get_member(user.id)

        if member:
            guild = g
            break

    if not guild:
        await user.send("You are not part of the ARG server.")
        return

    member = guild.get_member(user.id)

    # Find current ARG role
    current_role = None
    for role in member.roles:
        if role.name in ROLE_TREE:
            current_role = role
            break

    # Assign start role if missing
    if current_role is None:
        start = discord.utils.get(guild.roles, name=START_ROLE)
        if start:
            await member.add_roles(start)
            await user.send(ROLE_TREE[START_ROLE]["prompt"])
        return

    node = ROLE_TREE[current_role.name]

    # Check answer
    if content in node["answers"]:
        next_role_name = node["answers"][content]
        next_role = discord.utils.get(guild.roles, name=next_role_name)

        if next_role:
            await member.remove_roles(current_role)
            await member.add_roles(next_role)

            prompt = ROLE_TREE.get(next_role_name, {}).get("prompt")
            if prompt:
                await user.send(prompt)
            else:
                await user.send("Your role has changed.")
    else:
        await user.send(node["fail"])


bot.run(TOKEN)
