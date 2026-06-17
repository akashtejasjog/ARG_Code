import discord
from discord.ext import commands

TOKEN = "Token Here"

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

ADMIN_ROLE = "Admin"

# Prefixes used by bootstrap bot
ROLE_PREFIXES = [
    "unlock:",
    "token:",
    "temp:",
    "state:"
]

@bot.command()
async def ping(ctx):
    await ctx.send("pong")

@bot.command()
@commands.has_any_role(ADMIN_ROLE)
async def wipe(ctx):
    guild = ctx.guild
    await ctx.send("⚠️ Wiping ARG structure... This may take a moment.")
    
    # ---- Delete categories and channels ----
    deleted_categories = 0
    deleted_channels = 0
    
    for category in list(guild.categories):
        # Skip admin categories
        if category.name in ["ADMIN", "TICKETS"]:
            await ctx.send(f"⏩ Skipping admin category: {category.name}")
            continue
        
        # Skip Player Hub if you want to keep it
        if category.name == "PLAYER-HUB":
            await ctx.send(f"⏩ Skipping Player Hub")
            continue
            
        for channel in list(category.channels):
            try:
                await channel.delete()
                deleted_channels += 1
            except Exception as e:
                print(f"Failed to delete channel {channel}: {e}")
        
        try:
            await category.delete()
            deleted_categories += 1
        except Exception as e:
            print(f"Failed to delete category {category}: {e}")
    
    # ---- Delete roles ----
    deleted_roles = 0
    for role in list(guild.roles):
        if any(role.name.startswith(prefix) for prefix in ROLE_PREFIXES):
            try:
                await role.delete()
                deleted_roles += 1
            except Exception as e:
                print(f"Failed to delete role {role}: {e}")
    
    await ctx.send(f"✅ Wipe complete!")
    await ctx.send(f"📊 Deleted: {deleted_categories} categories, {deleted_channels} channels, {deleted_roles} roles")

@bot.event
async def on_ready():
    print("WIPE BOT ONLINE")

bot.run(TOKEN)