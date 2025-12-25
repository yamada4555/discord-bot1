import discord
import requests
import tempfile

TOKEN = "" #トークンを入力してください 

intents = discord.Intents.default()
intents.voice_states = True
intents.message_content = True

bot = discord.Bot(intents=intents)

voice_client = None
text_channel = None

def post_audio(text: str, speaker: int):
    URL = "http://127.0.0.1:50021/audio_query"
    params = {"text": text, "speaker": speaker}
    response = requests.post(URL, params=params)
    response.raise_for_status()
    return response.json()

def post_synthesis(json_data: dict, speaker: int):
    URL = "http://127.0.0.1:50021/synthesis"
    params = {"speaker": speaker}
    response = requests.post(URL, json=json_data, params=params)
    response.raise_for_status()
    return response.content

def save_tempfile(text: str, speaker: int):
    json_data = post_audio(text, speaker)
    audio_data = post_synthesis(json_data, speaker)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as wf:
        wf.write(audio_data)
        return wf.name
      @bot.event
async def on_message(message):
    global text_channel, voice_client

    if message.author.bot:
        return

    if text_channel is None or message.channel != text_channel:
        return

    if voice_client is None or not voice_client.is_connected():
        return

    path = save_tempfile(message.content, 89)

    if voice_client.is_playing():
        voice_client.stop()

    voice_client.play(discord.FFmpegPCMAudio(path))

@bot.slash_command()
async def join(ctx):
    global voice_client, text_channel

    user = ctx.author

    if not user.voice or not user.voice.channel:
        await ctx.respond("ボイスチャンネルに接続していません。")
        return

    voice_channel = user.voice.channel

    if voice_client and voice_client.is_connected():
        await voice_client.move_to(voice_channel)
    else:
        voice_client = await voice_channel.connect()

    text_channel = ctx.channel

    path = save_tempfile("接続しました", 89)
    voice_client.play(discord.FFmpegPCMAudio(path))

    await ctx.respond("ボイスチャンネルに接続しました。")

@bot.slash_command()
async def left(ctx):
    global voice_client, text_channel

    if not voice_client or not voice_client.is_connected():
        await ctx.respond("ボイスチャンネルに接続していません。")
        return

    await voice_client.disconnect()
    voice_client = None
    text_channel = None

    await ctx.respond("切断しました。")

bot.run(TOKEN)
