import discord 
from discord.ext import commands
import os
import psycopg2
from dotenv import load_dotenv


load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
DB_HOST = os.getenv('DB_HOST')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASS = os.getenv('DB_PASS')
DB_PORT = os.getenv('DB_PORT')

def get_db_connection():
    return psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
    )

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)


@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

@bot.command()
async def adduser(ctx, *, name: str):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
                "INSERT INTO users.basicinfo (name) VALUES (%s)",
                (name,)
        )
        conn.commit()
        cur.close()
        conn.close()
        await ctx.send(f"User '{name}' added to the database.")
    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command()
async def lastusers(ctx):
    try: 
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT name, created_at
            FROM users.basicinfo
            ORDER BY created_at DESC
            LIMIT 5
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            await ctx.send("No users found in the database.")
            return

        message = "**LAST 5 users added:**\n"
        for name, created_at in rows:
            message += f"- {name} (added at {created_at:%Y-%m-%d %H:%M:%S})\n"

        await ctx.send(message)

    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command()
async def edituser(ctx,user_id:int, *, new_name: str):
    """
    Edit a user's name in the db by their ID.
    Usage: !edituser <id> <new_name>
    """
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
                "UPDATE users.basicinfo SET name = %s WHERE id = %s RETURNING id",
                (new_name, user_id)
        )
        updated =cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()

        if updated:
            await ctx.send(f"User with ID '{user_id}' updated to '{new_name}'.")
        else:
            await ctx.send(f"No user found with ID '{user_id}'. ")

    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.command()
async def viewusers(ctx, start_id: int, end_id: int):
    """ 
    View multiple users in a range of IDs.
    Usage: !viewusers <start_id> <end_id>
    """
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
                """
                SELECT id, name, created_at
                FROM users.basicinfo
                WHERE id BETWEEN %s AND %s
                ORDER BY id ASC
                """,
                (start_id, end_id)
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            await ctx.send(f"No users found in the range {start_id}-{end_id}.")
            return

        message = f"**Users with ID's from {start_id} to {end_id}:**\n"
        for id, name, created_at in rows:
            message += f"- id '{id}' | {name} | {created_at:%Y-%m-%d %H:%M:%S}\n"

        await ctx.send(message)

    except Exception as e:
        await ctx.send(f"Error: {e}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.content.startswith('!hello'):
        await message.channel.send('Hello!')

    await bot.process_commands(message)

@bot.command(name='add')
async def add(ctx, a: int, b: int):
    await ctx.send(a + b)

bot.run(TOKEN)


