import discord
from discord.ext import commands
import yaml
import traceback
from datetime import datetime

TOKEN = "Token Here"
YAML_PATH = "story.yaml"

DEBUG_ROLE = "debug"
STARTING_NODE = "Correlation"
ADMIN = "Admin"
MOD = "Mod"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.dm_messages = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ---------------- LOAD STORY ----------------

with open(YAML_PATH, "r" , encoding="utf-8") as f:
    STORY = yaml.safe_load(f)

# ---------------- UTIL ----------------

def norm(s: str) -> str:
    return s.strip().lower()

def has_role(member, name):
    return any(r.name == name for r in member.roles)

def get_tokens(member):
    return {
        r.name.replace("token:", "")
        for r in member.roles
        if r.name.startswith("token:")
    }

def get_unlocked(member):
    return {
        r.name.replace("unlock:", "")
        for r in member.roles
        if r.name.startswith("unlock:")
    }

async def ensure_role(guild, name):
    """Ensure a role exists, create it if not. Returns (role, created_new)"""
    role = discord.utils.get(guild.roles, name=name)
    if not role:
        try:
            role = await guild.create_role(name=name, reason="Story progression role")
            return role, True
        except discord.Forbidden:
            print(f"ERROR: Bot lacks permission to create role '{name}'")
            return None, False
        except Exception as e:
            print(f"ERROR creating role '{name}': {e}")
            traceback.print_exc()
            return None, False
    return role, False

async def grant(guild, member, role_name, debug=False):
    """Grant a role to a member. Returns True if successful, False otherwise."""
    try:
        role, was_created = await ensure_role(guild, role_name)
        
        if not role:
            if debug:
                await member.send(f"[DEBUG ERROR] Failed to create/find role: `{role_name}`")
            return False
        
        if role in member.roles:
            if debug:
                await member.send(f"[DEBUG] Already has role: `{role_name}`")
            return True
        
        # Check if bot can assign this role (role hierarchy)
        bot_member = guild.get_member(bot.user.id)
        bot_top_role = bot_member.top_role
        
        if role.position >= bot_top_role.position:
            error_msg = (
                f"[DEBUG ERROR] Cannot assign role `{role_name}` - "
                f"it's at position {role.position}, but bot's highest role "
                f"'{bot_top_role.name}' is only at position {bot_top_role.position}. "
                f"Move the bot's role higher in Server Settings > Roles!"
            )
            if debug:
                await member.send(error_msg)
            print(error_msg)
            return False
        
        await member.add_roles(role, reason="Story progression")
        
        # Log to entry-logs based on type
        if role_name.startswith("unlock:"):
            node_name = role_name.replace("unlock:", "")
            await log_entry(guild, member, f"unlocked **{node_name}**", entry_type='unlock')
        elif role_name.startswith("token:"):
            token_name = role_name.replace("token:", "")
            await log_entry(guild, member, f"acquired token **{token_name}**", entry_type='token')
        
        if debug:
            await member.send(f"[DEBUG] ✅ Successfully granted role: `{role_name}`")
        
        return True
        
    except discord.Forbidden as e:
        error_msg = f"[DEBUG ERROR] Permission denied when granting `{role_name}`: {e}"
        if debug:
            await member.send(error_msg)
        print(error_msg)
        return False
        
    except Exception as e:
        error_msg = f"[DEBUG ERROR] Failed to grant `{role_name}`: {e}"
        if debug:
            await member.send(error_msg)
        print(error_msg)
        traceback.print_exc()
        return False

async def initialize_player(guild, member, debug=False):
    """Grant the starting node if player has no unlocked nodes"""
    unlocked = get_unlocked(member)
    if not unlocked:
        success = await grant(guild, member, f"unlock:{STARTING_NODE}", debug)
        return success
    return False

# ---------------- LOGGING ----------------

async def log_entry(guild, member, action, entry_type="entry"):
    """Log player entries/actions to entry-logs channel
    
    entry_type can be: 'entry', 'unlock', 'token', 'progression'
    """
    entry_channel = discord.utils.get(guild.text_channels, name="entry-logs")
    if not entry_channel:
        return
    
    # Different colors and emojis for different types
    type_config = {
        'entry': {'color': discord.Color.blue(), 'emoji': '🔵', 'title': 'Player Entry'},
        'unlock': {'color': discord.Color.green(), 'emoji': '🔓', 'title': 'Node Unlocked'},
        'token': {'color': discord.Color.gold(), 'emoji': '🎖️', 'title': 'Token Acquired'},
        'progression': {'color': discord.Color.purple(), 'emoji': '➡️', 'title': 'Player Progression'},
    }
    
    config = type_config.get(entry_type, type_config['entry'])
    
    embed = discord.Embed(
        title=f"{config['emoji']} {config['title']}",
        description=f"**{member.mention}** {action}",
        color=config['color'],
        timestamp=datetime.utcnow()
    )
    embed.set_footer(text=f"User ID: {member.id}")
    
    await entry_channel.send(embed=embed)

async def log_update(guild, message):
    """Log updates to update-logs channel"""
    update_channel = discord.utils.get(guild.text_channels, name="update-logs")
    if not update_channel:
        return
    
    embed = discord.Embed(
        title="📢 Server Update",
        description=message,
        color=discord.Color.green(),
        timestamp=datetime.utcnow()
    )
    
    await update_channel.send(embed=embed)

async def log_ticket_event(guild, member, action, ticket_name, reason):
    """Log ticket events to ticket-log channel"""
    log_channel = discord.utils.get(guild.text_channels, name="ticket-log")
    if not log_channel:
        return
    
    color = discord.Color.green() if action == "opened" else discord.Color.red()
    
    embed = discord.Embed(
        title=f"🎫 Ticket {action.title()}",
        color=color,
        timestamp=datetime.utcnow()
    )
    embed.add_field(name="User", value=member.mention, inline=True)
    embed.add_field(name="Ticket", value=ticket_name, inline=True)
    embed.add_field(name="Reason", value=reason, inline=False)
    
    await log_channel.send(embed=embed)

async def log_state_change(guild, member, role_type, role_name, node_context=None):
    """Log state changes (unlock/token grants) to entry-logs channel"""
    entry_channel = discord.utils.get(guild.text_channels, name="entry-logs")
    if not entry_channel:
        return
    
    # Determine emoji and color based on type
    if role_type == "unlock":
        emoji = "🔓"
        color = discord.Color.green()
        title = "Node Unlocked"
    elif role_type == "token":
        emoji = "🎯"
        color = discord.Color.gold()
        title = "Token Acquired"
    else:
        emoji = "📝"
        color = discord.Color.blue()
        title = "State Change"
    
    embed = discord.Embed(
        title=f"{emoji} {title}",
        color=color,
        timestamp=datetime.utcnow()
    )
    embed.add_field(name="Player", value=member.mention, inline=True)
    embed.add_field(name="Role", value=f"`{role_name}`", inline=True)
    
    if node_context:
        embed.add_field(name="From Node", value=node_context, inline=False)
    
    embed.set_footer(text=f"User ID: {member.id}")
    
    await entry_channel.send(embed=embed)

# ---------------- CONDITIONS ----------------

async def get_most_recent_category(guild, member):
    """Get member's most recently unlocked category by reading entry-logs"""
    entry_channel = discord.utils.get(guild.text_channels, name="entry-logs")
    if not entry_channel:
        return None
    
    # Read recent messages (last 100)
    try:
        async for message in entry_channel.history(limit=100):
            # Check if it's an unlock log for this member
            if message.embeds:
                embed = message.embeds[0]
                if "🔓 Node Unlocked" in embed.title and member.mention in embed.description:
                    # Extract node name from "unlocked **NodeName**"
                    import re
                    match = re.search(r'unlocked \*\*(.+?)\*\*', embed.description)
                    if match:
                        return match.group(1)
    except Exception as e:
        print(f"Error reading entry-logs: {e}")
    
    return None

def conditions_ok(conds, tokens):
    if not conds:
        return True

    if "token" in conds and conds["token"] not in tokens:
        return False

    if "not_token" in conds and conds["not_token"] in tokens:
        return False

    if "all_tokens" in conds:
        if not all(t in tokens for t in conds["all_tokens"]):
            return False

    if "any_tokens" in conds:
        if not any(t in tokens for t in conds["any_tokens"]):
            return False

    if "visited_min" in conds:
        found = sum(1 for t in conds["visited_min"]["sites"] if t in tokens)
        if found < conds["visited_min"]["count"]:
            return False

    return True

# ---------------- EFFECTS ----------------

async def apply(guild, member, effects, debug=False):
    """Apply effects and return list of roles that failed to grant"""
    if not effects:
        return []
    
    failed_roles = []

    if "tokens" in effects:
        for t, v in effects["tokens"].items():
            if v:
                success = await grant(guild, member, f"token:{t}", debug)
                if not success:
                    failed_roles.append(f"token:{t}")

    if "unlock" in effects:
        for n in effects["unlock"]:
            success = await grant(guild, member, f"unlock:{n}", debug)
            if not success:
                failed_roles.append(f"unlock:{n}")
    
    # Send bot message ONLY if one exists in THIS specific effect
    if "message" in effects and effects["message"]:
        try:
            await member.send(effects["message"])
        except Exception as e:
            if debug:
                await member.send(f"[DEBUG] Failed to send message: {e}")
    
    return failed_roles

# ---------------- AUTO (LAZY) ----------------

async def run_auto(guild, member, debug=False):
    iteration = 0
    max_iterations = 100  # Prevent infinite loops
    
    while iteration < max_iterations:
        iteration += 1
        fired = False
        tokens = get_tokens(member)
        unlocked = get_unlocked(member)

        for node in unlocked:
            node_data = STORY.get(node, {})
            for rule in node_data.get("auto", []):
                if conditions_ok(rule.get("conditions"), tokens):
                    failed = await apply(guild, member, rule.get("effects"), debug)
                    fired = True
                    if debug:
                        await member.send(f"[DEBUG] auto fired in `{node}` (iteration {iteration})")
                        if failed:
                            await member.send(f"[DEBUG] ⚠️ Failed to grant: {failed}")
                    break
            if fired:
                break

        if not fired:
            break
    
    if iteration >= max_iterations and debug:
        await member.send(f"[DEBUG] ⚠️ Auto-progression stopped after {max_iterations} iterations (safety limit)")

# ---------------- DM HANDLER ----------------

@bot.event
async def on_message(message):
    await bot.process_commands(message)

    if message.author.bot:
        return

    if not isinstance(message.channel, discord.DMChannel):
        return

    # single-server assumption
    if not bot.guilds:
        return

    guild = bot.guilds[0]
    member = guild.get_member(message.author.id)

    if not member:
        return

    debug = has_role(member, DEBUG_ROLE)
    
    # Initialize player if they have no unlocked nodes
    was_initialized = await initialize_player(guild, member, debug)
    if was_initialized and debug:
        await member.send(f"[DEBUG] Initialized with starting node: `{STARTING_NODE}`")
    
    content = norm(message.content)

    tokens = get_tokens(member)
    unlocked = get_unlocked(member)

    matched = False
    wildcard_choice = None
    wildcard_node = None
    most_recent_category = await get_most_recent_category(guild, member)

    for node in unlocked:
        node_data = STORY.get(node)
        if not node_data:
            continue

        for choice in node_data.get("choices", []):
            answers = [norm(a) for a in choice.get("answers", [])]
            
            # Check for exact match first
            if content in answers:
                # CRITICAL FIX: Check conditions BEFORE applying effects
                if conditions_ok(choice.get("conditions"), tokens):
                    # Both answer AND conditions match!
                    await log_entry(guild, member, f"chose `{content}` in **{node}**", entry_type='progression')
                    
                    if debug:
                        await member.send(f"[DEBUG] matched `{content}` in `{node}`")
                    
                    failed = await apply(guild, member, choice.get("effects"), debug)
                    
                    if failed and debug:
                        await member.send(f"[DEBUG] ⚠️ Failed to grant roles: {failed}")
                    
                    matched = True
                    await run_auto(guild, member, debug)
                    break
                elif debug:
                    # Answer matched but conditions failed
                    await member.send(f"[DEBUG] matched `{content}` in `{node}` but conditions failed")
                # Continue checking other choices if conditions failed
            
            # Store wildcard choice as fallback (only from most recent category)
            if "*" in answers and not wildcard_choice:
                # Only store wildcard if this node is from most recent category OR no recent category
                if most_recent_category is None or node == most_recent_category:
                    wildcard_choice = choice
                    wildcard_node = node

        if matched:
            break
    
    # If no exact match but wildcard exists, use wildcard
    if not matched and wildcard_choice:
        await log_entry(guild, member, f"chose `{content}` (wildcard) in **{wildcard_node}**", entry_type='progression')
        
        if debug:
            await member.send(f"[DEBUG] matched wildcard `*` in `{wildcard_node}` for input `{content}`")
        
        failed = await apply(guild, member, wildcard_choice.get("effects"), debug)
        
        if failed and debug:
            await member.send(f"[DEBUG] ⚠️ Failed to grant roles: {failed}")
        
        matched = True
        await run_auto(guild, member, debug)

    if debug and not matched:
        await member.send(
            "[DEBUG] no valid path\n"
            f"Unlocked: {sorted(unlocked)}\n"
            f"Tokens: {sorted(tokens)}\n"
            f"Input: `{content}`"
        )
    elif not matched and unlocked:
        # Catch-all: Player typed something but it didn't match
        await member.send(
            "I don't understand that command. If you're stuck, review the information in your unlocked channels."
        )
    elif not matched:
        # Send catch_all message if available
        for node in unlocked:
            node_data = STORY.get(node)
            if node_data and 'catch_all' in node_data:
                catch_all_msg = node_data['catch_all'].get('message')
                if catch_all_msg:
                    await member.send(catch_all_msg)
                    break

# ---------------- COMMANDS ----------------

@bot.command(name="reset")
async def reset_player(ctx):
    """Reset a player's progress (removes all unlock/token roles)"""
    if not isinstance(ctx.channel, discord.DMChannel):
        return
    
    guild = bot.guilds[0]
    member = guild.get_member(ctx.author.id)
    
    if not member:
        return
    
    roles_to_remove = [
        r for r in member.roles 
        if r.name.startswith("unlock:") or r.name.startswith("token:")
    ]
    
    if roles_to_remove:
        await member.remove_roles(*roles_to_remove)
        await ctx.send(f"Reset complete! Removed {len(roles_to_remove)} roles.")
    else:
        await ctx.send("No progress to reset.")

@bot.command(name="status")
async def show_status(ctx):
    """Show current unlocked nodes and tokens"""
    if not isinstance(ctx.channel, discord.DMChannel):
        return
    
    guild = bot.guilds[0]
    member = guild.get_member(ctx.author.id)
    
    if not member:
        return
    
    tokens = get_tokens(member)
    unlocked = get_unlocked(member)
    
    await ctx.send(
        f"**Your Status:**\n"
        f"Unlocked Nodes: {', '.join(sorted(unlocked)) if unlocked else 'None'}\n"
        f"Tokens: {', '.join(sorted(tokens)) if tokens else 'None'}"
    )

@bot.command(name="checkperms")
async def check_permissions(ctx):
    """Check if bot has the necessary permissions"""
    if not isinstance(ctx.channel, discord.DMChannel):
        return
    
    guild = bot.guilds[0]
    bot_member = guild.get_member(bot.user.id)
    
    perms = bot_member.guild_permissions
    
    checks = {
        "Manage Roles": perms.manage_roles,
        "View Channels": perms.view_channel,
        "Send Messages": perms.send_messages,
        "Read Message History": perms.read_message_history,
    }
    
    result = "**Bot Permissions Check:**\n"
    for perm_name, has_perm in checks.items():
        result += f"{'✅' if has_perm else '❌'} {perm_name}\n"
    
    result += f"\n**Bot's highest role:** {bot_member.top_role.name} (position {bot_member.top_role.position})"
    
    await ctx.send(result)

# ---------------- TICKET COMMANDS ----------------

@bot.command(name="ticket")
async def create_ticket(ctx, *, reason: str = "No reason provided"):
    """Create a support ticket. Usage: !ticket <reason>"""
    guild = ctx.guild
    member = ctx.author
    
    # Check if this is being used in the right place
    ticket_create_channel = discord.utils.get(guild.text_channels, name="ticket-create")
    if ctx.channel != ticket_create_channel:
        await ctx.send(f"Please use tickets in {ticket_create_channel.mention}", delete_after=5)
        await ctx.message.delete(delay=5)
        return
    
    # Create ticket channel name
    ticket_number = len([c for c in guild.text_channels if c.name.startswith("ticket-")]) + 1
    ticket_name = f"ticket-{ticket_number}-{member.name}"
    
    # Get roles
    admin_role = discord.utils.get(guild.roles, name=ADMIN)
    mod_role = discord.utils.get(guild.roles, name=MOD)
    
    # Find TICKETS category
    tickets_category = discord.utils.get(guild.categories, name="TICKETS")
    if not tickets_category:
        await ctx.send("❌ TICKETS category not found. Run !bootstrap first.", delete_after=10)
        return
    
    # Create ticket channel
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        member: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        admin_role: discord.PermissionOverwrite(view_channel=True, send_messages=True) if admin_role else None,
        mod_role: discord.PermissionOverwrite(view_channel=True, send_messages=True) if mod_role else None,
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True),
    }
    overwrites = {k: v for k, v in overwrites.items() if v is not None}
    
    ticket_channel = await guild.create_text_channel(
        name=ticket_name,
        category=tickets_category,
        overwrites=overwrites
    )
    
    # Send ticket opening message
    embed = discord.Embed(
        title="🎫 Support Ticket",
        description=f"**Opened by:** {member.mention}\n**Reason:** {reason}",
        color=discord.Color.orange(),
        timestamp=datetime.utcnow()
    )
    embed.add_field(
        name="Commands",
        value="• `!close` - Close this ticket (Admin/Mod only)\n• `!add @user` - Add someone to ticket\n• `!remove @user` - Remove someone from ticket",
        inline=False
    )
    
    mentions = f"{member.mention}"
    if admin_role:
        mentions += f" {admin_role.mention}"
    if mod_role:
        mentions += f" {mod_role.mention}"
    
    await ticket_channel.send(content=mentions, embed=embed)
    
    # Confirm in ticket-create
    await ctx.send(f"✅ Ticket created: {ticket_channel.mention}", delete_after=10)
    await ctx.message.delete(delay=10)
    
    # Log to ticket-log
    await log_ticket_event(guild, member, "opened", ticket_name, reason)

@bot.command(name="close")
@commands.has_any_role(ADMIN, MOD)
async def close_ticket(ctx):
    """Close the current ticket (Admin/Mod only)"""
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("❌ This command only works in ticket channels.", delete_after=5)
        return
    
    guild = ctx.guild
    ticket_channel = ctx.channel
    
    embed = discord.Embed(
        title="🔒 Ticket Closed",
        description=f"Ticket closed by {ctx.author.mention}",
        color=discord.Color.red(),
        timestamp=datetime.utcnow()
    )
    
    await ticket_channel.send(embed=embed)
    
    # Log to ticket-log
    await log_ticket_event(guild, ctx.author, "closed", ticket_channel.name, "Ticket resolved")
    
    # Delete channel after 5 seconds
    await ctx.send("This ticket will be deleted in 5 seconds...")
    await ticket_channel.delete(delay=5)

@bot.command(name="add")
@commands.has_any_role(ADMIN, MOD)
async def add_to_ticket(ctx, member: discord.Member):
    """Add a user to the current ticket"""
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("❌ This command only works in ticket channels.", delete_after=5)
        return
    
    await ctx.channel.set_permissions(member, view_channel=True, send_messages=True)
    await ctx.send(f"✅ Added {member.mention} to this ticket.")

@bot.command(name="remove")
@commands.has_any_role(ADMIN, MOD)
async def remove_from_ticket(ctx, member: discord.Member):
    """Remove a user from the current ticket"""
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("❌ This command only works in ticket channels.", delete_after=5)
        return
    
    await ctx.channel.set_permissions(member, overwrite=None)
    await ctx.send(f"✅ Removed {member.mention} from this ticket.")

# ---------------- ADMIN COMMANDS ----------------

@bot.command(name="announce")
@commands.has_any_role(ADMIN)
async def announce(ctx, *, message: str):
    """Post an announcement to update-logs. Usage: !announce <message>"""
    await log_update(ctx.guild, message)
    await ctx.send("✅ Announcement posted to update-logs!")

@bot.command(name="logentry")
@commands.has_any_role(ADMIN, MOD)
async def manual_log_entry(ctx, member: discord.Member, *, action: str):
    """Manually log a player entry. Usage: !logentry @user <action>"""
    await log_entry(ctx.guild, member, action)
    await ctx.send(f"✅ Logged entry for {member.mention}")

# ---------------- EVENT HANDLERS ----------------

@bot.event
async def on_member_join(member):
    """Automatically log when someone joins the server"""
    await log_entry(member.guild, member, "joined the server", entry_type='entry')

@bot.event
async def on_member_remove(member):
    """Automatically log when someone leaves the server"""
    await log_entry(member.guild, member, "left the server", entry_type='entry')

# ---------------- READY ----------------

@bot.event
async def on_ready():
    print(f"INTERPRETER BOT ONLINE as {bot.user}")
    print(f"Connected to {len(bot.guilds)} guild(s)")
    for guild in bot.guilds:
        bot_member = guild.get_member(bot.user.id)
        print(f"  - {guild.name}: Bot's top role is '{bot_member.top_role.name}' at position {bot_member.top_role.position}")
        
        # Send startup message to update-logs
        await log_update(guild, "🟢 ARG Bot is now online!")

bot.run(TOKEN)