import io
import json
import os
import random
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import discord
from discord import app_commands
from discord.ext import commands, tasks

try:
    import aiohttp
except ImportError:
    aiohttp = None

try:
    from PIL import Image
except ImportError:
    Image = None

# ==========================================
# 1HP PRODUCTIONS — BOT2.PY CONFIGURATION
# ==========================================
GUILD_ID = 1000891493583695912
OWNER_ROLE_ID = 1325198481102606439
ADMIN_ROLE_ID = 1324868934972739634
SUPPORT_ROLE_ID = 1456402306894532679
STAFF_ROLE_ID = 1041539005445046282
LOA_ACTIVE_ROLE_ID = 1041539006430728194

ECONOMY_CHANNEL_ID = 1342232302343684146
GENERAL_CHAT_CHANNEL_ID = 1561826064567767080
STAFF_REQUEST_CHANNEL_ID = 1342243594529935410
BOOSTER_CHANNEL_ID = 1342233437901295710
AFFILIATIONS_POST_CHANNEL_ID = 1400519841139658943

MOD_LOG_CHANNEL_1_ID = 1342249369511923757
MOD_LOG_CHANNEL_2_ID = 1582867058293612645

AFFILIATION_BANNER_PATH = "affiliation_banner.jpg"

DATA_DIR = "/data" if os.path.exists("/data") else "."

ECONOMY_FILE = os.path.join(DATA_DIR, "economy.json")
CREWS_FILE = os.path.join(DATA_DIR, "crews.json")
BOUNTIES_FILE = os.path.join(DATA_DIR, "bounties.json")
LOAS_FILE = os.path.join(DATA_DIR, "loas.json")
RETIRES_FILE = os.path.join(DATA_DIR, "retirements.json")
POINTS_FILE = os.path.join(DATA_DIR, "member_points.json")
AFFILIATIONS_FILE = os.path.join(DATA_DIR, "affiliations.json")


BRAND_COLOR = 0xD4AF37
GREY_EMBED_COLOR = 0x7F8C8D
WHITE_EMBED_COLOR = 0xFFFFFF

OUR_1HP_ADVERTISEMENT = """# ✏️   1HP Productions

**Welcome to 1HP Productions!** Looking for a place where low health never stops the grind? You just found it. We’re a high-energy community built around playing games together, hosting wild events, dropping giveaways, designing custom assets like liveries, uniforms, and GFX, and building Roblox games and creative projects from the ground up. Whether you’re jumping into a match, claiming a prize, picking up fresh designs, testing out a new build, or just kicking back with the crew, there’s always something happening here. We keep things welcoming, active, and fair—just make sure to check the rules so everyone has a good time. Need help, have an idea, or want to connect with the team? Reach out to a mod or open a support ticket anytime. Grab a role, jump in, and let’s build something unforgettable!

🔗  https://discord.gg/1hproductions"""


def load_json(path: str, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path: str, data) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def get_eco_record(user_id: int) -> tuple[dict, dict]:
    eco = load_json(ECONOMY_FILE, {})
    uid = str(user_id)
    if uid not in eco:
        eco[uid] = {
            "cash": 0,
            "bank": 0,
            "xp": 0,
            "level": 1,
            "crowns": 0,
            "beast_wins": 0,
            "beast_losses": 0,
        }
    return eco, eco[uid]


def has_role(member: discord.Member, role_id: int) -> bool:
    return any(r.id == role_id for r in member.roles)


def can_manage_affiliate(member: discord.Member) -> bool:
    """Only Support Role (1456402306894532679) and Admin Role (1324868934972739634) / Administrators."""
    return (
        member.guild_permissions.administrator
        or has_role(member, ADMIN_ROLE_ID)
        or has_role(member, SUPPORT_ROLE_ID)
    )


def get_affiliation_banner_file() -> discord.File | None:
    if os.path.exists(AFFILIATION_BANNER_PATH):
        return discord.File(AFFILIATION_BANNER_PATH, filename="affiliation_banner.jpg")
    return None


async def extract_dominant_color(image_url: str | None, fallback: int = WHITE_EMBED_COLOR) -> int:
    """Downloads the partner's banner or thumbnail and samples its dominant vibrant color."""
    if not image_url or not aiohttp or not Image:
        return fallback
    try:
        timeout = aiohttp.ClientTimeout(total=6)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    return fallback
                raw = await resp.read()
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        img = img.resize((48, 48))
        pixels = list(img.getdata())

        vibrant = [
            (r, g, b)
            for (r, g, b) in pixels
            if not (r < 25 and g < 25 and b < 25) and not (r > 235 and g > 235 and b > 235)
        ]
        sample = vibrant if len(vibrant) >= 20 else pixels
        if not sample:
            return fallback

        buckets: dict[tuple[int, int, int], list[tuple[int, int, int]]] = {}
        for r, g, b in sample:
            key = (r // 16, g // 16, b // 16)
            buckets.setdefault(key, []).append((r, g, b))

        dominant_bucket = max(buckets.values(), key=len)
        avg_r = sum(p[0] for p in dominant_bucket) // len(dominant_bucket)
        avg_g = sum(p[1] for p in dominant_bucket) // len(dominant_bucket)
        avg_b = sum(p[2] for p in dominant_bucket) // len(dominant_bucket)
        return (avg_r << 16) | (avg_g << 8) | avg_b
    except Exception:
        return fallback


async def log_staff_audit(guild: discord.Guild | None, embed: discord.Embed) -> None:
    if not guild:
        return
    chan = guild.get_channel(MOD_LOG_CHANNEL_2_ID)
    if chan:
        try:
            await chan.send(embed=embed)
        except (discord.Forbidden, discord.HTTPException):
            pass


async def log_dual_mod(guild: discord.Guild | None, embed: discord.Embed) -> None:
    if not guild:
        return
    for chan_id in (MOD_LOG_CHANNEL_1_ID, MOD_LOG_CHANNEL_2_ID):
        chan = guild.get_channel(chan_id)
        if chan:
            try:
                await chan.send(embed=embed)
            except (discord.Forbidden, discord.HTTPException):
                pass


# ==========================================
# AFFILIATION INTERACTIVE WORKFLOW (PERSISTENT DRAFT & DIRECT UPLOADS)
# ==========================================
def build_affiliate_draft_embed(aff_id: str, aff: dict) -> discord.Embed:
    owner_val = f"`{aff['owner_id']}`" if aff.get("owner_id") else "*Not set yet*"
    count_val = f"`{aff['member_count']}`" if aff.get("member_count") else "*Not set yet*"
    rep_val = f"`{aff['rep_raw']}`" if aff.get("rep_raw") else "*Not set yet*"
    ad_preview = (
        f"```{aff['ad_text'][:900]}{'...' if len(aff['ad_text']) > 900 else ''}```"
        if aff.get("ad_text")
        else "*Not set yet — click **Set Advertisement** below*"
    )

    embed = discord.Embed(
        title="📝 Step 2 of 4 — Server & Advertisement Information",
        description=(
            "Fill out each field below using the buttons. **Every field saves automatically**, so you can leave "
            "this screen to grab your invite link or check your server stats without losing your progress:\n\n"
            f"• **Server Owner ID:** {owner_val}\n"
            f"• **Member Count (100+):** {count_val}\n"
            f"• **Server Representative:** {rep_val}\n"
            f"• **Advertisement:**\n{ad_preview}\n"
            "*Once all 4 fields above are filled in, click **Save & Continue to Images**.*"
        ),
        color=WHITE_EMBED_COLOR,
    )
    embed.set_footer(text=f"1HP Productions • Affiliation Draft • {aff_id}")
    return embed


def build_media_page_embed(aff_id: str, aff: dict) -> discord.Embed:
    banner_status = "✅ Uploaded" if aff.get("banner_url") else "*None uploaded*"
    thumb_status = "✅ Uploaded" if aff.get("thumbnail_url") else "*None uploaded*"
    awaiting_note = (
        "\n\n📥 **Upload Mode Active:** Drag and drop or upload your image file(s) directly in this chat right now "
        "(1 image = Banner; 2 images = 1st Banner, 2nd Thumbnail), or paste a direct `https://` image link!"
        if aff.get("awaiting_upload")
        else ""
    )

    embed = discord.Embed(
        title="🖼️ Step 3 of 4 — Optional Banner & Thumbnail Upload",
        description=(
            "**Adding a Banner & Thumbnail is OPTIONAL, though strongly advised.** If you upload one, our system "
            "will automatically match your affiliation embed color to your artwork (otherwise it defaults to clean **White**).\n\n"
            f"• **Banner Image:** {banner_status}\n"
            f"• **Thumbnail / Logo:** {thumb_status}"
            f"{awaiting_note}"
        ),
        color=WHITE_EMBED_COLOR,
    )
    if aff.get("banner_url"):
        embed.set_image(url=aff["banner_url"])
    if aff.get("thumbnail_url"):
        embed.set_thumbnail(url=aff["thumbnail_url"])
    embed.set_footer(text=f"1HP Productions • Media Setup • {aff_id}")
    return embed


def build_our_ad_page_embed(aff_id: str) -> discord.Embed:
    embed = discord.Embed(
        title="📢 Step 4 of 4 — Post Our Advertisement",
        description=(
            "Please copy and post the official **1HP Productions** advertisement below inside your server's partnerships/affiliations channel:\n\n"
            f"```markdown\n{OUR_1HP_ADVERTISEMENT}\n```\n"
            "Select **I Understand** once you have reviewed our advertisement and are ready to post it, "
            "**I Don't Understand** if you need clarification, or **Cancel** to close this request."
        ),
        color=WHITE_EMBED_COLOR,
    )
    embed.set_footer(text=f"1HP Productions • Partner Posting • {aff_id}")
    return embed


class SingleFieldModal(discord.ui.Modal):
    def __init__(self, aff_id: str, field_key: str, modal_title: str, label: str, placeholder: str, current_val: str, paragraph: bool = False):
        super().__init__(title=modal_title)
        self.aff_id = aff_id
        self.field_key = field_key
        self.text_input = discord.ui.TextInput(
            label=label,
            placeholder=placeholder,
            default=current_val or None,
            style=discord.TextStyle.paragraph if paragraph else discord.TextStyle.short,
            max_length=3500 if paragraph else 100,
            required=True,
        )
        self.add_item(self.text_input)

    async def on_submit(self, interaction: discord.Interaction):
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(self.aff_id)
        if not aff or aff.get("status") == "canceled":
            await interaction.response.send_message("This affiliation session is no longer active.", ephemeral=True)
            return

        aff[self.field_key] = self.text_input.value.strip()
        affs[self.aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        await interaction.response.edit_message(
            embed=build_affiliate_draft_embed(self.aff_id, aff),
            attachments=[],
            view=AffiliateDraftView(self.aff_id),
        )


class AffiliatePage1View(discord.ui.View):
    def __init__(self, aff_id: str):
        super().__init__(timeout=None)
        self.aff_id = aff_id

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            footer = interaction.message.embeds[0].footer.text or ""
            m = re.search(r"AFF-\d+", footer)
            if m:
                return m.group(0)
        return fallback

    @discord.ui.button(label="Begin Application", style=discord.ButtonStyle.success, emoji="📝", custom_id="1hp_aff_p1_next")
    async def open_draft_builder(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff:
            await interaction.response.send_message("Affiliation session not found.", ephemeral=True)
            return
        if interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
            await interaction.response.send_message("Only the requesting partner can fill out this application.", ephemeral=True)
            return

        aff["status"] = "drafting_info"
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        await interaction.response.edit_message(
            embed=build_affiliate_draft_embed(aff_id, aff),
            attachments=[],
            view=AffiliateDraftView(aff_id),
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="1hp_aff_p1_cancel")
    async def cancel_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        await handle_affiliate_cancel(interaction, aff_id)


class AffiliateDraftView(discord.ui.View):
    def __init__(self, aff_id: str):
        super().__init__(timeout=None)
        self.aff_id = aff_id

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            footer = interaction.message.embeds[0].footer.text or ""
            m = re.search(r"AFF-\d+", footer)
            if m:
                return m.group(0)
        return fallback

    def _check_access(self, interaction: discord.Interaction, aff: dict | None) -> bool:
        return bool(aff and (interaction.user.id == aff["applicant_id"] or can_manage_affiliate(interaction.user)))

    @discord.ui.button(label="Set Owner ID", style=discord.ButtonStyle.secondary, row=0, custom_id="1hp_aff_set_owner")
    async def set_owner(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        aff = load_json(AFFILIATIONS_FILE, {}).get(aff_id)
        if not self._check_access(interaction, aff):
            await interaction.response.send_message("Only the requesting partner can edit this application.", ephemeral=True)
            return
        await interaction.response.send_modal(
            SingleFieldModal(aff_id, "owner_id", "Server Owner's Discord ID", "Server Owner ID", "e.g., 1000891493583695912", aff.get("owner_id", ""))
        )

    @discord.ui.button(label="Set Member Count", style=discord.ButtonStyle.secondary, row=0, custom_id="1hp_aff_set_count")
    async def set_count(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        aff = load_json(AFFILIATIONS_FILE, {}).get(aff_id)
        if not self._check_access(interaction, aff):
            await interaction.response.send_message("Only the requesting partner can edit this application.", ephemeral=True)
            return
        await interaction.response.send_modal(
            SingleFieldModal(aff_id, "member_count", "Server Member Count", "Current Member Count (Must be 100+)", "e.g., 245", aff.get("member_count", ""))
        )

    @discord.ui.button(label="Set Representative", style=discord.ButtonStyle.secondary, row=0, custom_id="1hp_aff_set_rep")
    async def set_rep(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        aff = load_json(AFFILIATIONS_FILE, {}).get(aff_id)
        if not self._check_access(interaction, aff):
            await interaction.response.send_message("Only the requesting partner can edit this application.", ephemeral=True)
            return
        await interaction.response.send_modal(
            SingleFieldModal(aff_id, "rep_raw", "Server Representative", "Representative Username or User ID", "Who represents your server?", aff.get("rep_raw", ""))
        )

    @discord.ui.button(label="Set Advertisement", style=discord.ButtonStyle.primary, row=1, custom_id="1hp_aff_set_ad")
    async def set_ad(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        aff = load_json(AFFILIATIONS_FILE, {}).get(aff_id)
        if not self._check_access(interaction, aff):
            await interaction.response.send_message("Only the requesting partner can edit this application.", ephemeral=True)
            return
        await interaction.response.send_modal(
            SingleFieldModal(aff_id, "ad_text", "Server Advertisement", "Paste Your Full Advertisement & Invite Link", "Paste your advertisement here...", aff.get("ad_text", ""), paragraph=True)
        )

    @discord.ui.button(label="Save & Continue to Images", style=discord.ButtonStyle.success, emoji="➡️", row=1, custom_id="1hp_aff_draft_next")
    async def continue_to_media(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not self._check_access(interaction, aff):
            await interaction.response.send_message("Only the requesting partner can advance this application.", ephemeral=True)
            return

        missing = []
        if not aff.get("owner_id"):
            missing.append("Server Owner ID")
        if not aff.get("member_count"):
            missing.append("Member Count")
        if not aff.get("rep_raw"):
            missing.append("Server Representative")
        if not aff.get("ad_text"):
            missing.append("Advertisement")

        if missing:
            await interaction.response.send_message(
                f"Please fill in the remaining field(s) first: **{', '.join(missing)}** *(your saved entries will remain intact)*.",
                ephemeral=True,
            )
            return

        aff["status"] = "awaiting_media"
        aff["awaiting_upload"] = False
        aff["media_message_id"] = interaction.message.id
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        await interaction.response.edit_message(
            embed=build_media_page_embed(aff_id, aff),
            view=AffiliateMediaView(aff_id),
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="✖️", row=1, custom_id="1hp_aff_draft_cancel")
    async def cancel_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        await handle_affiliate_cancel(interaction, aff_id)


class AffiliateMediaView(discord.ui.View):
    def __init__(self, aff_id: str):
        super().__init__(timeout=None)
        self.aff_id = aff_id

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            footer = interaction.message.embeds[0].footer.text or ""
            m = re.search(r"AFF-\d+", footer)
            if m:
                return m.group(0)
        return fallback

    @discord.ui.button(label="Upload Banner / Thumbnail", style=discord.ButtonStyle.primary, emoji="📤", custom_id="1hp_aff_p2_upload")
    async def enable_upload_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff:
            await interaction.response.send_message("Affiliation session not found.", ephemeral=True)
            return
        if interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
            await interaction.response.send_message("Only the requesting partner can upload images.", ephemeral=True)
            return

        aff["awaiting_upload"] = True
        aff["media_message_id"] = interaction.message.id
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        await interaction.response.edit_message(
            embed=build_media_page_embed(aff_id, aff),
            view=AffiliateMediaView(aff_id),
        )

    @discord.ui.button(label="Continue to Our Ad", style=discord.ButtonStyle.success, emoji="➡️", custom_id="1hp_aff_p2_skip")
    async def skip_media_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff:
            await interaction.response.send_message("Affiliation session not found.", ephemeral=True)
            return
        if interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
            await interaction.response.send_message("Only the requesting partner can advance this application.", ephemeral=True)
            return

        aff["status"] = "reading_our_ad"
        aff["awaiting_upload"] = False
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)
        await interaction.response.edit_message(
            embed=build_our_ad_page_embed(aff_id),
            view=AffiliateOurAdView(aff_id),
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="1hp_aff_p2_cancel")
    async def cancel_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        await handle_affiliate_cancel(interaction, aff_id)


class AffiliateOurAdView(discord.ui.View):
    def __init__(self, aff_id: str):
        super().__init__(timeout=None)
        self.aff_id = aff_id

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            footer = interaction.message.embeds[0].footer.text or ""
            m = re.search(r"AFF-\d+", footer)
            if m:
                return m.group(0)
        return fallback

    @discord.ui.button(label="I Understand", style=discord.ButtonStyle.success, emoji="✅", custom_id="1hp_aff_p3_understand")
    async def understand_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff:
            await interaction.response.send_message("Affiliation session not found.", ephemeral=True)
            return
        if interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
            await interaction.response.send_message("Only the requesting partner can confirm this step.", ephemeral=True)
            return

        aff["status"] = "awaiting_partner_post"
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        confirm_embed = discord.Embed(
            title="📌 Final Confirmation — Post Our Advertisement",
            description=(
                "Please press **Confirm** below **once you have posted our advertisement inside your server**.\n\n"
                "*Once confirmed, our Administration Team will verify your post and publish your advertisement in our affiliations channel.*"
            ),
            color=WHITE_EMBED_COLOR,
        )
        confirm_embed.set_footer(text=f"1HP Productions • Awaiting Confirmation • {aff_id}")
        await interaction.response.edit_message(
            embed=confirm_embed,
            view=AffiliateConfirmPostedView(aff_id),
        )

    @discord.ui.button(label="I Don't Understand", style=discord.ButtonStyle.secondary, emoji="❓", custom_id="1hp_aff_p3_confused")
    async def confused_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            "**How Affiliation Posting Works:**\n"
            "1. Copy the advertisement text inside the box above.\n"
            "2. Paste and send it in your own Discord server's **#partnerships** or **#affiliations** channel.\n"
            "3. Come back here, click **I Understand**, and then click **Confirm** so our Admin Team can verify it and post your ad in our server!",
            ephemeral=True,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="1hp_aff_p3_cancel")
    async def cancel_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        await handle_affiliate_cancel(interaction, aff_id)


class AffiliateConfirmPostedView(discord.ui.View):
    def __init__(self, aff_id: str):
        super().__init__(timeout=None)
        self.aff_id = aff_id

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            footer = interaction.message.embeds[0].footer.text or ""
            m = re.search(r"AFF-\d+", footer)
            if m:
                return m.group(0)
        return fallback

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.success, emoji="☑️", custom_id="1hp_aff_p4_confirm")
    async def confirm_posted_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff:
            await interaction.response.send_message("Affiliation session not found.", ephemeral=True)
            return
        if interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
            await interaction.response.send_message("Only the requesting partner can confirm posting.", ephemeral=True)
            return

        aff["status"] = "pending_admin_review"
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        admin_role = interaction.guild.get_role(ADMIN_ROLE_ID)
        review_embed = discord.Embed(
            title="🛡️ Admin Review — Affiliation Ready for Verification",
            description=(
                f"**Applicant:** <@{aff['applicant_id']}> (`{aff['applicant_name']}`)\n"
                f"**Server Owner ID:** `{aff['owner_id']}`\n"
                f"**Member Count:** `{aff['member_count']}`\n"
                f"**Server Representative:** `{aff['rep_raw']}`\n"
                f"**Reference ID:** `{aff_id}`\n\n"
                f"**Submitted Advertisement:**\n```{aff['ad_text'][:1800]}```\n"
                "*Administrators: Verify that our advertisement is posted in their server and that all requirements are met before approving or denying below.*"
            ),
            color=WHITE_EMBED_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        if aff.get("banner_url"):
            review_embed.set_image(url=aff["banner_url"])
        if aff.get("thumbnail_url"):
            review_embed.set_thumbnail(url=aff["thumbnail_url"])

        await interaction.response.edit_message(
            content=f"{admin_role.mention if admin_role else ''} — Partner has confirmed posting our advertisement!",
            embed=review_embed,
            view=AffiliateAdminReviewView(aff_id),
            allowed_mentions=discord.AllowedMentions(roles=True),
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="1hp_aff_p4_cancel")
    async def cancel_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        await handle_affiliate_cancel(interaction, aff_id)


class AffiliateAdminReviewView(discord.ui.View):
    def __init__(self, aff_id: str, disabled: bool = False):
        super().__init__(timeout=None)
        self.aff_id = aff_id
        for child in self.children:
            child.disabled = disabled

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            desc = interaction.message.embeds[0].description or ""
            m = re.search(r"AFF-\d+", desc)
            if m:
                return m.group(0)
        return fallback

    @discord.ui.button(label="Approve & Post Affiliation", style=discord.ButtonStyle.success, emoji="✅", custom_id="1hp_aff_admin_approve")
    async def approve_aff(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can approve or deny affiliations.", ephemeral=True)
            return

        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff or aff.get("status") != "pending_admin_review":
            await interaction.response.send_message("This affiliation has already been processed.", ephemeral=True)
            return

        await interaction.response.defer()

        color_source_url = aff.get("banner_url") or aff.get("thumbnail_url")
        matched_color = await extract_dominant_color(color_source_url, fallback=WHITE_EMBED_COLOR)

        rep_raw = aff.get("rep_raw", "").strip()
        rep_display = rep_raw
        digits_only = re.sub(r"\D", "", rep_raw)
        if len(digits_only) >= 17:
            rep_display = f"<@{digits_only}>"
        elif not rep_raw:
            rep_display = f"<@{aff['applicant_id']}>"

        partner_embed = discord.Embed(
            description=f"{aff['ad_text']}\n\n**Server Representative:** {rep_display}",
            color=matched_color,
        )
        if aff.get("banner_url"):
            partner_embed.set_image(url=aff["banner_url"])
        if aff.get("thumbnail_url"):
            partner_embed.set_thumbnail(url=aff["thumbnail_url"])

        aff_channel = interaction.guild.get_channel(AFFILIATIONS_POST_CHANNEL_ID)
        if aff_channel:
            await aff_channel.send(embed=partner_embed)

        aff["status"] = "approved"
        aff["approved_by"] = interaction.user.id
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="🤝 Affiliation Log — Approved & Posted",
                description=(
                    f"**Applicant:** <@{aff['applicant_id']}> (`{aff['applicant_name']}`)\n"
                    f"**Server Owner ID:** `{aff['owner_id']}` • **Members:** `{aff['member_count']}`\n"
                    f"**Representative:** {rep_display}\n"
                    f"**Reference ID:** `{aff_id}`\n"
                    f"**Approved By:** {interaction.user.mention}"
                ),
                color=matched_color,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        admin_embed = interaction.message.embeds[0]
        admin_embed.add_field(
            name="Administrative Decision",
            value=f"✅ **APPROVED & POSTED** in <#{AFFILIATIONS_POST_CHANNEL_ID}> by {interaction.user.mention}",
            inline=False,
        )
        await interaction.message.edit(
            content="",
            embed=admin_embed,
            view=AffiliateAdminReviewView(aff_id, disabled=True),
        )

        notify_embed = discord.Embed(
            title="🤝 Affiliation Published — 1HP Productions",
            description=(
                f"<@{aff['applicant_id']}>, your affiliation has been verified by our Administration Team and your "
                f"advertisement is now live in <#{AFFILIATIONS_POST_CHANNEL_ID}>!\n\n"
                "Click **OK** below to complete this affiliation session."
            ),
            color=WHITE_EMBED_COLOR,
        )
        notify_embed.set_footer(text=f"1HP Productions • Completed • {aff_id}")
        await interaction.channel.send(
            content=f"<@{aff['applicant_id']}>",
            embed=notify_embed,
            view=AffiliateCompleteAckView(aff_id),
        )

    @discord.ui.button(label="Deny Affiliation", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="1hp_aff_admin_deny")
    async def deny_aff(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can approve or deny affiliations.", ephemeral=True)
            return

        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if not aff or aff.get("status") != "pending_admin_review":
            await interaction.response.send_message("This affiliation has already been processed.", ephemeral=True)
            return

        aff["status"] = "denied"
        aff["reviewed_by"] = interaction.user.id
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="🤝 Affiliation Log — Denied",
                description=(
                    f"**Applicant:** <@{aff['applicant_id']}> (`{aff['applicant_name']}`)\n"
                    f"**Server Owner ID:** `{aff['owner_id']}` • **Members:** `{aff['member_count']}`\n"
                    f"**Reference ID:** `{aff_id}`\n"
                    f"**Denied By:** {interaction.user.mention}"
                ),
                color=GREY_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        admin_embed = interaction.message.embeds[0]
        admin_embed.add_field(
            name="Administrative Decision",
            value=f"❌ **DENIED** by {interaction.user.mention}",
            inline=False,
        )
        await interaction.response.edit_message(
            content="",
            embed=admin_embed,
            view=AffiliateAdminReviewView(aff_id, disabled=True),
        )

        deny_embed = discord.Embed(
            title="1HP Productions — Affiliation Request Denied",
            description=(
                f"<@{aff['applicant_id']}>, after reviewing your submission, **1HP Productions Administration** has "
                "declined this affiliation request as it does not meet our current partnership standards or requirements. "
                "Thank you for your interest in partnering with us."
            ),
            color=WHITE_EMBED_COLOR,
        )
        banner_file = get_affiliation_banner_file()
        if banner_file:
            deny_embed.set_image(url="attachment://affiliation_banner.jpg")
            await interaction.channel.send(content=f"<@{aff['applicant_id']}>", embed=deny_embed, file=banner_file)
        else:
            await interaction.channel.send(content=f"<@{aff['applicant_id']}>", embed=deny_embed)


class AffiliateCompleteAckView(discord.ui.View):
    def __init__(self, aff_id: str):
        super().__init__(timeout=None)
        self.aff_id = aff_id

    @staticmethod
    def _extract_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            footer = interaction.message.embeds[0].footer.text or ""
            m = re.search(r"AFF-\d+", footer)
            if m:
                return m.group(0)
        return fallback

    @discord.ui.button(label="OK", style=discord.ButtonStyle.success, emoji="👍", custom_id="1hp_aff_final_ok")
    async def ack_ok_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        aff_id = self._extract_id(interaction, self.aff_id)
        affs = load_json(AFFILIATIONS_FILE, {})
        aff = affs.get(aff_id)
        if aff and interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
            await interaction.response.send_message("Only the partner representative can acknowledge this notice.", ephemeral=True)
            return

        closing_embed = discord.Embed(
            title="🤝 Thank You for Partnering With 1HP Productions",
            description=(
                "Thank you for choosing to affiliate with **1HP Productions** — we genuinely appreciate your business and the trust you have placed in our community. "
                "Strong partnerships are built on mutual support, and we are proud to welcome your server alongside our growing network. "
                "Should your community ever need graphic design work, collaborative events, or future promotional opportunities, our team is always ready to assist. "
                "We wish your server continued growth and success, and we look forward to working together again in the future."
            ),
            color=WHITE_EMBED_COLOR,
        )
        button.disabled = True
        await interaction.response.edit_message(content="", embed=closing_embed, view=self)


async def handle_affiliate_cancel(interaction: discord.Interaction, aff_id: str):
    affs = load_json(AFFILIATIONS_FILE, {})
    aff = affs.get(aff_id)
    if aff and interaction.user.id != aff["applicant_id"] and not can_manage_affiliate(interaction.user):
        await interaction.response.send_message("Only the requesting partner or staff can cancel this session.", ephemeral=True)
        return

    if aff:
        aff["status"] = "canceled"
        affs[aff_id] = aff
        save_json(AFFILIATIONS_FILE, affs)
        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="🤝 Affiliation Log — Canceled",
                description=(
                    f"**Applicant:** <@{aff['applicant_id']}> (`{aff['applicant_name']}`)\n"
                    f"**Reference ID:** `{aff_id}`\n"
                    f"**Canceled By:** {interaction.user.mention}"
                ),
                color=GREY_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

    cancel_embed = discord.Embed(
        title="✖️ Affiliation Request Canceled",
        description="This affiliation session has been canceled. If you wish to apply again later, please notify a Support or Administration member.",
        color=GREY_EMBED_COLOR,
    )
    await interaction.response.edit_message(content="", embed=cancel_embed, attachments=[], view=None)


# ==========================================
# PERSISTENT VIEWS (LOA, RETIREMENT, SUPPLY DROP)
# ==========================================
class RetireApprovalView(discord.ui.View):
    def __init__(self, req_id: str, disabled: bool = False):
        super().__init__(timeout=None)
        self.req_id = req_id
        for child in self.children:
            child.disabled = disabled

    @staticmethod
    def _extract_req_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            desc = interaction.message.embeds[0].description or ""
            match = re.search(r"RET-\d+", desc)
            if match:
                return match.group(0)
        return fallback

    @discord.ui.button(
        label="Accept Retirement",
        style=discord.ButtonStyle.success,
        emoji="✅",
        custom_id="1hp_retire_accept",
    )
    async def accept_retire(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can accept or deny retirements.", ephemeral=True)
            return

        req_id = self._extract_req_id(interaction, self.req_id)
        reqs = load_json(RETIRES_FILE, {})
        req = reqs.get(req_id)
        if not req or req.get("status") != "pending":
            await interaction.response.send_message("This retirement request has already been processed.", ephemeral=True)
            return

        req["status"] = "accepted"
        req["reviewed_by"] = interaction.user.id
        reqs[req_id] = req
        save_json(RETIRES_FILE, reqs)

        target = interaction.guild.get_member(req["user_id"])
        if target:
            try:
                await target.send(
                    embed=discord.Embed(
                        title="📋 1HP Productions — Retirement Approved",
                        description=(
                            f"Your staff retirement request (`{req_id}`) has been **accepted** by {interaction.user.mention}.\n"
                            "Administration will now process your staff role removal. Thank you for your service to **1HP Productions**."
                        ),
                        color=GREY_EMBED_COLOR,
                    )
                )
            except discord.Forbidden:
                pass

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="📄 Staff Log — Retirement Accepted",
                description=(
                    f"**Staff Member:** <@{req['user_id']}> (`{req['username']}`)\n"
                    f"**Request ID:** `{req_id}`\n"
                    f"**Accepted By:** {interaction.user.mention}\n"
                    f"**Original Reason:**\n```{req['reasoning']}```"
                ),
                color=GREY_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        embed = interaction.message.embeds[0]
        embed.add_field(
            name="Administrative Decision",
            value=f"✅ **ACCEPTED** by {interaction.user.mention} *(Admin Team may now remove staff roles)*",
            inline=False,
        )
        await interaction.response.edit_message(embed=embed, view=RetireApprovalView(req_id, disabled=True))

    @discord.ui.button(
        label="Deny Retirement",
        style=discord.ButtonStyle.danger,
        emoji="✖️",
        custom_id="1hp_retire_deny",
    )
    async def deny_retire(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can accept or deny retirements.", ephemeral=True)
            return

        req_id = self._extract_req_id(interaction, self.req_id)
        reqs = load_json(RETIRES_FILE, {})
        req = reqs.get(req_id)
        if not req or req.get("status") != "pending":
            await interaction.response.send_message("This retirement request has already been processed.", ephemeral=True)
            return

        req["status"] = "denied"
        req["reviewed_by"] = interaction.user.id
        reqs[req_id] = req
        save_json(RETIRES_FILE, reqs)

        target = interaction.guild.get_member(req["user_id"])
        if target:
            try:
                await target.send(
                    embed=discord.Embed(
                        title="📋 1HP Productions — Retirement Request Denied",
                        description=f"Your staff retirement request (`{req_id}`) was **denied** by {interaction.user.mention}. Please reach out to Administration for details.",
                        color=GREY_EMBED_COLOR,
                    )
                )
            except discord.Forbidden:
                pass

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="📄 Staff Log — Retirement Denied",
                description=(
                    f"**Staff Member:** <@{req['user_id']}> (`{req['username']}`)\n"
                    f"**Request ID:** `{req_id}`\n"
                    f"**Denied By:** {interaction.user.mention}"
                ),
                color=GREY_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        embed = interaction.message.embeds[0]
        embed.add_field(
            name="Administrative Decision",
            value=f"❌ **DENIED** by {interaction.user.mention}",
            inline=False,
        )
        await interaction.response.edit_message(embed=embed, view=RetireApprovalView(req_id, disabled=True))


class LOAApprovalView(discord.ui.View):
    def __init__(self, loa_id: str, disabled: bool = False):
        super().__init__(timeout=None)
        self.loa_id = loa_id
        for child in self.children:
            child.disabled = disabled

    @staticmethod
    def _extract_loa_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            desc = interaction.message.embeds[0].description or ""
            match = re.search(r"LOA-\d+", desc)
            if match:
                return match.group(0)
        return fallback

    @discord.ui.button(
        label="Approve LOA",
        style=discord.ButtonStyle.success,
        emoji="✅",
        custom_id="1hp_loa_approve",
    )
    async def approve_loa(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can approve or deny LOA requests.", ephemeral=True)
            return

        loa_id = self._extract_loa_id(interaction, self.loa_id)
        loas = load_json(LOAS_FILE, {})
        loa = loas.get(loa_id)
        if not loa or loa.get("status") != "pending":
            await interaction.response.send_message("This LOA request has already been processed.", ephemeral=True)
            return

        now_ts = int(datetime.now(timezone.utc).timestamp())
        loa["status"] = "approved"
        loa["reviewed_by"] = interaction.user.id

        target = interaction.guild.get_member(loa["user_id"])
        loa_role = interaction.guild.get_role(LOA_ACTIVE_ROLE_ID)
        if target and loa_role and now_ts >= loa["start_ts"] and now_ts < loa["end_ts"]:
            try:
                await target.add_roles(loa_role, reason=f"1HP Approved LOA ({loa_id})")
                loa["role_applied"] = True
            except (discord.Forbidden, discord.HTTPException):
                pass

        loas[loa_id] = loa
        save_json(LOAS_FILE, loas)

        if target:
            try:
                await target.send(
                    embed=discord.Embed(
                        title="📅 1HP Productions — LOA Approved",
                        description=(
                            f"Your Leave of Absence (`{loa_id}`) from **{loa['start_str']}** to **{loa['end_str']}** "
                            f"(`{loa['days']} days`) has been **approved** by {interaction.user.mention}.\n"
                            "Your LOA role will automatically apply on your start date and be removed when your LOA ends."
                        ),
                        color=WHITE_EMBED_COLOR,
                    ),
                    view=LOAEarlyCancelView(loa_id),
                )
            except discord.Forbidden:
                pass

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="📅 Staff Log — LOA Approved",
                description=(
                    f"**Staff Member:** <@{loa['user_id']}> (`{loa['username']}`)\n"
                    f"**LOA ID:** `{loa_id}`\n"
                    f"**Dates:** `{loa['start_str']}` → `{loa['end_str']}` (`{loa['days']} Days`)\n"
                    f"**Approved By:** {interaction.user.mention}"
                ),
                color=WHITE_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        embed = interaction.message.embeds[0]
        embed.add_field(
            name="Administrative Decision",
            value=f"✅ **APPROVED** by {interaction.user.mention}",
            inline=False,
        )
        await interaction.response.edit_message(embed=embed, view=LOAApprovalView(loa_id, disabled=True))

    @discord.ui.button(
        label="Deny LOA",
        style=discord.ButtonStyle.danger,
        emoji="✖️",
        custom_id="1hp_loa_deny",
    )
    async def deny_loa(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can approve or deny LOA requests.", ephemeral=True)
            return

        loa_id = self._extract_loa_id(interaction, self.loa_id)
        loas = load_json(LOAS_FILE, {})
        loa = loas.get(loa_id)
        if not loa or loa.get("status") != "pending":
            await interaction.response.send_message("This LOA request has already been processed.", ephemeral=True)
            return

        loa["status"] = "denied"
        loa["reviewed_by"] = interaction.user.id
        loas[loa_id] = loa
        save_json(LOAS_FILE, loas)

        target = interaction.guild.get_member(loa["user_id"])
        if target:
            try:
                await target.send(
                    embed=discord.Embed(
                        title="📅 1HP Productions — LOA Denied",
                        description=f"Your Leave of Absence request (`{loa_id}`) was **denied** by {interaction.user.mention}.",
                        color=WHITE_EMBED_COLOR,
                    )
                )
            except discord.Forbidden:
                pass

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="📅 Staff Log — LOA Denied",
                description=(
                    f"**Staff Member:** <@{loa['user_id']}> (`{loa['username']}`)\n"
                    f"**LOA ID:** `{loa_id}`\n"
                    f"**Denied By:** {interaction.user.mention}"
                ),
                color=WHITE_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        embed = interaction.message.embeds[0]
        embed.add_field(
            name="Administrative Decision",
            value=f"❌ **DENIED** by {interaction.user.mention}",
            inline=False,
        )
        await interaction.response.edit_message(embed=embed, view=LOAApprovalView(loa_id, disabled=True))


class LOAEarlyCancelView(discord.ui.View):
    def __init__(self, loa_id: str):
        super().__init__(timeout=None)
        self.loa_id = loa_id

    @staticmethod
    def _extract_loa_id(interaction: discord.Interaction, fallback: str) -> str:
        if interaction.message and interaction.message.embeds:
            desc = interaction.message.embeds[0].description or ""
            match = re.search(r"LOA-\d+", desc)
            if match:
                return match.group(0)
        return fallback

    @discord.ui.button(
        label="Cancel LOA Early",
        style=discord.ButtonStyle.secondary,
        emoji="🛑",
        custom_id="1hp_loa_cancel_early",
    )
    async def cancel_early(self, interaction: discord.Interaction, button: discord.ui.Button):
        loa_id = self._extract_loa_id(interaction, self.loa_id)
        loas = load_json(LOAS_FILE, {})
        loa = loas.get(loa_id)
        if not loa or loa.get("user_id") != interaction.user.id:
            await interaction.response.send_message("You cannot modify this LOA.", ephemeral=True)
            return
        if loa.get("status") in ("ended", "canceled", "denied"):
            await interaction.response.send_message("This LOA is no longer active or pending.", ephemeral=True)
            return

        loa["status"] = "canceled"
        loa["role_applied"] = False
        loas[loa_id] = loa
        save_json(LOAS_FILE, loas)

        guild = interaction.client.get_guild(GUILD_ID)
        if guild:
            member = guild.get_member(interaction.user.id)
            loa_role = guild.get_role(LOA_ACTIVE_ROLE_ID)
            if member and loa_role and loa_role in member.roles:
                try:
                    await member.remove_roles(loa_role, reason="Staff member canceled LOA early")
                except (discord.Forbidden, discord.HTTPException):
                    pass

            cancel_embed = discord.Embed(
                title="📅 Staff Log — LOA Canceled Early",
                description=(
                    f"**Staff Member:** <@{interaction.user.id}> (`{loa['username']}`)\n"
                    f"**LOA ID:** `{loa_id}`\n"
                    "**Status:** Returned to active duty early."
                ),
                color=WHITE_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            )
            staff_chan = guild.get_channel(STAFF_REQUEST_CHANNEL_ID)
            if staff_chan:
                await staff_chan.send(embed=cancel_embed)
            await log_staff_audit(guild, cancel_embed)

        button.disabled = True
        await interaction.response.edit_message(
            content="✅ Your LOA has been **canceled early** and your LOA role (if active) has been removed.",
            view=self,
        )


class SupplyDropView(discord.ui.View):
    def __init__(self, reward_amount: int):
        super().__init__(timeout=300)
        self.reward_amount = reward_amount
        self.claimed = False

    @discord.ui.button(label="Claim Supply Crate", style=discord.ButtonStyle.success, emoji="📦")
    async def claim_drop(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.claimed:
            await interaction.response.send_message("Someone already grabbed this Supply Drop!", ephemeral=True)
            return

        self.claimed = True
        button.disabled = True
        button.label = f"Claimed by {interaction.user.display_name}"

        eco, u = get_eco_record(interaction.user.id)
        u["cash"] += self.reward_amount
        save_json(ECONOMY_FILE, eco)

        embed = interaction.message.embeds[0]
        embed.description = (
            f"🎉 {interaction.user.mention} secured the **1HP Supply Drop** and claimed "
            f"💰 **`${self.reward_amount:,}`** in cash!"
        )
        await interaction.response.edit_message(embed=embed, view=self)


# ==========================================
# PART TWO COG
# ==========================================
class PartTwoCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.chat_activity_log: list[tuple[float, int]] = []
        self.last_supply_drop_ts: float = 0.0
        self.loa_scheduler_loop.start()

    def cog_unload(self):
        self.loa_scheduler_loop.cancel()

    # ------------------------------------------
    # AUTOMATED SERVER BOOSTER THANK-YOU LISTENER
    # ------------------------------------------
    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        if after.guild.id != GUILD_ID:
            return
        if before.premium_since is None and after.premium_since is not None:
            booster_chan = after.guild.get_channel(BOOSTER_CHANNEL_ID)
            if booster_chan:
                boost_embed = discord.Embed(
                    title="💎 New Server Boost — 1HP Productions",
                    description=(
                        f"Thank you {after.mention} for boosting **1HP Productions**! "
                        "We truly appreciate your support in keeping our community thriving."
                    ),
                    color=BRAND_COLOR,
                    timestamp=datetime.now(timezone.utc),
                )
                boost_embed.set_thumbnail(url=after.display_avatar.url)
                try:
                    await booster_chan.send(content=after.mention, embed=boost_embed)
                except (discord.Forbidden, discord.HTTPException):
                    pass

            await log_staff_audit(
                after.guild,
                discord.Embed(
                    title="💎 Booster Log — New Server Boost",
                    description=f"**Member:** {after.mention} (`{after}` | `{after.id}`)",
                    color=BRAND_COLOR,
                    timestamp=datetime.now(timezone.utc),
                ),
            )

    # ------------------------------------------
    # AUTOMATED AFFILIATION WORKFLOW COMMAND (/affiliate)
    # ------------------------------------------
    @app_commands.command(
        name="affiliate",
        description="Start the automated 1HP Productions affiliation process for a partner (Support & Admin only).",
    )
    @app_commands.describe(applicant="The member requesting an affiliation in this ticket/channel")
    async def start_affiliate(self, interaction: discord.Interaction, applicant: discord.Member):
        if not can_manage_affiliate(interaction.user):
            await interaction.response.send_message(
                "🚫 Only **Support** and **Administration** members can start an affiliation process.",
                ephemeral=True,
            )
            return

        if applicant.bot:
            await interaction.response.send_message("You cannot start an affiliation with a bot.", ephemeral=True)
            return

        aff_id = f"AFF-{int(datetime.now(timezone.utc).timestamp())}"
        affs = load_json(AFFILIATIONS_FILE, {})
        affs[aff_id] = {
            "applicant_id": applicant.id,
            "applicant_name": str(applicant),
            "started_by": interaction.user.id,
            "channel_id": interaction.channel.id,
            "owner_id": "",
            "member_count": "",
            "rep_raw": "",
            "ad_text": "",
            "banner_url": "",
            "thumbnail_url": "",
            "awaiting_upload": False,
            "media_message_id": None,
            "status": "page1_requirements",
        }
        save_json(AFFILIATIONS_FILE, affs)

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="🤝 Affiliation Log — Session Started",
                description=(
                    f"**Applicant:** {applicant.mention} (`{applicant}` | `{applicant.id}`)\n"
                    f"**Started By:** {interaction.user.mention}\n"
                    f"**Channel:** {interaction.channel.mention}\n"
                    f"**Reference ID:** `{aff_id}`"
                ),
                color=WHITE_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        req_embed = discord.Embed(
            title="🤝 Welcome to 1HP Productions Affiliation Support",
            description=(
                f"Welcome {applicant.mention}! Thank you for your interest in partnering with **1HP Productions**. "
                "To ensure high standards across our network, please carefully review our partnership requirements below before proceeding:\n\n"
                "• **Must have over 100+ real members** in your Discord server.\n"
                "• **Must be a clean, well-moderated, and active Discord server** with consistent community engagement.\n"
                "• **Must strictly be an ER:LC Community, a Design Server Community, or a Roblox-Based Community server** — we will **not** partner with any server outside of these categories.\n"
                "• **Must provide the Server Owner's Discord ID along with your current Member Count** during submission.\n\n"
                "If your server meets all requirements above, click **Begin Application** below to fill out your server details."
            ),
            color=WHITE_EMBED_COLOR,
        )
        req_embed.set_footer(text=f"1HP Productions • Official Affiliation Process • {aff_id}")

        banner_file = get_affiliation_banner_file()
        if banner_file:
            req_embed.set_image(url="attachment://affiliation_banner.jpg")
            await interaction.response.send_message(
                content=applicant.mention,
                embed=req_embed,
                file=banner_file,
                view=AffiliatePage1View(aff_id),
            )
        else:
            await interaction.response.send_message(
                content=applicant.mention,
                embed=req_embed,
                view=AffiliatePage1View(aff_id),
            )

    # ------------------------------------------
    # HELPER: 20-POINT SYSTEM & AUTO-PERM-BAN
    # ------------------------------------------
    async def apply_points(
        self,
        guild: discord.Guild,
        target: discord.Member | discord.User,
        delta: int,
        reason: str,
        moderator: discord.Member | discord.User | None = None,
    ) -> tuple[int, bool]:
        pts_data = load_json(POINTS_FILE, {})
        uid = str(target.id)
        current = pts_data.get(uid, 0)
        new_total = max(0, current + delta)
        pts_data[uid] = new_total
        save_json(POINTS_FILE, pts_data)

        banned = False
        action_word = f"+{delta}" if delta >= 0 else f"{delta}"

        try:
            dm_embed = discord.Embed(
                title="⚠️ 1HP Productions — Point Standing Update",
                description=(
                    f"**Change:** `{action_word}` point(s)\n"
                    f"**Reason:** {reason}\n"
                    f"**Your Current Total:** **`{new_total} / 20` Points**\n\n"
                    "*Reaching **20 points** results in an automatic permanent ban from 1HP Productions.*"
                ),
                color=0xE74C3C if new_total >= 15 else BRAND_COLOR,
                timestamp=datetime.now(timezone.utc),
            )
            await target.send(embed=dm_embed)
        except discord.Forbidden:
            pass

        if new_total >= 20:
            try:
                await guild.ban(
                    target,
                    reason=f"1HP Point Threshold Reached ({new_total}/20 Points) — {reason}",
                    delete_message_days=0,
                )
                banned = True
            except (discord.Forbidden, discord.HTTPException):
                pass

        log_embed = discord.Embed(
            title="📊 Infraction Points Updated",
            description=(
                f"**Member:** {target.mention} (`{target.id}`)\n"
                f"**Adjustment:** `{action_word}` pt(s) → **New Total: `{new_total} / 20`**\n"
                f"**Reason:** {reason}\n"
                f"**Updated By:** {moderator.mention if moderator else 'System Auto-Escalation'}"
                + ("\n\n🔨 **20-POINT LIMIT REACHED — AUTOMATICALLY PERMANENTLY BANNED.**" if banned else "")
            ),
            color=0xE74C3C if banned else BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        await log_dual_mod(guild, log_embed)

        return new_total, banned

    # ------------------------------------------
    # 1. PVP BOUNTY SYSTEM (LEVEL 10+, MAX $50,000, PLAYERS OR CREWS)
    # ------------------------------------------
    bounty_group = app_commands.Group(
        name="bounty",
        description="Place or view Most Wanted Dollar bounties (Level 10+, max $50,000).",
    )

    @bounty_group.command(name="place", description="Place a cash bounty on a player or Syndicate Crew (Level 10+, max $50,000).")
    @app_commands.describe(
        amount="Dollar bounty amount ($1,000 to $50,000)",
        target_player="Individual player to place a bounty on",
        target_crew="Exact name of a Syndicate Crew to place a bounty on",
    )
    async def bounty_place(
        self,
        interaction: discord.Interaction,
        amount: int,
        target_player: discord.Member | None = None,
        target_crew: str | None = None,
    ):
        eco, u = get_eco_record(interaction.user.id)
        if u.get("level", 1) < 10:
            await interaction.response.send_message(
                f"🚫 You must be at least **Level 10** to place bounties (Your Level: `{u.get('level', 1)}`).",
                ephemeral=True,
            )
            return

        if amount < 1000 or amount > 50000:
            await interaction.response.send_message(
                "🚫 Bounties must be between 💰 **`$1,000`** and **`$50,000`**.",
                ephemeral=True,
            )
            return

        if (target_player is None and target_crew is None) or (target_player is not None and target_crew is not None):
            await interaction.response.send_message(
                "Choose **either** `target_player` **or** `target_crew` (not both).",
                ephemeral=True,
            )
            return

        if u["cash"] < amount:
            await interaction.response.send_message(
                f"You need 💰 `${amount:,}` in **cash** to fund this bounty (Current Cash: 💰 `${u['cash']:,}`).",
                ephemeral=True,
            )
            return

        bounties = load_json(BOUNTIES_FILE, {"players": {}, "crews": {}})

        if target_player:
            if target_player.bot or target_player.id == interaction.user.id:
                await interaction.response.send_message("You cannot place a bounty on yourself or a bot.", ephemeral=True)
                return

            pid = str(target_player.id)
            existing_total = bounties["players"].get(pid, {}).get("amount", 0)
            if existing_total + amount > 50000:
                await interaction.response.send_message(
                    f"🚫 {target_player.mention} already has a 💰 `${existing_total:,}` bounty. Max active bounty per target is **`$50,000`**.",
                    ephemeral=True,
                )
                return

            u["cash"] -= amount
            save_json(ECONOMY_FILE, eco)

            bounties["players"][pid] = {
                "target_name": str(target_player),
                "amount": existing_total + amount,
                "placed_by": interaction.user.id,
            }
            save_json(BOUNTIES_FILE, bounties)

            embed = discord.Embed(
                title="🎯 Most Wanted — Player Bounty Posted",
                description=(
                    f"**Target:** {target_player.mention}\n"
                    f"**Active Bounty Pool:** 💰 **`${existing_total + amount:,}`**\n"
                    f"**Posted By:** {interaction.user.mention}\n\n"
                    "*Defeat this target in a Beast Battle or successfully `/rob` them to claim the payout!*"
                ),
                color=0xE74C3C,
            )
            await interaction.response.send_message(embed=embed)

        else:
            crews = load_json(CREWS_FILE, {})
            matched_key = next(
                (k for k, v in crews.items() if v["name"].lower() == target_crew.strip().lower()),
                None,
            )
            if not matched_key:
                await interaction.response.send_message(f"No Syndicate Crew found named `{target_crew}`.", ephemeral=True)
                return

            c_data = crews[matched_key]
            if interaction.user.id in c_data.get("members", []):
                await interaction.response.send_message("You cannot place a bounty on your own Syndicate Crew!", ephemeral=True)
                return

            existing_total = bounties["crews"].get(matched_key, {}).get("amount", 0)
            if existing_total + amount > 50000:
                await interaction.response.send_message(
                    f"🚫 **{c_data['name']}** already has a 💰 `${existing_total:,}` bounty. Max active bounty per crew is **`$50,000`**.",
                    ephemeral=True,
                )
                return

            u["cash"] -= amount
            save_json(ECONOMY_FILE, eco)

            bounties["crews"][matched_key] = {
                "crew_name": c_data["name"],
                "amount": existing_total + amount,
                "placed_by": interaction.user.id,
            }
            save_json(BOUNTIES_FILE, bounties)

            embed = discord.Embed(
                title="🎯 Most Wanted — Syndicate Crew Bounty Posted",
                description=(
                    f"**Target Crew:** **{c_data['name']}**\n"
                    f"**Active Bounty Pool:** 💰 **`${existing_total + amount:,}`**\n"
                    f"**Posted By:** {interaction.user.mention}\n\n"
                    "*Defeat or rob any member of this crew to claim the crew bounty!*"
                ),
                color=0xE74C3C,
            )
            await interaction.response.send_message(embed=embed)

    @bounty_group.command(name="board", description="View all active player and Syndicate Crew bounties.")
    async def bounty_board(self, interaction: discord.Interaction):
        bounties = load_json(BOUNTIES_FILE, {"players": {}, "crews": {}})
        p_lines = [
            f"• <@{pid}> — 💰 **`${info['amount']:,}`**"
            for pid, info in bounties.get("players", {}).items()
            if info.get("amount", 0) > 0
        ]
        c_lines = [
            f"• **{info['crew_name']}** *(Crew)* — 💰 **`${info['amount']:,}`**"
            for cid, info in bounties.get("crews", {}).items()
            if info.get("amount", 0) > 0
        ]

        if not p_lines and not c_lines:
            await interaction.response.send_message("🎯 There are currently no active bounties on the Most Wanted board.", ephemeral=True)
            return

        embed = discord.Embed(
            title="🎯 1HP Productions — Most Wanted Bounty Board",
            color=0xE74C3C,
        )
        if p_lines:
            embed.add_field(name="Wanted Players", value="\n".join(p_lines), inline=False)
        if c_lines:
            embed.add_field(name="Wanted Syndicate Crews", value="\n".join(c_lines), inline=False)
        await interaction.response.send_message(embed=embed)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild or message.guild.id != GUILD_ID:
            return

        now_ts = datetime.now(timezone.utc).timestamp()

        # 0. Capture direct image uploads or URLs when an applicant is on Step 3 (Media Upload)
        if not message.author.bot:
            affs = load_json(AFFILIATIONS_FILE, {})
            active_aff = next(
                (
                    (aid, a)
                    for aid, a in affs.items()
                    if a.get("status") == "awaiting_media"
                    and a.get("awaiting_upload")
                    and a.get("channel_id") == message.channel.id
                    and (message.author.id == a.get("applicant_id") or can_manage_affiliate(message.author))
                ),
                None,
            )
            if active_aff:
                aid, aff = active_aff
                image_urls = [
                    att.url
                    for att in message.attachments
                    if (att.content_type and att.content_type.startswith("image/"))
                    or att.filename.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp"))
                ]
                for word in message.content.split():
                    if word.startswith(("http://", "https://")):
                        image_urls.append(word.strip())

                if image_urls:
                    if len(image_urls) >= 2:
                        aff["banner_url"] = image_urls[0]
                        aff["thumbnail_url"] = image_urls[1]
                    elif not aff.get("banner_url"):
                        aff["banner_url"] = image_urls[0]
                    else:
                        aff["thumbnail_url"] = image_urls[0]

                    aff["awaiting_upload"] = False
                    affs[aid] = aff
                    save_json(AFFILIATIONS_FILE, affs)

                    msg_id = aff.get("media_message_id")
                    if msg_id:
                        try:
                            panel_msg = await message.channel.fetch_message(msg_id)
                            await panel_msg.edit(
                                embed=build_media_page_embed(aid, aff),
                                view=AffiliateMediaView(aid),
                            )
                        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                            pass

        # A. Active Chat Supply Drop Check in General Chat (100+ msgs in 5 mins across 4+ unique users)
        if not message.author.bot and message.channel.id == GENERAL_CHAT_CHANNEL_ID:
            self.chat_activity_log = [
                (ts, uid) for (ts, uid) in self.chat_activity_log if now_ts - ts <= 300
            ]
            self.chat_activity_log.append((now_ts, message.author.id))

            unique_users = {uid for _, uid in self.chat_activity_log}
            if (
                len(self.chat_activity_log) >= 100
                and len(unique_users) >= 4
                and (now_ts - self.last_supply_drop_ts) >= 3600
            ):
                self.last_supply_drop_ts = now_ts
                self.chat_activity_log.clear()
                reward = random.randint(1000, 25000)
                drop_embed = discord.Embed(
                    title="📦 1HP Productions — Active Chat Supply Drop!",
                    description=(
                        f"Chat is buzzing! A **1HP Supply Crate** containing 💰 **`${reward:,}`** just landed!\n"
                        "First person to click **Claim Supply Crate** below takes the cash!"
                    ),
                    color=BRAND_COLOR,
                )
                await message.channel.send(embed=drop_embed, view=SupplyDropView(reward))

        # B. Automatic Bounty Payout Detection when bot posts a Beast Battle win or Robbery success
        if message.author.id == self.bot.user.id and message.channel.id == ECONOMY_CHANNEL_ID and message.embeds:
            emb = message.embeds[0]
            title = (emb.title or "").lower()
            desc = emb.description or ""
            if ("beast battle" in title and "won" in desc.lower()) or ("robbery" in title and "stole" in desc.lower()):
                mentioned_ids = [int(x) for x in re.findall(r"<@!?(\d+)>", desc)]
                if len(mentioned_ids) >= 2:
                    winner_id, loser_id = mentioned_ids[0], mentioned_ids[1]
                    bounties = load_json(BOUNTIES_FILE, {"players": {}, "crews": {}})
                    total_claimed = 0
                    claimed_notes = []

                    p_bounty = bounties.get("players", {}).pop(str(loser_id), None)
                    if p_bounty and p_bounty.get("amount", 0) > 0:
                        total_claimed += p_bounty["amount"]
                        claimed_notes.append(f"Player Bounty on <@{loser_id}> (`${p_bounty['amount']:,}`)")

                    crews = load_json(CREWS_FILE, {})
                    for c_key, c_data in crews.items():
                        if loser_id in c_data.get("members", []) and winner_id not in c_data.get("members", []):
                            c_bounty = bounties.get("crews", {}).pop(c_key, None)
                            if c_bounty and c_bounty.get("amount", 0) > 0:
                                total_claimed += c_bounty["amount"]
                                claimed_notes.append(f"Crew Bounty on **{c_data['name']}** (`${c_bounty['amount']:,}`)")

                    if total_claimed > 0:
                        save_json(BOUNTIES_FILE, bounties)
                        eco, w_u = get_eco_record(winner_id)
                        w_u["cash"] += total_claimed
                        save_json(ECONOMY_FILE, eco)

                        claim_embed = discord.Embed(
                            title="💰 BOUNTY CLAIMED!",
                            description=(
                                f"<@{winner_id}> collected 💰 **`${total_claimed:,}`** in bounty rewards!\n"
                                + "\n".join(f"• {n}" for n in claimed_notes)
                            ),
                            color=0x2ECC71,
                        )
                        await message.channel.send(embed=claim_embed)

    # ------------------------------------------
    # 2. STAFF PROMOTION COMMAND (/promote)
    # ------------------------------------------
    @app_commands.command(name="promote", description="Send an official staff promotion notice directly to a member (Admin only).")
    @app_commands.describe(
        staff_member="Staff member receiving the promotion",
        promoted_to="New rank / role they are being promoted to",
        previous_rank="Their previous staff rank",
        notes="Notes and reasoning behind the promotion",
    )
    async def promote_staff(
        self,
        interaction: discord.Interaction,
        staff_member: discord.Member,
        promoted_to: str,
        previous_rank: str,
        notes: str,
    ):
        if not (interaction.user.guild_permissions.administrator or has_role(interaction.user, ADMIN_ROLE_ID)):
            await interaction.response.send_message("Only Administrators can use `/promote`.", ephemeral=True)
            return

        promo_embed = discord.Embed(
            title="🎖️ 1HP Productions — Official Staff Promotion",
            description=(
                f"Congratulations {staff_member.mention}! On behalf of **1HP Productions Administration**, "
                "you have been officially promoted for your dedication and performance on the staff team."
            ),
            color=BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        promo_embed.set_thumbnail(url=staff_member.display_avatar.url)
        promo_embed.add_field(name="Previous Rank", value=f"`{previous_rank}`", inline=True)
        promo_embed.add_field(name="Promoted To", value=f"**`{promoted_to}`**", inline=True)
        promo_embed.add_field(name="Authorized By", value=interaction.user.mention, inline=True)
        promo_embed.add_field(name="Promotion Notes", value=notes, inline=False)
        promo_embed.set_footer(text="1HP Productions • Staff Management")

        dm_sent = True
        try:
            await staff_member.send(embed=promo_embed)
        except discord.Forbidden:
            dm_sent = False

        audit_embed = discord.Embed(
            title="🎖️ Staff Log — Promotion Issued",
            description=(
                f"**Staff Member:** {staff_member.mention} (`{staff_member}` | `{staff_member.id}`)\n"
                f"**Previous Rank:** `{previous_rank}` → **Promoted To:** **`{promoted_to}`**\n"
                f"**Promoted By:** {interaction.user.mention}\n"
                f"**Notes:**\n```{notes}```"
            ),
            color=BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        await log_staff_audit(interaction.guild, audit_embed)

        status_note = (
            f"✅ Promotion notice sent directly to {staff_member.mention}'s DMs and logged!"
            if dm_sent
            else f"⚠️ Could not DM {staff_member.mention} (their DMs are closed), so it is displayed below and logged."
        )
        await interaction.response.send_message(content=status_note, embed=promo_embed, ephemeral=dm_sent)

    # ------------------------------------------
    # 3. STAFF RETIREMENT COMMAND (/retire)
    # ------------------------------------------
    @app_commands.command(name="retire", description="Submit an official staff retirement request (Staff Team only).")
    @app_commands.describe(reasoning="Your reason for stepping down from the 1HP Productions Staff Team")
    async def staff_retire(self, interaction: discord.Interaction, reasoning: str):
        if not has_role(interaction.user, STAFF_ROLE_ID):
            await interaction.response.send_message(
                "🚫 Only members of the **1HP Productions Staff Team** can use `/retire`.",
                ephemeral=True,
            )
            return

        today_str = datetime.now(ZoneInfo("America/New_York")).strftime("%B %d, %Y")
        req_id = f"RET-{int(datetime.now(timezone.utc).timestamp())}"

        reqs = load_json(RETIRES_FILE, {})
        reqs[req_id] = {
            "user_id": interaction.user.id,
            "username": str(interaction.user),
            "reasoning": reasoning,
            "date": today_str,
            "status": "pending",
        }
        save_json(RETIRES_FILE, reqs)

        disclaimer_text = (
            "**IMPORTANT DISCLAIMER:** By submitting this retirement, you acknowledge that you **cannot reinstate or re-apply "
            "for a minimum of one (1) month** from today's date. Should you choose to re-apply after the 1-month period, "
            "you are not guaranteed your previous position and will be placed into **whichever rank is currently available**."
        )

        staff_embed = discord.Embed(
            title="📄 1HP Productions — Staff Retirement Notice",
            description=(
                f"**Staff Member:** {interaction.user.mention} (`{interaction.user}`)\n"
                f"**Date Submitted:** `{today_str}`\n"
                f"**Reference ID:** `{req_id}`\n\n"
                f"**Reason for Retirement:**\n```{reasoning}```\n"
                f"{disclaimer_text}"
            ),
            color=GREY_EMBED_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        staff_embed.set_footer(text="1HP Productions • Official Staff Administration")

        try:
            await interaction.user.send(embed=staff_embed)
        except discord.Forbidden:
            pass

        admin_chan = interaction.guild.get_channel(STAFF_REQUEST_CHANNEL_ID)
        admin_role = interaction.guild.get_role(ADMIN_ROLE_ID)
        if admin_chan:
            admin_embed = discord.Embed(
                title="📄 New Staff Retirement Request",
                description=(
                    f"**Staff Member:** {interaction.user.mention} (`{interaction.user}` | `{interaction.user.id}`)\n"
                    f"**Date:** `{today_str}` • **Request ID:** `{req_id}`\n\n"
                    f"**Reasoning:**\n```{reasoning}```\n"
                    f"{disclaimer_text}\n\n"
                    "*Administrators: Approve or deny below before manually removing staff roles.*"
                ),
                color=GREY_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            )
            await admin_chan.send(
                content=admin_role.mention if admin_role else "",
                embed=admin_embed,
                view=RetireApprovalView(req_id),
                allowed_mentions=discord.AllowedMentions(roles=True),
            )

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="📄 Staff Log — Retirement Submitted",
                description=(
                    f"**Staff Member:** {interaction.user.mention} (`{interaction.user}` | `{interaction.user.id}`)\n"
                    f"**Date Submitted:** `{today_str}` • **Request ID:** `{req_id}`\n"
                    f"**Status:** Pending Admin Review\n"
                    f"**Reasoning:**\n```{reasoning}```"
                ),
                color=GREY_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        await interaction.response.send_message(
            "✅ Your retirement request has been sent to Administration and a copy has been sent directly to your DMs.",
            ephemeral=True,
        )

    # ------------------------------------------
    # 4. STAFF LEAVE OF ABSENCE COMMAND (/loa)
    # ------------------------------------------
    @app_commands.command(name="loa", description="Submit a Leave of Absence request (4 to 20 days, Staff Team only).")
    @app_commands.describe(
        start_date="Start date in MM/DD/YYYY format (e.g., 12/20/2026)",
        days="Number of days away (minimum 4, maximum 20)",
        reasoning="Reason for your Leave of Absence",
    )
    async def staff_loa(
        self,
        interaction: discord.Interaction,
        start_date: str,
        days: int,
        reasoning: str,
    ):
        if not has_role(interaction.user, STAFF_ROLE_ID):
            await interaction.response.send_message(
                "🚫 Only members of the **1HP Productions Staff Team** can use `/loa`.",
                ephemeral=True,
            )
            return

        if days < 4 or days > 20:
            await interaction.response.send_message(
                "🚫 Leave of Absence duration must be between **4 days (minimum)** and **20 days (maximum)**.",
                ephemeral=True,
            )
            return

        est = ZoneInfo("America/New_York")
        try:
            parsed_start = datetime.strptime(start_date.strip(), "%m/%d/%Y").replace(tzinfo=est)
        except ValueError:
            await interaction.response.send_message(
                "🚫 Invalid date format. Please enter `start_date` as **`MM/DD/YYYY`** (for example, `12/20/2026`).",
                ephemeral=True,
            )
            return

        now_est = datetime.now(est)
        if parsed_start.date() < now_est.date():
            await interaction.response.send_message(
                "🚫 Your LOA start date cannot be in the past.",
                ephemeral=True,
            )
            return

        if parsed_start.date() == now_est.date():
            effective_start = now_est
        else:
            effective_start = parsed_start

        effective_end = effective_start + timedelta(days=days)
        start_str = effective_start.strftime("%B %d, %Y")
        end_str = effective_end.strftime("%B %d, %Y")
        loa_id = f"LOA-{int(datetime.now(timezone.utc).timestamp())}"

        loas = load_json(LOAS_FILE, {})
        loas[loa_id] = {
            "user_id": interaction.user.id,
            "username": str(interaction.user),
            "reasoning": reasoning,
            "days": days,
            "start_str": start_str,
            "end_str": end_str,
            "start_ts": int(effective_start.timestamp()),
            "end_ts": int(effective_end.timestamp()),
            "status": "pending",
            "role_applied": False,
        }
        save_json(LOAS_FILE, loas)

        dm_embed = discord.Embed(
            title="📅 1HP Productions — Leave of Absence Submitted",
            description=(
                f"**Staff Member:** {interaction.user.mention}\n"
                f"**Effective Start Date:** `{start_str}`\n"
                f"**Return Date:** `{end_str}` (`{days} Days`)\n"
                f"**Reference ID:** `{loa_id}`\n\n"
                f"**Reasoning:**\n```{reasoning}```\n"
                "*Your request is pending Administrator approval. Once approved, your LOA role will automatically be added on your start date and removed upon completion. You may cancel early anytime using the button below.*"
            ),
            color=WHITE_EMBED_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        try:
            await interaction.user.send(embed=dm_embed, view=LOAEarlyCancelView(loa_id))
        except discord.Forbidden:
            pass

        admin_chan = interaction.guild.get_channel(STAFF_REQUEST_CHANNEL_ID)
        admin_role = interaction.guild.get_role(ADMIN_ROLE_ID)
        if admin_chan:
            admin_embed = discord.Embed(
                title="📅 New Staff Leave of Absence (LOA) Request",
                description=(
                    f"**Staff Member:** {interaction.user.mention} (`{interaction.user}` | `{interaction.user.id}`)\n"
                    f"**Effective Date:** `{start_str}` → `{end_str}` (**{days} Days**)\n"
                    f"**Reference ID:** `{loa_id}`\n\n"
                    f"**Reasoning:**\n```{reasoning}```"
                ),
                color=WHITE_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            )
            await admin_chan.send(
                content=admin_role.mention if admin_role else "",
                embed=admin_embed,
                view=LOAApprovalView(loa_id),
                allowed_mentions=discord.AllowedMentions(roles=True),
            )

        await log_staff_audit(
            interaction.guild,
            discord.Embed(
                title="📅 Staff Log — LOA Submitted",
                description=(
                    f"**Staff Member:** {interaction.user.mention} (`{interaction.user}` | `{interaction.user.id}`)\n"
                    f"**Dates:** `{start_str}` → `{end_str}` (`{days} Days`) • **LOA ID:** `{loa_id}`\n"
                    f"**Status:** Pending Admin Approval\n"
                    f"**Reasoning:**\n```{reasoning}```"
                ),
                color=WHITE_EMBED_COLOR,
                timestamp=datetime.now(timezone.utc),
            ),
        )

        await interaction.response.send_message(
            "✅ Your LOA request has been sent to Administration and a confirmation with an early-cancel option was sent to your DMs.",
            ephemeral=True,
        )

    @tasks.loop(minutes=5)
    async def loa_scheduler_loop(self):
        guild = self.bot.get_guild(GUILD_ID)
        if not guild:
            return
        loa_role = guild.get_role(LOA_ACTIVE_ROLE_ID)
        if not loa_role:
            return

        loas = load_json(LOAS_FILE, {})
        now_ts = int(datetime.now(timezone.utc).timestamp())
        changed = False

        for loa_id, loa in loas.items():
            if loa.get("status") != "approved":
                continue
            member = guild.get_member(loa["user_id"])

            if not loa.get("role_applied") and loa["start_ts"] <= now_ts < loa["end_ts"]:
                if member:
                    try:
                        await member.add_roles(loa_role, reason=f"1HP LOA Started ({loa_id})")
                        loa["role_applied"] = True
                        changed = True
                        await log_staff_audit(
                            guild,
                            discord.Embed(
                                title="📅 Staff Log — LOA Started (Role Applied)",
                                description=f"**Staff Member:** <@{loa['user_id']}> (`{loa['username']}`)\n**LOA ID:** `{loa_id}`",
                                color=WHITE_EMBED_COLOR,
                                timestamp=datetime.now(timezone.utc),
                            ),
                        )
                    except (discord.Forbidden, discord.HTTPException):
                        pass

            elif now_ts >= loa["end_ts"]:
                if member and loa_role in member.roles:
                    try:
                        await member.remove_roles(loa_role, reason=f"1HP LOA Completed ({loa_id})")
                    except (discord.Forbidden, discord.HTTPException):
                        pass
                loa["status"] = "ended"
                loa["role_applied"] = False
                changed = True
                await log_staff_audit(
                    guild,
                    discord.Embed(
                        title="📅 Staff Log — LOA Completed (Role Removed)",
                        description=f"**Staff Member:** <@{loa['user_id']}> (`{loa['username']}`)\n**LOA ID:** `{loa_id}`",
                        color=WHITE_EMBED_COLOR,
                        timestamp=datetime.now(timezone.utc),
                    ),
                )

        if changed:
            save_json(LOAS_FILE, loas)

    @loa_scheduler_loop.before_loop
    async def before_loa_loop(self):
        await self.bot.wait_until_ready()

    # ------------------------------------------
    # 5. OWNER-ONLY 20-POINT ESCALATION SYSTEM (/addpoints, /removepoints)
    # ------------------------------------------
    @app_commands.command(name="addpoints", description="Add infraction points to a member (Owner Role only; 20 pts = auto perm-ban).")
    @app_commands.describe(member="Target member", points="Number of points to add", reason="Reason for adding points")
    async def add_points_cmd(self, interaction: discord.Interaction, member: discord.Member, points: int, reason: str):
        if not has_role(interaction.user, OWNER_ROLE_ID):
            await interaction.response.send_message("🚫 Only the **Owner** role can use `/addpoints`.", ephemeral=True)
            return
        if points <= 0:
            await interaction.response.send_message("Points to add must be at least `1`.", ephemeral=True)
            return

        new_total, banned = await self.apply_points(interaction.guild, member, points, reason, interaction.user)
        msg = f"✅ Added **`+{points}`** point(s) to {member.mention}. **New Total:** `{new_total} / 20`."
        if banned:
            msg += "\n🔨 **20-point limit reached — user has been permanently banned.**"
        await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="removepoints", description="Remove infraction points from a member (Owner Role only).")
    @app_commands.describe(member="Target member", points="Number of points to remove", reason="Reason for removing points")
    async def remove_points_cmd(self, interaction: discord.Interaction, member: discord.Member, points: int, reason: str):
        if not has_role(interaction.user, OWNER_ROLE_ID):
            await interaction.response.send_message("🚫 Only the **Owner** role can use `/removepoints`.", ephemeral=True)
            return
        if points <= 0:
            await interaction.response.send_message("Points to remove must be at least `1`.", ephemeral=True)
            return

        new_total, _ = await self.apply_points(interaction.guild, member, -points, reason, interaction.user)
        await interaction.response.send_message(
            f"✅ Removed **`-{points}`** point(s) from {member.mention}. **New Total:** `{new_total} / 20`.",
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(PartTwoCog(bot))
    bot.add_view(AffiliatePage1View("persistent"))
    bot.add_view(AffiliateDraftView("persistent"))
    bot.add_view(AffiliateMediaView("persistent"))
    bot.add_view(AffiliateOurAdView("persistent"))
    bot.add_view(AffiliateConfirmPostedView("persistent"))
    bot.add_view(AffiliateAdminReviewView("persistent"))
    bot.add_view(AffiliateCompleteAckView("persistent"))
    bot.add_view(RetireApprovalView("persistent"))
    bot.add_view(LOAApprovalView("persistent"))
    bot.add_view(LOAEarlyCancelView("persistent"))
    print("✅ Part 2 Extension (bot2.py) loaded successfully!")
