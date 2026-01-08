# DaisyXMusic (Telegram bot project)
# Copyright (C) 2021  Inuka Asith & Rojserbest

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


import requests
from pyrogram import Client as Bot

from MusikVcg.config import API_HASH, API_ID, BG_IMAGE, BOT_TOKEN
from MusikVcg.services.callsmusic import run

response = requests.get(BG_IMAGE)
file = open("./etc/foreground.png", "wb")
file.write(response.content)
file.close()

bot = Bot(
    ":memory:",
    API_ID,
    API_HASH,
    bot_token=BOT_TOKEN,
    plugins=dict(root="MusikVcg.modules"),
)

# Debug: ensure critical env vars are loaded
print('DEBUG: BOT_TOKEN present:', bool(BOT_TOKEN))
print('DEBUG: API_ID present:', bool(API_ID))
print('DEBUG: API_HASH present:', bool(API_HASH))
bot.start()

# Start the userbot client (callsmusic) only if a session file exists.
# If no user session is configured, skip starting it to avoid an interactive prompt
# (phone number / bot token). This lets the bot run in environments without a user
# session while preserving callsmusic behavior when a session is present.
import os
from MusikVcg import config
session_file = f"{config.SESSION_NAME}.session"
if config.SESSION_NAME and config.SESSION_NAME != ":memory:" and os.path.exists(session_file):
    run()
else:
    print(f"Skipping user client startup; session file not found: {session_file}")
