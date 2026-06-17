import discord
from discord.ext import commands

TOKEN = "Token Here"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print("BOT ONLINE:", bot.user)

@bot.command()
async def ping(ctx):
    print("PING RECEIVED")
    await ctx.send("pong")

bot.run(TOKEN)