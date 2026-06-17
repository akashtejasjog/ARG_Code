# ARG Discord Bot - Complete Documentation

## 🎉 Complete Feature List

Your ARG bot is a **fully-featured Discord-based interactive story system** with the following capabilities:

---

## 📋 Core Story Progression Features

### ✅ Node-Based Progression
- **Dynamic Category Unlocking**: Discord categories appear/disappear based on player progress
- **Role-Based Access Control**: Each node has an `unlock:NodeName` role that controls visibility
- **Answer-Based Navigation**: Players DM the bot with answers to progress through the story

### ✅ Token System
- **State Tracking**: Tokens like `Grace`, `Favor`, `Blackmail`, `Genocide` track player choices
- **Conditional Logic**: Story branches based on tokens acquired
- **Persistent State**: Tokens remain throughout the entire ARG

### ✅ Conditional Branching
**Supported Conditions:**
- `token: "TokenName"` - Check if player has specific token
- `not_token: "TokenName"` - Check if player lacks specific token
- `all_tokens: [...]` - Require ALL listed tokens
- `any_tokens: [...]` - Require ANY listed token
- `visited_min: {sites: [...], count: N}` - Require N sites completed

**Example:**
```yaml
Check1P:
  choices:
  - answers: ["continue"]
    conditions:
      all_tokens: ["Puzzle1", "Puzzle2"]
    effects:
      unlock: ["Medicine"]
  - answers: ["continue"]
    effects:
      unlock: ["Back-Home-Medless"]
```

### ✅ Auto-Progression
- **Automatic Unlocks**: Nodes can unlock automatically when conditions are met
- **No Player Input Required**: Perfect for triggers and reveals
- **Example**: Triangulation unlocks after completing 2 out of 3 investigation sites

**Example:**
```yaml
Triangulation:
  auto:
  - conditions:
      visited_min:
        sites: ["Visited_Site_A", "Visited_Site_B", "Visited_Site_C"]
        count: 2
    effects:
      unlock: ["Site-D"]
```

### ✅ Catch-All / Wildcard Answers
- **Fallback Responses**: Use `*` as a catch-all for unrecognized inputs
- **Custom Error Handling**: Different fallbacks per node
- **No Progression Option**: Can give feedback without unlocking anything

**Example:**
```yaml
Puzzle:
  choices:
  - answers: ["solution"]
    effects:
      unlock: ["Next-Puzzle"]
  - answers: ["*"]
    effects:
      message: "Incorrect. Try again."
```

### ✅ Multiple Valid Answers
- **Synonyms**: Multiple answers lead to same destination
- **Flexibility**: Accommodates different player inputs

**Example:**
```yaml
choices:
- answers: ["continue", "proceed", "next", "go"]
  effects:
    unlock: ["Next-Node"]
```

### ✅ Bot Messages
- **Custom Responses**: Bot sends messages when players make choices
- **Immersive Feedback**: Confirms actions, provides flavor text
- **Conditional Messages**: Different messages for different paths

**Example:**
```yaml
effects:
  unlock: ["Next-Node"]
  message: "Correct! You proceed to the next area."
```

---

## 📊 Logging & Administration

### ✅ Comprehensive State Logging
**Entry Logs Channel** (`#entry-logs`):
- 🔓 **Node Unlocked** (Green) - Every category unlock
- 🎖️ **Token Acquired** (Gold) - Every state token
- ➡️ **Player Progression** (Purple) - Player choices
- 🔵 **Join/Leave** (Blue) - Server entry/exit

### ✅ Update Logs
**Update Logs Channel** (`#update-logs`):
- 📢 **Admin Announcements** - Post updates with `!announce`
- 🟢 **Bot Status** - Automatic online/offline notifications

### ✅ Ticket System
**Full Support System:**
- Players create tickets with `!ticket <reason>` in `#ticket-create`
- Private channels created automatically
- Admin/Mod access controls
- Commands: `!close`, `!add @user`, `!remove @user`
- All actions logged to `#ticket-log`

---

## 🎮 Player Commands (DMs)

```bash
!status          # View your unlocked nodes and tokens
!reset           # Reset all your progress
!checkperms      # Check bot permissions (debug)
```

---

## 👑 Admin Commands

### Server Management
```bash
!bootstrap       # Setup entire server structure
!wipe            # Delete all ARG categories and roles
```

### Logging
```bash
!announce <message>           # Post to update-logs
!logentry @user <action>      # Manually log an event
```

### Tickets
```bash
!close                        # Close current ticket
!add @user                    # Add user to ticket
!remove @user                 # Remove user from ticket
```

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8+
- `pip install discord.py pyyaml`
- Discord bot token
- Discord server with admin access

### Step 1: Configure Bot Token
Edit all Python files:
```python
TOKEN = "your-bot-token-here"
```

### Step 2: Bootstrap Server
```bash
python bootstrap.py
```
Then in Discord (as Admin): `!bootstrap`

### Step 3: Configure Bot Role Position
1. **Server Settings → Roles**
2. Drag bot role **ABOVE** all `unlock:` and `token:` roles

### Step 4: Start the Bot
```bash
python interpreter.py
```

### Step 5: Test
DM the bot: `choice-of-governance`

---

## 📝 Story YAML Examples

### Basic Node
```yaml
NodeName:
  choices:
  - answers: ["answer1", "answer2"]
    effects:
      unlock: ["Next-Node"]
      message: "Optional bot response"
```

### Conditional Node
```yaml
NodeName:
  choices:
  - answers: ["option1"]
    conditions:
      token: "RequiredToken"
    effects:
      unlock: ["Path-A"]
  - answers: ["option1"]
    effects:
      unlock: ["Path-B"]
```

### Auto-Unlock Node
```yaml
NodeName:
  auto:
  - conditions:
      all_tokens: ["Token1", "Token2"]
    effects:
      unlock: ["Secret-Area"]
```

### Token-Granting Node
```yaml
NodeName:
  choices:
  - answers: ["action"]
    effects:
      tokens:
        TokenName: true
      unlock: ["Next-Node"]
```

### Catch-All Node
```yaml
NodeName:
  choices:
  - answers: ["correct-answer"]
    effects:
      unlock: ["Success"]
  - answers: ["*"]
    effects:
      message: "Try again."
```

---

## 🐛 Troubleshooting

### Categories Don't Appear
1. Check bot role position (must be above unlock: roles)
2. Verify role was granted (`!status`)
3. Check `#entry-logs`

### Bot Doesn't Respond
1. Check bot is online
2. Verify you have unlocked nodes
3. Enable debug role

### Conditionals Not Working
1. Check token spelling
2. Verify token was granted
3. Use `!status`

---

## ✅ Complete Feature Checklist

**Story System:**
- [x] Node-based progression
- [x] Role-based access control  
- [x] Token system
- [x] Conditional branching (all types)
- [x] Auto-progression
- [x] Multiple valid answers
- [x] Catch-all/wildcard answers
- [x] Bot messages
- [x] Looping paths
- [x] Multi-stage puzzles
- [x] Conditional endings

**Administration:**
- [x] Full state logging
- [x] Entry/exit logging
- [x] Admin announcements
- [x] Ticket system
- [x] Manual logging
- [x] Bootstrap/wipe scripts

**Player Features:**
- [x] DM-based progression
- [x] Status checking
- [x] Progress reset
- [x] Debug mode
- [x] Ticket creation

---

## 📞 Quick Reference

**Player Actions:**
- DM bot with answers → Progress
- `!ticket <reason>` → Get help
- `!status` → Check progress
- `!reset` → Start over

**Admin Actions:**
- `!announce <msg>` → Post update
- `!logentry @user <action>` → Manual log
- Check `#entry-logs` → Monitor activity

---

**Version:** 1.0 Final  
**Status:** Production Ready ✅