"""
招待リンク生成コマンド (Cog)
--------------------------
main.py から bot.load_extension("cogs.invite") で読み込まれる。
"""

import discord
from discord import app_commands
from discord.ext import commands


class InviteView(discord.ui.View):
    def __init__(self, channel: discord.abc.GuildChannel):
        # timeout=None にするとボットが再起動するまでボタンが有効なままになる
        super().__init__(timeout=180)
        self.channel = channel

    @discord.ui.button(label="招待リンクを生成", style=discord.ButtonStyle.primary, emoji="🔗")
    async def generate_invite(self, interaction: discord.Interaction, button: discord.ui.Button):
        print(f"招待リンクを作成: {interaction.user} が {self.channel} でボタンを押した")
        try:
            invite = await self.channel.create_invite(
                max_age=86400 * 5,  # 有効期限(秒) 0にすると無期限
                max_uses=1,         # 使用回数の上限 0にすると無制限
                unique=True,        # 毎回ユニークなリンクを発行する
                reason=f"{interaction.user} がボタンで生成",
            )
            await interaction.response.send_message(
                f"招待リンクを発行しました:\n{invite.url}",
                ephemeral=True,  # 押した本人にだけ見えるようにする
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                "招待リンクを作成する権限がありません。ボットの権限を確認してください。",
                ephemeral=True,
            )
        except Exception as e:
            await interaction.response.send_message(
                f"エラーが発生しました: {e}",
                ephemeral=True,
            )


class InviteCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="invite", description="指定したチャンネルの招待リンクを生成するボタンを表示します")
    @app_commands.describe(channel="招待リンクを発行したいチャンネル(省略時は実行したチャンネル)")
    @app_commands.default_permissions(administrator=True)
    async def invite_command(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel | discord.VoiceChannel = None,
    ):
        print(f"inviteコマンドを実行: {interaction.user} が {channel or interaction.channel} で")

        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "このコマンドは管理者のみ使用できます。",
                ephemeral=True,
            )
            return

        target_channel = channel or interaction.channel

        if not isinstance(target_channel, (discord.TextChannel, discord.VoiceChannel)):
            await interaction.response.send_message(
                "招待リンクを作成できるのはテキストチャンネルまたはボイスチャンネルのみです。",
                ephemeral=True,
            )
            return

        view = InviteView(target_channel)
        await interaction.response.send_message(
            f"下のボタンを押すと、{target_channel.mention} への招待リンクが発行されます。",
            view=view,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(InviteCog(bot))