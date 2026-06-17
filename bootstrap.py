import discord
from discord.ext import commands

TOKEN = "Token Here"

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

ADMIN = "Admin"
MOD = "Mod"
PLAYER = "Player"

# ---------------- STRUCTURE ----------------

STRUCTURE = {
    # Player hub - visible to everyone
    "PLAYER-HUB": {
        "channels": ["welcome", "rules", "how-to-play"],
        "public": True
    },

    # Story nodes
    "Correlation": {},
    "Choice-of-Governance": {},
    "Cognoscenti": {},
    "Cognoscenti-Ship-Control": {},
    "Cognoscenti-Navigation": {},
    "Starheg-Permission": {},
    "Armoured-Ship": {},
    "Armoured1": {},
    "Armoured2": {},
    "Landing-Choice": {},
    "Old-Ship": {},
    "Blueprints": {},
    "Fissure-Navigation": {},
    
    "Moon-Safe": {},
    "Puzzle-Hub": {},
    "Puzzle1": {"channels": ["puzzle-alpha"]},  # Channel with permissions
    "Puzzle2": {"channels": ["puzzle-beta"]},   # Channel with permissions
    "Check1P": {},
    "Medicine": {},
    "Medicine-Return-Hub": {},
    "Moon-Crash": {},
    "Attempt-Fix": {},
    "Call-Cogs": {},
    
    "Back-Home-Medless": {},
    "Back-Home-Cogs": {},
    "Back-Home-Armour": {},
    "Back-Home-Old": {},
    
    "Cogs-Elite": {},
    "Somnus": {},
    "RhOsIrians": {},
    
    "Otobenege": {},
    "Site-A": {"channels": ["diner", "admin-cubicle", "admin-lounge", "control-block"]},
    "Diner": {},
    "Admin-Block-Cubicle": {},
    "Admin-Block-Lounge": {},
    "Control-Block": {},
    
    "Site-B": {},
    "B-Puzzle-Hub": {},
    "B_Puzzle1": {"channels": ["b-puzzle-one"]},  # Channel with permissions
    "B_Puzzle2": {"channels": ["b-puzzle-two"]},  # Channel with permissions
    
    "Site-C": {},
    "Find-Trigger": {},
    "Triangulation": {},
    "Site-D": {},
    
    "Hadzischan-Interaction": {},
    "Continue-Choice": {},
    "Hadzischan-Ship": {},
    "Capture": {},
    
    "Seeker-Attack": {},
    "Interrogation": {},
    "Interrogation-Skipped": {},
    "FreeRoam": {},
    "Imprisoned": {},
    "Discover-Conspiracy": {},
    "Discover-Hyperdrive": {},
    "Approach-Soldiers": {},
    "Convince-Soldiers": {},
    "Explore-Further": {},
    "Anger-Soldiers": {},
    "Prepare": {},
    "Control-Ship-1": {},
    "Control-Ship-2": {},
    "Blackmail-Ending-Open": {},
    "Choice": {},
    "End-1": {},
    "End-2": {},
    "End-3": {},
    "End-4": {},
}

ADMIN_CATEGORIES = {
    "ADMIN": ["entry-logs", "update-logs"],
    "TICKETS": ["ticket-create", "ticket-log"]
}

# ---------------- HELPERS ----------------

async def ensure_role(guild, name):
    role = discord.utils.get(guild.roles, name=name)
    if not role:
        role = await guild.create_role(name=name)
    return role

# ---------------- COMMAND ----------------

@bot.command()
@commands.has_any_role(ADMIN)
async def bootstrap(ctx):
    guild = ctx.guild
    
    await ctx.send("🚀 Starting bootstrap... This will take several minutes.")

    admin = await ensure_role(guild, ADMIN)
    mod = await ensure_role(guild, MOD)
    player = await ensure_role(guild, PLAYER)
    bot_role = ctx.guild.me.top_role

    # ADMIN CATEGORIES
    await ctx.send("📁 Creating admin categories...")
    for cat, chans in ADMIN_CATEGORIES.items():
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            admin: discord.PermissionOverwrite(view_channel=True),
            mod: discord.PermissionOverwrite(view_channel=True),
            bot_role: discord.PermissionOverwrite(view_channel=True),
        }
        category = await guild.create_category(cat, overwrites=overwrites)
        for ch in chans:
            await guild.create_text_channel(ch, category=category)

    # ARG + PLAYER HUB
    await ctx.send("🎮 Creating ARG structure (this takes a while)...")
    
    created_count = 0
    total_count = len(STRUCTURE)
    
    for category_name, config in STRUCTURE.items():
        is_public = config.get("public", False)
        channels = config.get("channels", [])
        
        # Create unlock role (unless it's public)
        if not is_public:
            unlock_role = await ensure_role(guild, f"unlock:{category_name}")
        
        # Set up permissions
        if is_public:
            # Player hub - everyone can see
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=False),
                admin: discord.PermissionOverwrite(view_channel=True, send_messages=True),
                mod: discord.PermissionOverwrite(view_channel=True, send_messages=True),
                bot_role: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            }
        else:
            # Regular ARG category - locked by unlock role
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                unlock_role: discord.PermissionOverwrite(view_channel=True),
                admin: discord.PermissionOverwrite(view_channel=True),
                mod: discord.PermissionOverwrite(view_channel=True),
                bot_role: discord.PermissionOverwrite(view_channel=True),
            }
        
        # Create the category
        category = await guild.create_category(category_name, overwrites=overwrites)

        # Create channels within the category
        if channels:
            for ch in channels:
                await guild.create_text_channel(ch, category=category)
        else:
            # If no specific channels, create one channel with the category name
            await guild.create_text_channel(
                category_name.lower().replace(" ", "-"),
                category=category
            )
        
        created_count += 1
        if created_count % 10 == 0:
            await ctx.send(f"Progress: {created_count}/{total_count} categories created...")

    await ctx.send(f"✅ Bootstrap complete! Created {total_count} categories.")
    await ctx.send("**IMPORTANT MANUAL STEPS:**")
    await ctx.send("1. Move bot's role HIGH in role hierarchy (Server Settings → Roles)")
    await ctx.send("2. For puzzle channels (puzzle-alpha, puzzle-beta, b-puzzle-one, b-puzzle-two):")
    await ctx.send("   - Set channel permissions to require appropriate unlock roles")
    await ctx.send("   - Example: #puzzle-alpha needs unlock:Puzzle1 role")

@bot.event
async def on_ready():
    print(f"BOOTSTRAP BOT ONLINE as {bot.user}")
    print("Ready to bootstrap with !bootstrap")

bot.run(TOKEN)