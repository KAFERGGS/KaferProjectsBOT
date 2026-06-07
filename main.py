import discord
from discord.ext import commands
from discord import app_commands
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
PORT = int(os.getenv("PORT", 8080))

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, *args):
        pass

def run_web():
    server = HTTPServer(("0.0.0.0", PORT), HealthHandler)
    server.serve_forever()

thread = threading.Thread(target=run_web, daemon=True)
thread.start()

intents = discord.Intents.default()
intents.message_content = True
intents.reactions = True

bot = commands.Bot(command_prefix="!", intents=intents, description="Bot para Kafer projects")

forbidden_emoji = {}  # guild_id -> emoji_str

@bot.event
async def on_ready():
    print(f"{bot.user} está online!")
    try:
        synced = await bot.tree.sync()
        print(f"Comandos slash sincronizados: {len(synced)}")
    except Exception as e:
        print(f"Error al sincronizar: {e}")

@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id == bot.user.id:
        return
    guild_id = payload.guild_id
    if guild_id not in forbidden_emoji:
        return
    forbidden = forbidden_emoji[guild_id]
    emoji_str = str(payload.emoji)
    if emoji_str == forbidden:
        guild = bot.get_guild(guild_id)
        if guild:
            channel = guild.get_channel(payload.channel_id)
            if channel:
                try:
                    message = await channel.fetch_message(payload.message_id)
                    await message.remove_reaction(payload.emoji, payload.member)
                except:
                    pass

@bot.tree.command(name="embed", description="Envía un mensaje bonito en embed")
@app_commands.describe(
    titulo="Título del embed",
    descripcion="Descripción del embed",
    color="Color en hex (ej: #FF5733)",
    imagen="URL de imagen (opcional)",
    miniatura="URL de miniatura (opcional)"
)
async def embed(
    interaction: discord.Interaction,
    titulo: str,
    descripcion: str,
    color: str = "#5865F2",
    imagen: str = None,
    miniatura: str = None
):
    try:
        color_int = int(color.lstrip("#"), 16)
    except:
        color_int = 0x5865F2
    embed = discord.Embed(title=titulo, description=descripcion, color=color_int)
    if imagen:
        embed.set_image(url=imagen)
    if miniatura:
        embed.set_thumbnail(url=miniatura)
    embed.set_footer(text="KaferProjects BOT", icon_url=bot.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ping", description="Muestra la latencia del bot")
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 ¡Pong!",
        description=f"Latencia: **{latency}ms**",
        color=0x00FF00
    )
    embed.set_footer(text="KaferProjects BOT", icon_url=bot.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="imagen", description="Muestra una imagen en un embed bonito")
@app_commands.describe(url="URL de la imagen", titulo="Título opcional")
async def imagen(interaction: discord.Interaction, url: str, titulo: str = None):
    embed = discord.Embed(
        title=titulo or "🖼️ Imagen",
        color=0x9B59B6
    )
    embed.set_image(url=url)
    embed.set_footer(text="KaferProjects BOT", icon_url=bot.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="banreact", description="Prohíbe una reacción (se auto-eliminará)")
@app_commands.describe(emoji="El emoji que quieres prohibir (ej: 😡, 🚫)")
async def banreact(interaction: discord.Interaction, emoji: str):
    forbidden_emoji[interaction.guild_id] = emoji
    embed = discord.Embed(
        title="🚫 Reacción Prohibida",
        description=f"El emoji {emoji} ahora está prohibido en este servidor.",
        color=0xFF0000
    )
    embed.set_footer(text="KaferProjects BOT", icon_url=bot.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="unbanreact", description="Elimina la prohibición de reacciones")
async def unbanreact(interaction: discord.Interaction):
    if interaction.guild_id in forbidden_emoji:
        del forbidden_emoji[interaction.guild_id]
    embed = discord.Embed(
        title="✅ Reacción Permitida",
        description="Ya no hay emojis prohibidos en este servidor.",
        color=0x00FF00
    )
    embed.set_footer(text="KaferProjects BOT", icon_url=bot.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="say", description="Envía un mensaje en embed con marco bonito")
@app_commands.describe(mensaje="El mensaje a mostrar")
async def say(interaction: discord.Interaction, mensaje: str):
    embed = discord.Embed(
        description=f"```\n{mensaje}\n```",
        color=0x2ECC71
    )
    embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
    embed.set_footer(text="KaferProjects BOT", icon_url=bot.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    bot.run(TOKEN)
