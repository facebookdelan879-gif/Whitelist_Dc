import discord
from discord.ext import commands
import aiohttp

GUILD_ID = 1502011695495643167
ROLE_ID = 1502257536940642405
ADMIN_CHANNEL_ID = 1502607753464643648

IMAGE_URL = "https://cdn.discordapp.com/attachments/1502323350117027910/1502323421957062666/file_000000003cec7208ac9b89c54e9b71fb.png?ex=69fff3f7&is=69fea277&hm=b299290af7a5e402160bedbb93f08b3b5a9edef42f58c68ea9e20393bc71e4ad&"
WEBHOOK_URL = None


# =========================
# ปุ่มอนุมัติ
# =========================
class ApproveView(discord.ui.View):

    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(
        label="อนุมัติ",
        style=discord.ButtonStyle.green,
        emoji="✅",
        custom_id="approve_button"
    )
    async def approve_button(self, button, interaction):

        guild = self.bot.get_guild(GUILD_ID)
        role = guild.get_role(ROLE_ID)

        embed = interaction.message.embeds[0]
        user_text = embed.fields[0].value

        user_id = int(user_text.split("ID: ")[1])

        member = guild.get_member(user_id)

        if member is None:
            await interaction.response.send_message(
                "❌ ไม่พบสมาชิก",
                ephemeral=True
            )
            return

        await member.add_roles(role)

        success_embed = discord.Embed(
            title="✅ อนุมัติสำเร็จ",
            description=f"{member.mention} ได้รับยศเรียบร้อยแล้ว",
            color=0x00ff00
        )

        await interaction.response.edit_message(
            embed=success_embed,
            view=None
        )

    @discord.ui.button(
        label="ปฏิเสธ",
        style=discord.ButtonStyle.red,
        emoji="❌",
        custom_id="deny_button"
    )
    async def deny_button(self, button, interaction):

        deny_embed = discord.Embed(
            title="❌ ปฏิเสธคำขอ",
            description="คำขอถูกปฏิเสธ",
            color=0xff0000
        )

        await interaction.response.edit_message(
            embed=deny_embed,
            view=None
        )


# =========================
# Modal
# =========================
class VerifyModal(discord.ui.Modal):

    def __init__(self, bot):

        super().__init__(title="แบบฟอร์มรับยศ")

        self.bot = bot

        self.name = discord.ui.InputText(
            label="ชื่อ"
        )

        self.age = discord.ui.InputText(
            label="อายุ"
        )

        self.reason = discord.ui.InputText(
            label="ตามมาจากไหน",
            style=discord.InputTextStyle.long
        )

        self.add_item(self.name)
        self.add_item(self.age)
        self.add_item(self.reason)

    async def callback(self, interaction):

        admin_channel = self.bot.get_channel(
            ADMIN_CHANNEL_ID
        )

        embed = discord.Embed(
            title="📋 มีคำขอรับยศใหม่",
            color=0x5865F2
        )

        embed.add_field(
            name="ผู้ใช้",
            value=f"{interaction.user.mention}\nID: {interaction.user.id}",
            inline=False
        )

        embed.add_field(
            name="ชื่อ",
            value=self.name.value,
            inline=False
        )

        embed.add_field(
            name="อายุ",
            value=self.age.value,
            inline=False
        )

        embed.add_field(
            name="ตามมาจากไหน",
            value=self.reason.value,
            inline=False
        )

        embed.set_thumbnail(
            url=interaction.user.avatar.url
        )

        if IMAGE_URL:
            embed.set_image(url=IMAGE_URL)

        await admin_channel.send(
            embed=embed,
            view=ApproveView(self.bot)
        )

        await interaction.response.send_message(
            "📨 ส่งแบบฟอร์มเรียบร้อย",
            ephemeral=True
        )


# =========================
# ปุ่มเปิดฟอร์ม
# =========================
class VerifyView(discord.ui.View):

    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(
        label="กรอกแบบฟอร์ม",
        style=discord.ButtonStyle.blurple,
        emoji="📋",
        custom_id="verify_button"
    )
    async def verify_button(self, button, interaction):

        await interaction.response.send_modal(
            VerifyModal(self.bot)
        )


# =========================
# COG
# =========================
class Verify(commands.Cog):

    def __init__(self, bot):

        self.bot = bot

        self.bot.add_view(
            VerifyView(bot)
        )

        self.bot.add_view(
            ApproveView(bot)
        )

    # =========================
    # สร้าง webhook
    # =========================
    async def create_webhook(self):

        global WEBHOOK_URL

        channel = self.bot.get_channel(
            ADMIN_CHANNEL_ID
        )

        if channel is None:
            print("❌ ไม่พบห้อง")
            return

        try:

            webhooks = await channel.webhooks()

            for webhook in webhooks:

                if webhook.name == "NEXUS BOT":

                    WEBHOOK_URL = webhook.url

                    print("✅ ใช้ Webhook เดิม")

                    return

            webhook = await channel.create_webhook(
                name="NEXUS BOT"
            )

            WEBHOOK_URL = webhook.url

            print("✅ สร้าง Webhook สำเร็จ")

        except Exception as e:
            print(e)

    # =========================
    # ส่ง webhook
    # =========================
    async def send_webhook(
        self,
        title,
        description,
        color
    ):

        if WEBHOOK_URL is None:
            return

        embed = {
            "title": title,
            "description": description,
            "color": color
        }

        async with aiohttp.ClientSession() as session:

            webhook = discord.Webhook.from_url(
                WEBHOOK_URL,
                session=session
            )

            await webhook.send(
                embed=discord.Embed.from_dict(embed),
                username="NEXUS BOT"
            )

    # =========================
    # ONLINE
    # =========================
    @commands.Cog.listener()
    async def on_ready(self):

        print(f"✅ โหลด Verify Cog แล้ว")

        await self.create_webhook()

        await self.send_webhook(
            "🟢 BOT ONLINE",
            f"{self.bot.user} ออนไลน์แล้ว",
            0x00ff00
        )

    # =========================
    # setup command
    # =========================
    @commands.command()
    @commands.has_permissions(
        administrator=True
    )
    async def setup(self, ctx):

        embed = discord.Embed(
            title="🎀 : Whitelist (Auto Whitelist)",
            description="กดปุ่มด้านล่างเพื่อกรอกแบบฟอร์ม",
            color=0x5865F2
        )

        if IMAGE_URL:
            embed.set_image(url=IMAGE_URL)

        await ctx.send(
            embed=embed,
            view=VerifyView(self.bot)
        )


# =========================
# โหลด cog
# =========================
def setup(bot):

    bot.add_cog(
        Verify(bot)
    )