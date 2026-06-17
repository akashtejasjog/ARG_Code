import discord
from discord.ext import commands
import yaml

TOKEN = "Token Here"

# ------------------------------
# LOAD ARG MAP
# ------------------------------

with open("arg_map.yaml", "r") as f:
    ARG_MAP = yaml.safe_load(f)["nodes"]

# Map role -> node_id for fast lookup
ROLE_TO_NODE = {
    data["role"]: node_id
    for node_id, data in ARG_MAP.items()
}

START_NODE = "intro_gate"

# ------------------------------
# BOT SETUP
# ------------------------------

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"ARG bot online as {bot.user}")


# ------------------------------
# CORE DM HANDLER
# ------------------------------

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Only handle DMs
    if message.guild is not None:
        return

    user = message.author
    content = message.content.strip().lower()

    # Find the guild where the user exists
    guild = None
    member = None
    for g in bot.guilds:
        m = g.get_member(user.id)
        if m:
            guild = g
            member = m
            break

    if not guild:
        await user.send("You are not part of the ARG server.")
        return

    # Determine current node from role
    current_node_id = None
    for role in member.roles:
        if role.name in ROLE_TO_NODE:
            current_node_id = ROLE_TO_NODE[role.name]
            current_role = role
            break

    # Assign start node if missing
    if current_node_id is None:
        start_node = ARG_MAP[START_NODE]
        start_role = discord.utils.get(guild.roles, name=start_node["role"])
        if start_role:
            await member.add_roles(start_role)
            await user.send(start_node["prompt"])
        return

    node = ARG_MAP[current_node_id]

    # Match answer by expected value
    matched_answer = None
    for answer_id, answer in node.get("answers", {}).items():
        if content == answer.get("expected", "").lower():
            matched_answer = answer
            break

    if not matched_answer:
        await user.send("Nothing happens.")
        return

    # Check item requirements
    for item in matched_answer.get("requires_items", []):
        if not discord.utils.get(member.roles, name=item):
            await user.send("You lack something required.")
            return

    # Grant items
    for item in matched_answer.get("grants_items", []):
        role = discord.utils.get(guild.roles, name=item)
        if role:
            await member.add_roles(role)

    # Remove items
    for item in matched_answer.get("removes_items", []):
        role = discord.utils.get(guild.roles, name=item)
        if role:
            await member.remove_roles(role)

    # Transition node
    next_node_id = matched_answer.get("next_node")
    if next_node_id:
        next_node = ARG_MAP[next_node_id]
        next_role = discord.utils.get(guild.roles, name=next_node["role"])

        if next_role:
            await member.remove_roles(current_role)
            await member.add_roles(next_role)

        if next_node.get("prompt"):
            await user.send(next_node["prompt"])
    else:
        await user.send(matched_answer.get("response", ""))


bot.run(TOKEN)
