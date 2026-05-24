import discord
from discord.ext import commands
import asyncio
from datetime import timedelta

# ──────────────────────────────────────────────
#  CONFIGURACIÓN  — cambia estos valores
# ──────────────────────────────────────────────
TOKEN        = "MTUwNzg5NTczNTQ1NzI4ODM0Nw.Gt6Zsz.2R18F4m9NzOp17NcbKfOrs5BrTr96mgJZH5FZY"         
 # Token de tu bot en Discord Developer Portal
PREFIX       = "!"                       # Prefijo de comandos
WELCOME_CH   = "bienvenidos"             # Nombre del canal de bienvenida
LOG_CH       = "registro-moderacion"     # Canal donde se loguean acciones (opcional)
# ──────────────────────────────────────────────

intents = discord.Intents.default()
intents.members   = True   # Para el evento on_member_join
intents.message_content = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

# ══════════════════════════════════════════════
#  EVENTOS
# ══════════════════════════════════════════════

@bot.event
async def on_ready():
    print(f"✅  Bot conectado como {bot.user} (ID: {bot.user.id})")
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name=f"{PREFIX}help | Protegiendo el servidor"
        )
    )

# ── Bienvenida ────────────────────────────────
@bot.event
async def on_member_join(member: discord.Member):
    channel = discord.utils.get(member.guild.text_channels, name=WELCOME_CH)
    if not channel:
        return  # Si el canal no existe, no hace nada

    embed = discord.Embed(
        title=f"👋 ¡Bienvenido/a a {member.guild.name}!",
        description=(
            f"Hola {member.mention}, nos alegra que estés aquí. 🎉\n\n"
            f"**Miembro número:** `{member.guild.member_count}`\n"
            f"**Cuenta creada:** <t:{int(member.created_at.timestamp())}:R>\n\n"
            "📌 Lee las reglas antes de participar.\n"
            f"💬 Usa `{PREFIX}help` para ver los comandos disponibles."
        ),
        color=discord.Color.green()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_footer(text=f"ID: {member.id}")
    await channel.send(embed=embed)

# ══════════════════════════════════════════════
#  AYUDA PERSONALIZADA
# ══════════════════════════════════════════════

@bot.command(name="help")
async def ayuda(ctx):
    embed = discord.Embed(
        title="📖 Lista de comandos",
        color=discord.Color.blurple()
    )
    embed.add_field(
        name="🔨 Moderación",
        value=(
            f"`{PREFIX}kick <usuario> [razón]` — Expulsa a un usuario\n"
            f"`{PREFIX}ban <usuario> [razón]`  — Banea a un usuario\n"
            f"`{PREFIX}unban <ID>`             — Desbanea por ID\n"
            f"`{PREFIX}mute <usuario> <mins> [razón]` — Silencia temporalmente\n"
            f"`{PREFIX}unmute <usuario>`       — Quita el silencio\n"
            f"`{PREFIX}warn <usuario> [razón]` — Advierte a un usuario\n"
            f"`{PREFIX}clear <cantidad>`       — Borra mensajes (1-100)"
        ),
        inline=False
    )
    embed.add_field(
        name="ℹ️ Información",
        value=(
            f"`{PREFIX}userinfo [usuario]`     — Info de un usuario\n"
            f"`{PREFIX}serverinfo`             — Info del servidor\n"
            f"`{PREFIX}ping`                   — Latencia del bot"
        ),
        inline=False
    )
    embed.set_footer(text=f"Prefijo: {PREFIX}  |  {ctx.guild.name}")
    await ctx.send(embed=embed)

# ══════════════════════════════════════════════
#  MODERACIÓN
# ══════════════════════════════════════════════

# ── !kick ─────────────────────────────────────
@bot.command(name="kick")
@commands.has_permissions(kick_members=True)
async def kick(ctx, miembro: discord.Member, *, razon: str = "Sin razón especificada"):
    if miembro == ctx.author:
        return await ctx.send("❌ No puedes expulsarte a ti mismo.")
    if miembro.top_role >= ctx.author.top_role:
        return await ctx.send("❌ No puedes expulsar a alguien con un rango igual o superior al tuyo.")

    await miembro.kick(reason=f"{ctx.author} → {razon}")

    embed = discord.Embed(title="👢 Usuario expulsado", color=discord.Color.orange())
    embed.add_field(name="Usuario", value=f"{miembro} (`{miembro.id}`)")
    embed.add_field(name="Moderador", value=ctx.author.mention)
    embed.add_field(name="Razón", value=razon, inline=False)
    await ctx.send(embed=embed)

    # DM al usuario expulsado
    try:
        await miembro.send(
            f"Has sido **expulsado** de **{ctx.guild.name}**.\n**Razón:** {razon}"
        )
    except discord.Forbidden:
        pass

# ── !ban ──────────────────────────────────────
@bot.command(name="ban")
@commands.has_permissions(ban_members=True)
async def ban(ctx, miembro: discord.Member, *, razon: str = "Sin razón especificada"):
    if miembro == ctx.author:
        return await ctx.send("❌ No puedes banearte a ti mismo.")
    if miembro.top_role >= ctx.author.top_role:
        return await ctx.send("❌ No puedes banear a alguien con un rango igual o superior al tuyo.")

    try:
        await miembro.send(
            f"Has sido **baneado** de **{ctx.guild.name}**.\n**Razón:** {razon}"
        )
    except discord.Forbidden:
        pass

    await miembro.ban(reason=f"{ctx.author} → {razon}", delete_message_days=1)

    embed = discord.Embed(title="🔨 Usuario baneado", color=discord.Color.red())
    embed.add_field(name="Usuario", value=f"{miembro} (`{miembro.id}`)")
    embed.add_field(name="Moderador", value=ctx.author.mention)
    embed.add_field(name="Razón", value=razon, inline=False)
    await ctx.send(embed=embed)

# ── !unban ────────────────────────────────────
@bot.command(name="unban")
@commands.has_permissions(ban_members=True)
async def unban(ctx, user_id: int):
    try:
        user = await bot.fetch_user(user_id)
        await ctx.guild.unban(user)
        embed = discord.Embed(
            title="✅ Usuario desbaneado",
            description=f"{user} (`{user_id}`) ha sido desbaneado.",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)
    except discord.NotFound:
        await ctx.send("❌ No encontré ese usuario o no está baneado.")

# ── !mute (timeout nativo de Discord) ─────────
@bot.command(name="mute")
@commands.has_permissions(moderate_members=True)
async def mute(ctx, miembro: discord.Member, minutos: int, *, razon: str = "Sin razón especificada"):
    if minutos < 1 or minutos > 40320:   # máximo 28 días
        return await ctx.send("❌ Los minutos deben estar entre 1 y 40 320 (28 días).")

    duracion = timedelta(minutes=minutos)
    await miembro.timeout(duracion, reason=f"{ctx.author} → {razon}")

    embed = discord.Embed(title="🔇 Usuario silenciado", color=discord.Color.gold())
    embed.add_field(name="Usuario", value=miembro.mention)
    embed.add_field(name="Duración", value=f"{minutos} minuto(s)")
    embed.add_field(name="Razón", value=razon, inline=False)
    await ctx.send(embed=embed)

# ── !unmute ───────────────────────────────────
@bot.command(name="unmute")
@commands.has_permissions(moderate_members=True)
async def unmute(ctx, miembro: discord.Member):
    await miembro.timeout(None)
    await ctx.send(f"🔊 {miembro.mention} ya puede volver a hablar.")

# ── !warn ─────────────────────────────────────
advertencias = {}   # Diccionario simple en memoria (reinicia con el bot)

@bot.command(name="warn")
@commands.has_permissions(kick_members=True)
async def warn(ctx, miembro: discord.Member, *, razon: str = "Sin razón especificada"):
    uid = miembro.id
    advertencias.setdefault(uid, []).append(razon)
    total = len(advertencias[uid])

    embed = discord.Embed(title="⚠️ Advertencia emitida", color=discord.Color.yellow())
    embed.add_field(name="Usuario", value=miembro.mention)
    embed.add_field(name="Razón", value=razon, inline=False)
    embed.add_field(name="Total de advertencias", value=str(total))
    await ctx.send(embed=embed)

    try:
        await miembro.send(
            f"⚠️ Has recibido una advertencia en **{ctx.guild.name}**.\n"
            f"**Razón:** {razon}\n**Total:** {total}"
        )
    except discord.Forbidden:
        pass

# ── !clear ────────────────────────────────────
@bot.command(name="clear", aliases=["purge", "limpiar"])
@commands.has_permissions(manage_messages=True)
async def clear(ctx, cantidad: int):
    if cantidad < 1 or cantidad > 100:
        return await ctx.send("❌ Indica un número entre 1 y 100.")
    eliminados = await ctx.channel.purge(limit=cantidad + 1)  # +1 para incluir el comando
    msg = await ctx.send(f"🗑️ {len(eliminados) - 1} mensaje(s) eliminados.")
    await asyncio.sleep(4)
    await msg.delete()

# ══════════════════════════════════════════════
#  INFORMACIÓN
# ══════════════════════════════════════════════

@bot.command(name="ping")
async def ping(ctx):
    latencia = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! Latencia: **{latencia} ms**")

@bot.command(name="userinfo")
async def userinfo(ctx, miembro: discord.Member = None):
    miembro = miembro or ctx.author
    roles = [r.mention for r in miembro.roles if r.name != "@everyone"]

    embed = discord.Embed(title=f"👤 Info de {miembro}", color=miembro.color)
    embed.set_thumbnail(url=miembro.display_avatar.url)
    embed.add_field(name="ID",         value=miembro.id)
    embed.add_field(name="Apodo",      value=miembro.display_name)
    embed.add_field(name="Cuenta creada", value=f"<t:{int(miembro.created_at.timestamp())}:R>")
    embed.add_field(name="Se unió",    value=f"<t:{int(miembro.joined_at.timestamp())}:R>")
    embed.add_field(name=f"Roles ({len(roles)})", value=" ".join(roles) or "Ninguno", inline=False)
    await ctx.send(embed=embed)

@bot.command(name="serverinfo")
async def serverinfo(ctx):
    g = ctx.guild
    embed = discord.Embed(title=f"🏠 {g.name}", color=discord.Color.blurple())
    if g.icon:
        embed.set_thumbnail(url=g.icon.url)
    embed.add_field(name="Dueño",    value=g.owner.mention)
    embed.add_field(name="Miembros", value=g.member_count)
    embed.add_field(name="Canales",  value=len(g.channels))
    embed.add_field(name="Roles",    value=len(g.roles))
    embed.add_field(name="Creado",   value=f"<t:{int(g.created_at.timestamp())}:R>")
    embed.add_field(name="ID",       value=g.id)
    await ctx.send(embed=embed)

# ══════════════════════════════════════════════
#  MANEJO DE ERRORES
# ══════════════════════════════════════════════

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ No tienes permisos para usar ese comando.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Faltan argumentos. Usa `{PREFIX}help` para ver cómo usar el comando.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("❌ No encontré ese usuario.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Argumento inválido. Revisa que el comando esté bien escrito.")
    elif isinstance(error, commands.CommandNotFound):
        pass   # Ignora comandos inexistentes silenciosamente
    else:
        await ctx.send(f"⚠️ Error inesperado: `{error}`")
        raise error

# ══════════════════════════════════════════════
#  INICIO
# ══════════════════════════════════════════════

bot.run(TOKEN)
