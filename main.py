# 使用環境 Python 3.12.3

"""
Bot起動用エントリーポイント
--------------------------
コマンドの実装は cogs/ 以下に分割されている。
使い方:
  1. poetry add discord.py python-dotenv
  2. .env に DISCORD_BOT_TOKEN=あなたのトークン を記述
  3. poetry run python main.py で起動

新しいコマンドを追加する場合:
  cogs/ に新しいファイルを作り、末尾の EXTENSIONS リストにモジュール名を追加する。
"""

import asyncio
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError(
        ".envファイルに DISCORD_BOT_TOKEN が設定されていません。"
        ".env を作成し、DISCORD_BOT_TOKEN=あなたのトークン と記述してください。"
    )

# 読み込むCog(コマンドファイル)一覧。増えたらここに追記する。
EXTENSIONS = [
    "cogs.invite",
]

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"ログイン完了: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"{len(synced)} 個のスラッシュコマンドを同期しました")
    except Exception as e:
        print(f"コマンド同期に失敗しました: {e}")


async def main():
    async with bot:
        for extension in EXTENSIONS:
            await bot.load_extension(extension)
            print(f"読み込み完了: {extension}")
        await bot.start(BOT_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())