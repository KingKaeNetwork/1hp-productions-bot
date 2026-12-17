import discord
from discord import app_commands
from discord.ext import commands, tasks
import json
import os
import io
import html
import re
import random
from datetime import datetime, timezone, timedelta

# ==========================================
# CONFIGURATION — 1HP PRODUCTIONS
# ==========================================
GUILD_ID = 1000891493583695912

# Channel IDs
TRANSCRIPT_CHANNEL_ID = 1342249516426068101
WELCOME_CHANNEL_ID = 1561826064567767080
JOIN_LEAVE_LOG_CHANNEL_ID = 1400352449931509853
INFRACTION_LOG_CHANNEL_ID = 1424531024284749925
MOD_LOG_CHANNEL_ID = 1342249369511923757
ECONOMY_GAME_CHANNEL_ID = 1342232302343684146

# Staff, Community & Economy Admin Role IDs
ADMIN_ROLE_ID = 1324868934972739634
SUPPORT_ROLE_ID = 1456402306894532679
AUTO_JOIN_ROLE_ID = 1041539029738459186
ECO_ADMIN_ROLE_ID = 1325198481102606439

# Daily Bonus Role IDs
BOOSTER_ROLE_ID = 1005864768759939152
EXCLUSIVE_ROLE_ID = 1041539022947885117
CONTRIBUTOR_ROLE_ID = 1041539036994600970

# Ticket Categories
GENERAL_ASSISTANCE_CATEGORY_ID = 1582086911827378276
MANAGEMENT_ASSISTANCE_CATEGORY_ID = 1582086934329692190

# Self-Role Ping IDs
COMMUNITY_PING_ROLE_ID = 1041539031596535909
GIVEAWAY_PING_ROLE_ID = 1041539034243145800
QOTD_PING_ROLE_ID = 1432083003835682990
CHAT_REVIVE_PING_ROLE_ID = 1065978248367964261

# Level Roles (Level Threshold, Role Name, Role ID)
LEVEL_ROLES = [
    (1, "1HP", 1402155437171802112),
    (5, "Survivor", 1582503098491076889),
    (10, "Clutch", 1582503120909508742),
    (15, "Fighter", 1582503161208246272),
    (20, "Contender", 1582503139167441079),
    (25, "Warrior", 1582503132145909882),
    (30, "Champion", 1582504226234433586),
    (35, "Veteran", 1582504211143327908),
    (40, "Warlord", 1582504189660242241),
    (45, "Titan", 1582503149204283534),
    (50, "Immortal", 1582505089426268392),
]

# Beastmaster Tier Roles (Name, Min Unique Animals, Min Wins, Role ID)
BEAST_TIERS = [
    ("Rookie Handler", 1, 0, 1582541675090153492),
    ("Apex Hunter", 1, 25, 1582541971426381915),
    ("Predator Slayer", 5, 50, 1582541984663339029),
    ("Heavyweight Tamer", 10, 75, 1582542073247309949),
    ("Apex Warden", 10, 125, 1582542011423002785),
    ("Mythic Beastmaster", 10, 250, 1582542001042231454),
]

# Banner & Data Files
BANNER_FILENAME = "banner.jpg"
INFRACTION_BANNER_FILENAME = "infraction_banner.jpg"
COMMUNITY_BANNER_FILENAME = "community_banner.jpg"
SELFROLES_BANNER_FILENAME = "selfroles_banner.jpg"

DATA_DIR = "/data" if os.path.exists("/data") else "."

BLACKLIST_FILE = os.path.join(DATA_DIR, "blacklist.json")
INFRACTIONS_FILE = os.path.join(DATA_DIR, "infractions.json")
WARNINGS_FILE = os.path.join(DATA_DIR, "warnings.json")
MOD_CASES_FILE = os.path.join(DATA_DIR, "mod_cases.json")
GIVEAWAYS_FILE = os.path.join(DATA_DIR, "giveaways.json")
LEVELS_FILE = os.path.join(DATA_DIR, "levels.json")
ECONOMY_FILE = os.path.join(DATA_DIR, "economy.json")


BRAND_COLOR = 0x0B0B0B

# Active Minigame Lock (Prevents robbing a player while they are mid-game)
ACTIVE_MINIGAME_USERS: set[int] = set()
# ==========================================


# ==========================================
# BUSINESS CATALOG (26 UNIQUE ASSETS)
# ==========================================
BUSINESSES = {
    "streamer": {"name": "Streamer", "cost": 10000, "payout": 500, "hours": 24, "one_time": False},
    "podcast": {"name": "Podcast Recording Booth", "cost": 10000, "payout": 500, "hours": 24, "one_time": False},
    "vending": {"name": "Vending Machines", "cost": 10000, "payout": 500, "hours": 24, "one_time": False},
    "detailing": {"name": "Car Detailing", "cost": 25000, "payout": 1000, "hours": 24, "one_time": False},
    "laundromat": {"name": "24/7 Laundromat", "cost": 25000, "payout": 1000, "hours": 24, "one_time": False},
    "barbershop": {"name": "Barbershop", "cost": 25000, "payout": 1000, "hours": 24, "one_time": False},
    "landscaping": {"name": "Landscaping & Hardscape", "cost": 30000, "payout": 1500, "hours": 24, "one_time": False},
    "bakery": {"name": "Craft Coffee & Bakery", "cost": 30000, "payout": 1500, "hours": 24, "one_time": False},
    "junk": {"name": "Junk Removal & Dumpster Rental", "cost": 30000, "payout": 2000, "hours": 24, "one_time": False},
    "gym": {"name": "Private Gym & Training Studio", "cost": 30000, "payout": 2000, "hours": 24, "one_time": False},
    "photography": {"name": "Photography & Portrait Studio", "cost": 40000, "payout": 2500, "hours": 24, "one_time": False},
    "arcade": {"name": "Arcade & Billiards Hall", "cost": 40000, "payout": 3000, "hours": 24, "one_time": False},
    "steakhouse": {"name": "Upscale Steakhouse", "cost": 65000, "payout": 5000, "hours": 48, "one_time": False},
    "spa": {"name": "Boutique Fitness & Spa Club", "cost": 70000, "payout": 6000, "hours": 48, "one_time": False},
    "gokart": {"name": "Indoor Go-Kart Track", "cost": 72000, "payout": 6200, "hours": 48, "one_time": False},
    "cybersecurity": {"name": "Cybersecurity & IT Consulting Firm", "cost": 75000, "payout": 6500, "hours": 48, "one_time": False},
    "autorental": {"name": "Luxury Auto Rental Fleet", "cost": 85000, "payout": 7000, "hours": 48, "one_time": False},
    "theater": {"name": "Boutique Movie Theater", "cost": 100000, "payout": 10000, "hours": 48, "one_time": False},
    "socialclub": {"name": "Private Members-Only Social Club", "cost": 110000, "payout": 11500, "hours": 72, "one_time": False},
    "jewelry": {"name": "High-End Watch & Jewelry Store", "cost": 125000, "payout": 12000, "hours": 72, "one_time": False},
    "warehouse": {"name": "Commercial Warehouse Complex", "cost": 250000, "payout": 20000, "hours": 72, "one_time": False},
    "exoticcars": {"name": "Exotic Car Dealership", "cost": 275000, "payout": 25000, "hours": 72, "one_time": False},
    "apartments": {"name": "Multi-Unit Apartment Complex", "cost": 375000, "payout": 35000, "hours": 72, "one_time": False},
    "casino": {"name": "Luxury Casino & Resort", "cost": 1000000, "payout": 50000, "hours": 96, "one_time": False},
    "tower": {"name": "1HP Productions Tower", "cost": 5000000, "payout": 100000, "hours": 96, "one_time": False},
    "bank": {"name": "1HP Official Bank", "cost": 25000000, "payout": 1000000, "hours": 0, "one_time": True},
}

# ==========================================
# BEAST BATTLE CATALOG, CRATES & BIOMES
# ==========================================
BIOME_MAPS = [
    "Tropical Rainforest",
    "Temperate Forest",
    "Boreal Forest",
    "Savanna",
    "Temperate Grassland",
    "Desert",
    "Tundra",
    "Ocean",
    "Wetlands",
]

ANIMALS = {
    "Chicken": {"power": 1, "tier": 0, "rarity": "Starter", "biomes": ["Temperate Grassland"]},
    # Tier 1: Rookie Handler Crate (Cost: 5 Crowns)
    "Chinchilla": {"power": 3, "tier": 1, "rarity": "Common", "biomes": ["Temperate Grassland", "Desert"]},
    "Gerbil": {"power": 3, "tier": 1, "rarity": "Common", "biomes": ["Desert", "Temperate Grassland"]},
    "Tree Frog": {"power": 4, "tier": 1, "rarity": "Common", "biomes": ["Tropical Rainforest", "Wetlands"]},
    "Sugar Glider": {"power": 4, "tier": 1, "rarity": "Common", "biomes": ["Tropical Rainforest", "Temperate Forest"]},
    "Hedgehog": {"power": 5, "tier": 1, "rarity": "Uncommon", "biomes": ["Temperate Forest", "Temperate Grassland"]},
    "Cottontail Rabbit": {"power": 6, "tier": 1, "rarity": "Uncommon", "biomes": ["Temperate Forest", "Temperate Grassland"]},
    "Chipmunk": {"power": 6, "tier": 1, "rarity": "Uncommon", "biomes": ["Temperate Forest", "Boreal Forest"]},
    "Barn Owl": {"power": 7, "tier": 1, "rarity": "Uncommon", "biomes": ["Temperate Forest", "Temperate Grassland"]},
    "Gray Squirrel": {"power": 7, "tier": 1, "rarity": "Uncommon", "biomes": ["Temperate Forest"]},
    "Mallard Duck": {"power": 8, "tier": 1, "rarity": "Rare", "biomes": ["Wetlands"]},
    "Chameleon": {"power": 8, "tier": 1, "rarity": "Rare", "biomes": ["Tropical Rainforest"]},
    "Capybara": {"power": 9, "tier": 1, "rarity": "Rare", "biomes": ["Wetlands", "Tropical Rainforest"]},
    "Muskrat": {"power": 10, "tier": 1, "rarity": "Rare", "biomes": ["Wetlands"]},
    "Bearded Dragon": {"power": 10, "tier": 1, "rarity": "Rare", "biomes": ["Desert"]},
    "Groundhog": {"power": 11, "tier": 1, "rarity": "Epic", "biomes": ["Temperate Grassland", "Temperate Forest"]},
    "Prairie Dog": {"power": 11, "tier": 1, "rarity": "Epic", "biomes": ["Temperate Grassland"]},
    "Pygmy Goat": {"power": 12, "tier": 1, "rarity": "Epic", "biomes": ["Temperate Grassland", "Savanna"]},
    "Bullfrog": {"power": 13, "tier": 1, "rarity": "Legendary", "biomes": ["Wetlands"]},
    "Crow": {"power": 14, "tier": 1, "rarity": "Legendary", "biomes": ["Temperate Forest", "Boreal Forest"]},
    "Jackrabbit": {"power": 15, "tier": 1, "rarity": "Mythic", "biomes": ["Desert", "Temperate Grassland"]},
    # Tier 2: Apex Hunter Crate (Cost: 30 Crowns)
    "Red Fox": {"power": 16, "tier": 2, "rarity": "Common", "biomes": ["Temperate Forest", "Boreal Forest"]},
    "Porcupine": {"power": 19, "tier": 2, "rarity": "Common", "biomes": ["Temperate Forest", "Boreal Forest"]},
    "Gila Monster": {"power": 20, "tier": 2, "rarity": "Uncommon", "biomes": ["Desert"]},
    "Peregrine Falcon": {"power": 22, "tier": 2, "rarity": "Uncommon", "biomes": ["Tundra", "Temperate Grassland"]},
    "Armadillo": {"power": 23, "tier": 2, "rarity": "Rare", "biomes": ["Temperate Grassland", "Desert"]},
    "Pit Bull": {"power": 25, "tier": 2, "rarity": "Rare", "biomes": ["Temperate Grassland"]},
    "Monitor Lizard": {"power": 27, "tier": 2, "rarity": "Epic", "biomes": ["Tropical Rainforest", "Savanna", "Desert"]},
    "Wolverine": {"power": 29, "tier": 2, "rarity": "Legendary", "biomes": ["Boreal Forest", "Tundra"]},
    "Black Mamba": {"power": 30, "tier": 2, "rarity": "Mythic", "biomes": ["Savanna"]},
    # Tier 3: Predator Slayer Crate (Cost: 50 Crowns)
    "Cheetah": {"power": 33, "tier": 3, "rarity": "Common", "biomes": ["Savanna", "Temperate Grassland"]},
    "Chimpanzee": {"power": 36, "tier": 3, "rarity": "Common", "biomes": ["Tropical Rainforest"]},
    "Spotted Hyena": {"power": 38, "tier": 3, "rarity": "Uncommon", "biomes": ["Savanna"]},
    "Harpy Eagle": {"power": 40, "tier": 3, "rarity": "Rare", "biomes": ["Tropical Rainforest"]},
    "Ostrich": {"power": 43, "tier": 3, "rarity": "Rare", "biomes": ["Savanna"]},
    "Cassowary": {"power": 44, "tier": 3, "rarity": "Epic", "biomes": ["Tropical Rainforest"]},
    "Snow Leopard": {"power": 46, "tier": 3, "rarity": "Legendary", "biomes": ["Tundra", "Boreal Forest"]},
    "Anaconda": {"power": 49, "tier": 3, "rarity": "Mythic", "biomes": ["Tropical Rainforest", "Wetlands"]},
    # Tier 4: Heavyweight Tamer Crate (Cost: 100 Crowns)
    "Leopard": {"power": 53, "tier": 4, "rarity": "Common", "biomes": ["Savanna", "Tropical Rainforest"]},
    "Bull Shark": {"power": 57, "tier": 4, "rarity": "Common", "biomes": ["Ocean", "Wetlands"]},
    "Kangaroo": {"power": 58, "tier": 4, "rarity": "Uncommon", "biomes": ["Temperate Grassland", "Desert"]},
    "African Lion": {"power": 62, "tier": 4, "rarity": "Rare", "biomes": ["Savanna"]},
    "Musk Ox": {"power": 65, "tier": 4, "rarity": "Rare", "biomes": ["Tundra"]},
    "Cape Buffalo": {"power": 67, "tier": 4, "rarity": "Epic", "biomes": ["Savanna", "Wetlands"]},
    "Bison": {"power": 69, "tier": 4, "rarity": "Legendary", "biomes": ["Temperate Grassland"]},
    "Kodiak Bear": {"power": 72, "tier": 4, "rarity": "Mythic", "biomes": ["Boreal Forest", "Tundra"]},
    # Tier 5: Apex Warden Crate (Cost: 150 Crowns)
    "Walrus": {"power": 75, "tier": 5, "rarity": "Common", "biomes": ["Tundra", "Ocean"]},
    "Moose": {"power": 76, "tier": 5, "rarity": "Common", "biomes": ["Boreal Forest", "Wetlands"]},
    "Black Rhinoceros": {"power": 80, "tier": 5, "rarity": "Uncommon", "biomes": ["Savanna"]},
    "Tiger Shark": {"power": 83, "tier": 5, "rarity": "Rare", "biomes": ["Ocean"]},
    "Gaur (Indian Bison)": {"power": 85, "tier": 5, "rarity": "Epic", "biomes": ["Tropical Rainforest", "Temperate Forest"]},
    "Orca (Killer Whale)": {"power": 90, "tier": 5, "rarity": "Legendary", "biomes": ["Ocean"]},
    "Sperm Whale": {"power": 94, "tier": 5, "rarity": "Mythic", "biomes": ["Ocean"]},
    # Tier 6: Mythic Beastmaster Crate (Cost: 275 Crowns + $1,000,000)
    "Titanoboa": {"power": 95, "tier": 6, "rarity": "Epic", "biomes": ["Tropical Rainforest", "Wetlands"]},
    "Woolly Mammoth": {"power": 97, "tier": 6, "rarity": "Epic", "biomes": ["Tundra", "Boreal Forest"]},
    "Megalodon": {"power": 99, "tier": 6, "rarity": "Legendary", "biomes": ["Ocean"]},
    "1HP Phoenix": {"power": 100, "tier": 6, "rarity": "Mythic", "biomes": BIOME_MAPS},
    "1HP Obsidian Leviathan": {"power": 100, "tier": 6, "rarity": "Mythic", "biomes": BIOME_MAPS},
}

CRATES = {
    "rookie": {
        "name": "Rookie Handler Crate",
        "tier": 1,
        "crowns": 5,
        "dollars": 0,
        "refund_crowns": 2,
        "animals": [
            ("Chinchilla", 12), ("Gerbil", 12), ("Tree Frog", 11), ("Sugar Glider", 11),
            ("Hedgehog", 8), ("Cottontail Rabbit", 8), ("Chipmunk", 7), ("Barn Owl", 7),
            ("Gray Squirrel", 6), ("Mallard Duck", 4), ("Chameleon", 4), ("Capybara", 3),
            ("Muskrat", 3), ("Bearded Dragon", 2), ("Groundhog", 2), ("Prairie Dog", 2),
            ("Pygmy Goat", 1.5), ("Bullfrog", 1), ("Crow", 1), ("Jackrabbit", 0.5),
        ],
    },
    "hunter": {
        "name": "Apex Hunter Crate",
        "tier": 2,
        "crowns": 30,
        "dollars": 0,
        "refund_crowns": 10,
        "animals": [
            ("Red Fox", 24), ("Porcupine", 20), ("Gila Monster", 16), ("Peregrine Falcon", 13),
            ("Armadillo", 10), ("Pit Bull", 7), ("Monitor Lizard", 5), ("Wolverine", 3),
            ("Black Mamba", 2),
        ],
    },
    "slayer": {
        "name": "Predator Slayer Crate",
        "tier": 3,
        "crowns": 50,
        "dollars": 0,
        "refund_crowns": 18,
        "animals": [
            ("Cheetah", 25), ("Chimpanzee", 21), ("Spotted Hyena", 17), ("Harpy Eagle", 13),
            ("Ostrich", 10), ("Cassowary", 7), ("Snow Leopard", 4), ("Anaconda", 3),
        ],
    },
    "tamer": {
        "name": "Heavyweight Tamer Crate",
        "tier": 4,
        "crowns": 100,
        "dollars": 0,
        "refund_crowns": 35,
        "animals": [
            ("Leopard", 24), ("Bull Shark", 20), ("Kangaroo", 16), ("African Lion", 13),
            ("Musk Ox", 10), ("Cape Buffalo", 8), ("Bison", 5), ("Kodiak Bear", 4),
        ],
    },
    "warden": {
        "name": "Apex Warden Crate",
        "tier": 5,
        "crowns": 150,
        "dollars": 0,
        "refund_crowns": 50,
        "animals": [
            ("Walrus", 25), ("Moose", 22), ("Black Rhinoceros", 18), ("Tiger Shark", 14),
            ("Gaur (Indian Bison)", 10), ("Orca (Killer Whale)", 7), ("Sperm Whale", 4),
        ],
    },
    "mythic": {
        "name": "Mythic Beastmaster Crate",
        "tier": 6,
        "crowns": 275,
        "dollars": 1000000,
        "refund_crowns": 90,
        "animals": [
            ("Titanoboa", 35), ("Woolly Mammoth", 30), ("Megalodon", 20),
            ("1HP Phoenix", 7.5), ("1HP Obsidian Leviathan", 7.5),
        ],
    },
}

BATTLE_MEMES = [
    "{winner} hit {loser} with a 360-noscope combo straight out of the lobby!",
    "{winner} looked at {loser} once and {loser} immediately disconnected from the match.",
    "{winner} pressed Alt+F4 on {loser}'s whole career in front of the entire arena!",
    "{winner} put {loser} on a highlight reel with zero hesitation.",
    "{winner} speedran {loser} faster than a 1HP Productions server update!",
    "{winner} gave {loser} a one-way ticket back to the Starter Chicken pen!",
    "{winner} pulled a Reverse Uno card and completely folded {loser}.",
    "{winner} showed {loser} why power levels exist—absolute demolition!",
]


# ==========================================
# JSON HELPERS & DATA ACCESS
# ==========================================
def load_json_file(filename: str, default_data):
    if not os.path.exists(filename):
        with open(filename, "w") as f:
            json.dump(default_data, f, indent=4)
        return default_data
    with open(filename, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return default_data


def save_json_file(filename: str, data) -> None:
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)


def load_blacklist() -> list[int]:
    return load_json_file(BLACKLIST_FILE, [])


def save_blacklist(user_ids: list[int]) -> None:
    save_json_file(BLACKLIST_FILE, user_ids)


def load_infractions() -> dict:
    return load_json_file(INFRACTIONS_FILE, {})


def save_infractions(data: dict) -> None:
    save_json_file(INFRACTIONS_FILE, data)


def load_warnings() -> dict:
    return load_json_file(WARNINGS_FILE, {})


def save_warnings(data: dict) -> None:
    save_json_file(WARNINGS_FILE, data)


def load_mod_cases() -> dict:
    return load_json_file(MOD_CASES_FILE, {})


def save_mod_cases(data: dict) -> None:
    save_json_file(MOD_CASES_FILE, data)


def load_giveaways() -> dict:
    return load_json_file(GIVEAWAYS_FILE, {})


def save_giveaways(data: dict) -> None:
    save_json_file(GIVEAWAYS_FILE, data)


def load_levels() -> dict:
    return load_json_file(LEVELS_FILE, {})


def save_levels(data: dict) -> None:
    save_json_file(LEVELS_FILE, data)


def get_user_level_data(user_id: int) -> dict:
    levels = load_levels()
    uid = str(user_id)
    if uid not in levels:
        levels[uid] = {"xp": 0, "level": 0, "last_xp_ts": 0}
        save_levels(levels)
    return levels[uid]


def load_economy() -> dict:
    return load_json_file(ECONOMY_FILE, {})


def save_economy(data: dict) -> None:
    save_json_file(ECONOMY_FILE, data)


def get_eco_user(user_id: int) -> dict:
    eco = load_economy()
    uid = str(user_id)
    defaults = {
        "cash": 0,
        "bank": 0,
        "crowns": 0,
        "businesses": {},
        "animals": ["Chicken"],
        "beast_wins": 0,
        "beast_loss_streak": 0,
        "last_daily_ts": 0,
        "last_work_ts": 0,
        "last_crime_ts": 0,
        "last_rob_ts": 0,
        "last_roulette_ts": 0,
        "last_blackjack_ts": 0,
        "last_coinflip_ts": 0,
        "last_crate_ts": 0,
        "last_battle_ts": 0,
        "opponent_cooldowns": {},
        "give_window_start": 0,
        "give_window_sent": 0,
        "last_eco_active_ts": 0,
        "last_ai_raid_ts": 0,
    }
    if uid not in eco:
        eco[uid] = dict(defaults)
        save_economy(eco)
    else:
        changed = False
        for k, v in defaults.items():
            if k not in eco[uid]:
                eco[uid][k] = v if not isinstance(v, (dict, list)) else type(v)(v)
                changed = True
        if "Chicken" not in eco[uid]["animals"]:
            eco[uid]["animals"].insert(0, "Chicken")
            changed = True
        if changed:
            save_economy(eco)
    return eco[uid]


def update_eco_user(user_id: int, user_data: dict) -> None:
    eco = load_economy()
    eco[str(user_id)] = user_data
    save_economy(eco)


def format_seconds(seconds: float) -> str:
    secs = max(1, int(seconds))
    days, rem = divmod(secs, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if secs and not days and not hours:
        parts.append(f"{secs}s")
    return " ".join(parts) if parts else "1s"


def is_admin_or_high_rank(interaction: discord.Interaction) -> bool:
    if interaction.user.guild_permissions.administrator:
        return True
    admin_role = interaction.guild.get_role(ADMIN_ROLE_ID)
    return admin_role in interaction.user.roles if admin_role else False


def is_staff_or_admin(interaction: discord.Interaction) -> bool:
    if is_admin_or_high_rank(interaction):
        return True
    support_role = interaction.guild.get_role(SUPPORT_ROLE_ID)
    return support_role in interaction.user.roles if support_role else False


def has_eco_admin(interaction: discord.Interaction) -> bool:
    eco_role = interaction.guild.get_role(ECO_ADMIN_ROLE_ID)
    return eco_role in interaction.user.roles if eco_role else False


def check_economy_channel(interaction: discord.Interaction) -> bool:
    return interaction.channel_id == ECONOMY_GAME_CHANNEL_ID


def create_mod_case(
    action: str,
    target_id: int,
    target_name: str,
    moderator_id: int,
    moderator_name: str,
    reason: str,
    extra: dict | None = None,
) -> str:
    cases = load_mod_cases()
    case_id = f"MOD-{len(cases) + 1}"
    record = {
        "case_id": case_id,
        "action": action,
        "target_id": target_id,
        "target_name": target_name,
        "moderator_id": moderator_id,
        "moderator_name": moderator_name,
        "reason": reason,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "voided": False,
        "voided_by": None,
        "void_reason": None,
    }
    if extra:
        record.update(extra)
    cases[case_id] = record
    save_mod_cases(cases)
    return case_id


def parse_duration(duration_str: str) -> timedelta | None:
    matches = re.findall(
        r"(\d+)\s*(s|sec|secs|second|seconds|m|min|mins|minute|minutes|h|hr|hrs|hour|hours|d|day|days|w|wk|wks|week|weeks)",
        duration_str.lower().strip(),
    )
    if not matches:
        return None
    total_seconds = 0
    for value_str, unit in matches:
        val = int(value_str)
        if unit.startswith("s"):
            total_seconds += val
        elif unit.startswith("m"):
            total_seconds += val * 60
        elif unit.startswith("h"):
            total_seconds += val * 3600
        elif unit.startswith("d"):
            total_seconds += val * 86400
        elif unit.startswith("w"):
            total_seconds += val * 604800
    return timedelta(seconds=total_seconds) if total_seconds > 0 else None


async def send_mod_log(guild: discord.Guild, embed: discord.Embed) -> None:
    log_channel = guild.get_channel(MOD_LOG_CHANNEL_ID)
    if log_channel:
        await log_channel.send(embed=embed)


def get_user_open_ticket(guild: discord.Guild, user_id: int) -> discord.TextChannel | None:
    target_tag = f"Ticket Owner ID: {user_id}"
    for channel in guild.text_channels:
        if channel.topic and target_tag in channel.topic:
            return channel
    return None


# ==========================================
# LEVELING & BEAST TIER ROLE SYNC HELPERS
# ==========================================
def xp_required_for_next_level(level: int) -> int:
    return 100 + (level * 35)


async def sync_level_roles(member: discord.Member, new_level: int) -> str | None:
    highest_role_id = None
    highest_role_name = None
    all_level_role_ids = [r_id for _, _, r_id in LEVEL_ROLES]

    for threshold, r_name, r_id in LEVEL_ROLES:
        if new_level >= threshold:
            highest_role_id = r_id
            highest_role_name = r_name

    if not highest_role_id:
        return None

    roles_to_remove = [
        r for r in member.roles if r.id in all_level_role_ids and r.id != highest_role_id
    ]
    target_role = member.guild.get_role(highest_role_id)

    try:
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove, reason="1HP Level Role Upgrade")
        if target_role and target_role not in member.roles:
            await member.add_roles(target_role, reason="1HP Level Role Earned")
            return highest_role_name
    except (discord.Forbidden, discord.HTTPException):
        pass
    return None


async def sync_beast_tier_roles(member: discord.Member, user_eco: dict) -> str | None:
    animal_count = len(user_eco.get("animals", []))
    wins = user_eco.get("beast_wins", 0)

    earned_role_id = None
    earned_role_name = None
    all_tier_ids = [r_id for _, _, _, r_id in BEAST_TIERS]

    for tier_name, min_animals, min_wins, r_id in BEAST_TIERS:
        if animal_count >= min_animals and wins >= min_wins:
            earned_role_id = r_id
            earned_role_name = tier_name

    if not earned_role_id:
        return None

    roles_to_remove = [
        r for r in member.roles if r.id in all_tier_ids and r.id != earned_role_id
    ]
    target_role = member.guild.get_role(earned_role_id)

    try:
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove, reason="1HP Beastmaster Tier Upgrade")
        if target_role and target_role not in member.roles:
            await member.add_roles(target_role, reason="1HP Beastmaster Tier Earned")
            return earned_role_name
    except (discord.Forbidden, discord.HTTPException):
        pass
    return None


# ==========================================
# HTML TRANSCRIPT GENERATOR
# ==========================================
def build_html_transcript(
    channel: discord.TextChannel,
    ticket_type: str,
    opener: discord.abc.User | None,
    closed_by: discord.abc.User,
    messages: list[discord.Message],
) -> str:
    closed_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    opener_display = (
        f"{html.escape(str(opener))} ({opener.id})" if opener else "Unknown User"
    )
    closed_by_display = f"{html.escape(str(closed_by))} ({closed_by.id})"

    message_rows = []
    for msg in messages:
        timestamp = msg.created_at.strftime("%Y-%m-%d %H:%M:%S UTC")
        author_name = html.escape(msg.author.display_name)
        author_tag = html.escape(str(msg.author))
        avatar_url = (
            msg.author.display_avatar.url
            if msg.author.display_avatar
            else "https://cdn.discordapp.com/embed/avatars/0.png"
        )
        bot_badge = '<span class="bot-badge">BOT</span>' if msg.author.bot else ""

        content_html = ""
        if msg.content:
            escaped_text = html.escape(msg.content).replace("\n", "<br>")
            content_html += f'<div class="msg-text">{escaped_text}</div>'

        for emb in msg.embeds:
            emb_title = html.escape(emb.title) if emb.title else ""
            emb_desc = (
                html.escape(emb.description).replace("\n", "<br>")
                if emb.description
                else ""
            )
            fields_html = ""
            for field in emb.fields:
                f_name = html.escape(field.name)
                f_val = html.escape(field.value).replace("\n", "<br>")
                fields_html += f'<div class="embed-field"><strong>{f_name}</strong><div>{f_val}</div></div>'

            content_html += f"""
            <div class="discord-embed">
                {f'<div class="embed-title">{emb_title}</div>' if emb_title else ''}
                {f'<div class="embed-desc">{emb_desc}</div>' if emb_desc else ''}
                {fields_html}
            </div>
            """

        for att in msg.attachments:
            safe_url = html.escape(att.url)
            safe_name = html.escape(att.filename)
            content_html += (
                f'<div class="attachment">📎 Attachment: '
                f'<a href="{safe_url}" target="_blank" rel="noopener">{safe_name}</a></div>'
            )

        if not content_html:
            content_html = '<div class="msg-text muted">[System / Empty Message]</div>'

        message_rows.append(
            f"""
            <div class="message">
                <img class="avatar" src="{html.escape(avatar_url)}" alt="avatar">
                <div class="msg-body">
                    <div class="msg-header">
                        <span class="author" title="{author_tag}">{author_name}</span>
                        {bot_badge}
                        <span class="timestamp">{timestamp}</span>
                    </div>
                    {content_html}
                </div>
            </div>
            """
        )

    messages_block = "\n".join(message_rows)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>1HP Productions Transcript — #{html.escape(channel.name)}</title>
<style>
    body {{
        background-color: #0b0b0b;
        color: #dbdee1;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        margin: 0;
        padding: 24px;
    }}
    .container {{
        max-width: 920px;
        margin: 0 auto;
        background-color: #161616;
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 6px 24px rgba(0,0,0,0.65);
        border: 1px solid #2c2c2c;
    }}
    .header {{
        background: linear-gradient(135deg, #000000 0%, #1c1c1c 100%);
        padding: 22px 28px;
        border-bottom: 2px solid #333333;
    }}
    .header h1 {{
        margin: 0 0 6px 0;
        font-size: 22px;
        color: #ffffff;
        letter-spacing: 0.4px;
    }}
    .header p {{
        margin: 0;
        color: #b5bac1;
        font-size: 14px;
    }}
    .meta-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 12px;
        background-color: #111111;
        padding: 16px 28px;
        border-bottom: 1px solid #2c2c2c;
        font-size: 13px;
    }}
    .meta-item span {{
        display: block;
        color: #949ba4;
        font-size: 11px;
        text-transform: uppercase;
        margin-bottom: 3px;
    }}
    .chat-log {{
        padding: 20px 28px;
    }}
    .message {{
        display: flex;
        align-items: flex-start;
        padding: 10px 0;
        border-bottom: 1px solid #242424;
    }}
    .message:last-child {{
        border-bottom: none;
    }}
    .avatar {{
        width: 40px;
        height: 40px;
        border-radius: 50%;
        margin-right: 14px;
        object-fit: cover;
        background-color: #0b0b0b;
    }}
    .msg-body {{
        flex: 1;
        min-width: 0;
    }}
    .msg-header {{
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 4px;
    }}
    .author {{
        font-weight: 600;
        color: #ffffff;
        font-size: 15px;
    }}
    .bot-badge {{
        background-color: #5865f2;
        color: #ffffff;
        font-size: 10px;
        font-weight: 700;
        padding: 2px 5px;
        border-radius: 4px;
    }}
    .timestamp {{
        color: #949ba4;
        font-size: 12px;
    }}
    .msg-text {{
        line-height: 1.45;
        word-wrap: break-word;
        font-size: 14.5px;
    }}
    .muted {{
        color: #949ba4;
        font-style: italic;
    }}
    .discord-embed {{
        background-color: #111111;
        border-left: 4px solid #3a3a3a;
        border-radius: 4px;
        padding: 10px 14px;
        margin-top: 8px;
        max-width: 560px;
    }}
    .embed-title {{
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 6px;
        font-size: 14px;
    }}
    .embed-desc {{
        font-size: 13.5px;
        color: #dbdee1;
        margin-bottom: 8px;
    }}
    .embed-field {{
        margin-top: 6px;
        font-size: 13px;
    }}
    .embed-field strong {{
        color: #ffffff;
        display: block;
        margin-bottom: 2px;
    }}
    .attachment {{
        margin-top: 6px;
        font-size: 13px;
    }}
    .attachment a {{
        color: #00a8fc;
        text-decoration: none;
    }}
    .attachment a:hover {{
        text-decoration: underline;
    }}
    .footer {{
        text-align: center;
        padding: 14px;
        font-size: 12px;
        color: #949ba4;
        background-color: #111111;
        border-top: 1px solid #2c2c2c;
    }}
</style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>1HP Productions — Ticket Transcript</h1>
        <p>Channel: #{html.escape(channel.name)} • Category: {html.escape(ticket_type)}</p>
    </div>
    <div class="meta-grid">
        <div class="meta-item"><span>Opened By</span>{opener_display}</div>
        <div class="meta-item"><span>Closed By</span>{closed_by_display}</div>
        <div class="meta-item"><span>Closed At</span>{closed_at}</div>
        <div class="meta-item"><span>Total Messages</span>{len(messages)}</div>
    </div>
    <div class="chat-log">
        {messages_block}
    </div>
    <div class="footer">
        Generated automatically by 1HP Productions Ticket System
    </div>
</div>
</body>
</html>"""


# ==========================================
# 1. TICKET SYSTEM VIEWS & MODALS
# ==========================================
class TicketReasonModal(discord.ui.Modal):
    def __init__(self, ticket_type: str):
        super().__init__(title=f"{ticket_type[:35]} - Support Form")
        self.ticket_type = ticket_type

        self.reason_input = discord.ui.TextInput(
            label="How can we help?",
            style=discord.TextStyle.paragraph,
            placeholder="Please describe your inquiry, perk claim, affiliation, or management report in detail...",
            required=True,
            min_length=5,
            max_length=1000,
        )
        self.add_item(self.reason_input)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        user = interaction.user

        if user.id in load_blacklist():
            await interaction.followup.send(
                "You are currently blacklisted from opening tickets.", ephemeral=True
            )
            return

        existing_ticket = get_user_open_ticket(guild, user.id)
        if existing_ticket:
            await interaction.followup.send(
                f"You already have an open ticket: {existing_ticket.mention}. "
                "Please close your current ticket before opening a new one.",
                ephemeral=True,
            )
            return

        is_management_ticket = self.ticket_type == "Management Support"
        target_category_id = (
            MANAGEMENT_ASSISTANCE_CATEGORY_ID
            if is_management_ticket
            else GENERAL_ASSISTANCE_CATEGORY_ID
        )
        fetched_channel = guild.get_channel(target_category_id)
        category = (
            fetched_channel
            if isinstance(fetched_channel, discord.CategoryChannel)
            else None
        )

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                attach_files=True,
                embed_links=True,
            ),
            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                manage_channels=True,
                read_message_history=True,
            ),
        }

        admin_role = guild.get_role(ADMIN_ROLE_ID)
        support_role = guild.get_role(SUPPORT_ROLE_ID)

        if admin_role:
            overwrites[admin_role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_messages=True,
            )

        if not is_management_ticket and support_role:
            overwrites[support_role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_messages=True,
            )

        prefix = "mgmt" if is_management_ticket else self.ticket_type.split()[0].lower()
        clean_username = "".join(c for c in user.name.lower() if c.isalnum()) or "user"
        channel_name = f"{prefix}-{clean_username}"

        ticket_channel = await guild.create_text_channel(
            name=channel_name,
            category=category,
            overwrites=overwrites,
            topic=f"Ticket Owner ID: {user.id} | Category: {self.ticket_type}",
        )

        ticket_embed = discord.Embed(
            title=f"1HP Productions Support — {self.ticket_type}",
            description=(
                f"Welcome {user.mention}!\n\n"
                "**The 1HP Productions Staff Team will assist you shortly.**\n"
                "Please share any additional screenshots, clips, or details below while we review your ticket."
            ),
            color=BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        ticket_embed.add_field(
            name="Category", value=f"`{self.ticket_type}`", inline=True
        )
        ticket_embed.add_field(
            name="Opened By", value=f"{user.mention} (`{user.id}`)", inline=True
        )
        ticket_embed.add_field(
            name="How Can We Help?",
            value=f"```{self.reason_input.value}```",
            inline=False,
        )
        ticket_embed.set_footer(text="1HP Productions • Use /add or /remove to manage players")

        ping_parts = [user.mention]
        if is_management_ticket and admin_role:
            ping_parts.append(admin_role.mention)
        elif not is_management_ticket and support_role:
            ping_parts.append(support_role.mention)
        elif admin_role:
            ping_parts.append(admin_role.mention)

        await ticket_channel.send(
            content=" | ".join(ping_parts), embed=ticket_embed, view=TicketControlView()
        )

        await interaction.followup.send(
            f"Your ticket has been created: {ticket_channel.mention}", ephemeral=True
        )


class TicketControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Close Ticket",
        style=discord.ButtonStyle.danger,
        emoji="🔒",
        custom_id="1hp_close_ticket_btn",
    )
    async def close_ticket(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()

        channel = interaction.channel
        guild = interaction.guild
        closer = interaction.user

        opener = None
        ticket_type = "Support Ticket"
        if channel.topic and "Ticket Owner ID:" in channel.topic:
            try:
                parts = channel.topic.split("|")
                owner_id = int(parts[0].replace("Ticket Owner ID:", "").strip())
                opener = guild.get_member(owner_id)
                if opener is None:
                    try:
                        opener = await guild.fetch_member(owner_id)
                    except discord.NotFound:
                        opener = await self.bot_fetch_user(interaction.client, owner_id)
                if len(parts) > 1:
                    ticket_type = parts[1].replace("Category:", "").strip()
            except ValueError:
                pass

        history_messages = [
            msg async for msg in channel.history(limit=None, oldest_first=True)
        ]
        html_content = build_html_transcript(
            channel=channel,
            ticket_type=ticket_type,
            opener=opener,
            closed_by=closer,
            messages=history_messages,
        )
        filename = f"transcript-{channel.name}.html"

        log_channel = guild.get_channel(TRANSCRIPT_CHANNEL_ID)
        log_embed = discord.Embed(
            title="Ticket Closed & HTML Transcript Saved",
            color=BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        log_embed.add_field(name="Ticket", value=f"`#{channel.name}`", inline=True)
        log_embed.add_field(name="Category", value=f"`{ticket_type}`", inline=True)
        log_embed.add_field(
            name="Opened By",
            value=opener.mention if opener else "Unknown User",
            inline=True,
        )
        log_embed.add_field(name="Closed By", value=closer.mention, inline=True)

        if log_channel:
            log_file = discord.File(
                io.BytesIO(html_content.encode("utf-8")), filename=filename
            )
            await log_channel.send(embed=log_embed, file=log_file)

        recipients = []
        if opener:
            recipients.append(opener)
        if closer and (not opener or closer.id != opener.id):
            recipients.append(closer)

        failed_dm_mentions = []
        for person in recipients:
            try:
                member_target = guild.get_member(person.id) or person
                dm_embed = discord.Embed(
                    title="1HP Productions — Ticket Transcript",
                    description=(
                        f"Ticket **#{channel.name}** ({ticket_type}) has been closed.\n"
                        "Download and open the attached `.html` file in any web browser to view the full conversation."
                    ),
                    color=BRAND_COLOR,
                    timestamp=datetime.now(timezone.utc),
                )
                dm_file = discord.File(
                    io.BytesIO(html_content.encode("utf-8")), filename=filename
                )
                await member_target.send(embed=dm_embed, file=dm_file)
            except (discord.Forbidden, discord.HTTPException):
                failed_dm_mentions.append(person.mention)

        in_channel_file = discord.File(
            io.BytesIO(html_content.encode("utf-8")), filename=filename
        )
        close_notice = (
            f"Ticket closed by {closer.mention}. **Download your HTML transcript above**—"
            "this channel will delete in **15 seconds**."
        )
        if failed_dm_mentions:
            close_notice += (
                f"\n*(Could not DM {', '.join(failed_dm_mentions)} due to Discord privacy settings, "
                "so your copy is attached right here.)*"
            )

        await interaction.followup.send(content=close_notice, file=in_channel_file)

        await discord.utils.sleep_until(
            datetime.fromtimestamp(
                datetime.now(timezone.utc).timestamp() + 15, tz=timezone.utc
            )
        )
        await channel.delete(reason=f"Ticket closed by {closer}")

    async def bot_fetch_user(self, client: discord.Client, user_id: int):
        try:
            return await client.fetch_user(user_id)
        except discord.NotFound:
            return None


class TicketCategorySelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="General Questions & Concerns",
                description="Ask a question or get general assistance from our team.",
                emoji="❓",
            ),
            discord.SelectOption(
                label="Claiming Perks",
                description="Claim supporter, donor, or reward perks.",
                emoji="🎁",
            ),
            discord.SelectOption(
                label="Affiliation Request",
                description="Apply to partner or affiliate with 1HP Productions.",
                emoji="🤝",
            ),
            discord.SelectOption(
                label="Management Support",
                description="Serious inquiries, staff reports, ban appeals, or escalations for Community Management.",
                emoji="🛡️",
            ),
        ]
        super().__init__(
            placeholder="Select the ticket option that best describes your inquiry...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="1hp_ticket_category_select",
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id in load_blacklist():
            await interaction.response.send_message(
                "You are blacklisted from opening support tickets.", ephemeral=True
            )
            return

        existing_ticket = get_user_open_ticket(interaction.guild, interaction.user.id)
        if existing_ticket:
            await interaction.response.send_message(
                f"You already have an active ticket open: {existing_ticket.mention}.\n"
                "You may only open **one ticket at a time**—please use or close your existing ticket first.",
                ephemeral=True,
            )
            return

        selected_category = self.values[0]
        await interaction.response.send_modal(TicketReasonModal(selected_category))


class AssistancePanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketCategorySelect())


# ==========================================
# 2. SELF-ROLES DROPDOWN PANEL
# ==========================================
SELF_ROLE_CONFIG = {
    "community": (COMMUNITY_PING_ROLE_ID, "Community Ping"),
    "giveaway": (GIVEAWAY_PING_ROLE_ID, "Giveaway Ping"),
    "qotd": (QOTD_PING_ROLE_ID, "Question of the Day Ping"),
    "chat_revive": (CHAT_REVIVE_PING_ROLE_ID, "Chat Revive Ping"),
}


class SelfRoleSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Community Ping",
                value="community",
                description="Receive server announcements and community shout notifications.",
                emoji="📣",
            ),
            discord.SelectOption(
                label="Giveaway Ping",
                value="giveaway",
                description="Receive notifications for giveaways and special events.",
                emoji="🎁",
            ),
            discord.SelectOption(
                label="Question of the Day Ping",
                value="qotd",
                description="Receive daily Question of the Day notifications.",
                emoji="❓",
            ),
            discord.SelectOption(
                label="Chat Revive Ping",
                value="chat_revive",
                description="Receive notifications when chat engagement events start.",
                emoji="💬",
            ),
        ]
        super().__init__(
            placeholder="Select notification roles to add or remove...",
            min_values=1,
            max_values=len(options),
            options=options,
            custom_id="1hp_self_roles_dropdown",
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        member = interaction.user
        guild = interaction.guild

        added_roles = []
        removed_roles = []

        for key in self.values:
            role_id, _ = SELF_ROLE_CONFIG[key]
            role = guild.get_role(role_id)
            if not role:
                continue
            try:
                if role in member.roles:
                    await member.remove_roles(role, reason="1HP Self-Role Toggle")
                    removed_roles.append(role.mention)
                else:
                    await member.add_roles(role, reason="1HP Self-Role Toggle")
                    added_roles.append(role.mention)
            except (discord.Forbidden, discord.HTTPException):
                await interaction.followup.send(
                    "I do not have permission to assign one or more of those roles. "
                    "Please make sure my bot role is positioned above the ping roles.",
                    ephemeral=True,
                )
                return

        response_lines = []
        if added_roles:
            response_lines.append(f"**Added:** {', '.join(added_roles)}")
        if removed_roles:
            response_lines.append(f"**Removed:** {', '.join(removed_roles)}")

        await interaction.followup.send(
            "\n".join(response_lines) if response_lines else "No roles were updated.",
            ephemeral=True,
        )


class SelfRolesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelfRoleSelect())


# ==========================================
# 3. GIVEAWAY SYSTEM (PERSISTENT BUTTON + ENGINE)
# ==========================================
def build_giveaway_embed(
    gw: dict,
    ended: bool = False,
    winners_mentions: list[str] | None = None,
    voided: bool = False,
    void_reason: str = "",
) -> discord.Embed:
    entries_count = len(gw.get("entries", []))
    end_ts = int(gw["end_timestamp"])
    winners_count = gw["winners_count"]

    if voided:
        embed = discord.Embed(
            title=f"🚫 GIVEAWAY VOIDED — {gw['prize']}",
            description=(
                "This giveaway has been **cancelled and voided** by management. No winner will be selected.\n\n"
                f"**Prize:** ~~{gw['prize']}~~\n"
                f"**Hosted By:** {gw['hosted_by']}\n"
                f"**Void Reason:** {void_reason}\n"
                f"**Entries at Cancellation:** `{entries_count}`"
            ),
            color=BRAND_COLOR,
        )
    elif ended:
        winner_text = ", ".join(winners_mentions) if winners_mentions else "No valid entries"
        embed = discord.Embed(
            title=f"🎉 GIVEAWAY ENDED — {gw['prize']}",
            description=(
                f"**Winner(s):** {winner_text}\n"
                f"**Hosted By:** {gw['hosted_by']}\n"
                f"**Requirements:** {gw['requirements']}\n"
                f"**Total Entries:** `{entries_count}`\n"
                f"**Ended:** <t:{end_ts}:R> (<t:{end_ts}:f>)"
            ),
            color=0x57F287 if winners_mentions else 0x7F8C8D,
        )
    else:
        embed = discord.Embed(
            title=f"🎉 1HP PRODUCTIONS GIVEAWAY — {gw['prize']}",
            description=(
                "Click the **Enter Giveaway** button below to submit your entry!\n\n"
                f"**Prize:** {gw['prize']}\n"
                f"**Winners:** `{winners_count}`\n"
                f"**Hosted By:** {gw['hosted_by']}\n"
                f"**Requirements:** {gw['requirements']}\n"
                f"**Ends:** <t:{end_ts}:R> (<t:{end_ts}:f>)\n"
                f"**Total Entries:** `{entries_count}`"
            ),
            color=BRAND_COLOR,
        )

    embed.set_footer(text=f"Giveaway ID: {gw['giveaway_id']} • 1HP Productions")
    return embed


class GiveawayEntryView(discord.ui.View):
    def __init__(self, giveaway_id: str, entry_count: int = 0, disabled: bool = False):
        super().__init__(timeout=None)
        self.giveaway_id = giveaway_id

        btn = discord.ui.Button(
            label=f"Enter Giveaway ({entry_count} Entries)",
            style=discord.ButtonStyle.success if not disabled else discord.ButtonStyle.secondary,
            emoji="🎉",
            custom_id=f"1hp_gw_enter_{giveaway_id}",
            disabled=disabled,
        )
        btn.callback = self.handle_entry
        self.add_item(btn)

    async def handle_entry(self, interaction: discord.Interaction):
        giveaways = load_giveaways()
        gw = giveaways.get(self.giveaway_id)

        if not gw or gw.get("voided"):
            await interaction.response.send_message(
                "This giveaway has been voided.", ephemeral=True
            )
            return

        if gw.get("ended"):
            await interaction.response.send_message(
                "This giveaway has already ended.", ephemeral=True
            )
            return

        user_id = interaction.user.id
        entries: list[int] = gw.get("entries", [])

        if user_id in entries:
            entries.remove(user_id)
            status_msg = "Your entry has been **removed** from this giveaway."
        else:
            entries.append(user_id)
            status_msg = "You have **entered** the giveaway! Good luck!"

        gw["entries"] = entries
        giveaways[self.giveaway_id] = gw
        save_giveaways(giveaways)

        updated_embed = build_giveaway_embed(gw, ended=False)
        if os.path.exists(COMMUNITY_BANNER_FILENAME):
            updated_embed.set_image(url=f"attachment://{COMMUNITY_BANNER_FILENAME}")

        updated_view = GiveawayEntryView(
            giveaway_id=self.giveaway_id, entry_count=len(entries), disabled=False
        )
        await interaction.response.edit_message(embed=updated_embed, view=updated_view)
        await interaction.followup.send(status_msg, ephemeral=True)


async def finalize_giveaway(bot_client: commands.Bot, giveaway_id: str) -> None:
    giveaways = load_giveaways()
    gw = giveaways.get(giveaway_id)
    if not gw or gw.get("ended") or gw.get("voided"):
        return

    gw["ended"] = True
    entries: list[int] = gw.get("entries", [])
    winners_count = min(gw["winners_count"], len(entries))

    chosen_ids = random.sample(entries, winners_count) if winners_count > 0 else []
    gw["winners"] = chosen_ids
    giveaways[giveaway_id] = gw
    save_giveaways(giveaways)

    channel = bot_client.get_channel(gw["channel_id"])
    if not channel:
        return

    winners_mentions = [f"<@{uid}>" for uid in chosen_ids]
    ended_embed = build_giveaway_embed(gw, ended=True, winners_mentions=winners_mentions)
    if os.path.exists(COMMUNITY_BANNER_FILENAME):
        ended_embed.set_image(url=f"attachment://{COMMUNITY_BANNER_FILENAME}")

    disabled_view = GiveawayEntryView(
        giveaway_id=giveaway_id, entry_count=len(entries), disabled=True
    )

    try:
        msg = await channel.fetch_message(gw["message_id"])
        await msg.edit(embed=ended_embed, view=disabled_view)
    except (discord.NotFound, discord.HTTPException):
        pass

    if winners_mentions:
        await channel.send(
            f"🎉 Congratulations {', '.join(winners_mentions)}! You won **{gw['prize']}** "
            f"(Giveaway ID: `{giveaway_id}`)! Hosted by {gw['hosted_by']}."
        )
    else:
        await channel.send(
            f"Giveaway `{giveaway_id}` (**{gw['prize']}**) ended with **0** entries, so no winner was selected."
        )


# ==========================================
# 4. BLACKJACK INTERACTIVE VIEW
# ==========================================
def calculate_hand(cards: list[int]) -> int:
    total = sum(cards)
    aces = cards.count(11)
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


def draw_card() -> int:
    deck = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11]
    return random.choice(deck)


class BlackjackView(discord.ui.View):
    def __init__(self, player_id: int, bet: int, player_cards: list[int], dealer_cards: list[int]):
        super().__init__(timeout=120)
        self.player_id = player_id
        self.bet = bet
        self.player_cards = player_cards
        self.dealer_cards = dealer_cards
        self.finished = False

    def build_embed(self, reveal_dealer: bool = False, status_text: str = "") -> discord.Embed:
        p_total = calculate_hand(self.player_cards)
        if reveal_dealer:
            d_total = calculate_hand(self.dealer_cards)
            dealer_display = f"{self.dealer_cards} (**{d_total}**)"
        else:
            dealer_display = f"[{self.dealer_cards[0]}, ?]"

        embed = discord.Embed(
            title="🃏 1HP Productions Casino — Blackjack",
            description=(
                f"**Wager:** 💰 `${self.bet:,}` Dollars\n\n"
                f"**Your Hand:** {self.player_cards} (**{p_total}**)\n"
                f"**Dealer Hand:** {dealer_display}"
            ),
            color=BRAND_COLOR,
        )
        if status_text:
            embed.add_field(name="Result", value=status_text, inline=False)
        return embed

    async def on_timeout(self):
        if not self.finished:
            self.finished = True
            ACTIVE_MINIGAME_USERS.discard(self.player_id)

    @discord.ui.button(label="Hit", style=discord.ButtonStyle.primary, emoji="🃏")
    async def hit_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.player_id:
            await interaction.response.send_message("This is not your Blackjack table.", ephemeral=True)
            return

        self.player_cards.append(draw_card())
        p_total = calculate_hand(self.player_cards)

        if p_total > 21:
            self.finished = True
            ACTIVE_MINIGAME_USERS.discard(self.player_id)
            for item in self.children:
                item.disabled = True
            embed = self.build_embed(
                reveal_dealer=True,
                status_text=f"💥 **Bust!** You went over 21 and lost 💰 `${self.bet:,}` Dollars.",
            )
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            embed = self.build_embed(reveal_dealer=False)
            await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Stand", style=discord.ButtonStyle.success, emoji="🛑")
    async def stand_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.player_id:
            await interaction.response.send_message("This is not your Blackjack table.", ephemeral=True)
            return

        self.finished = True
        ACTIVE_MINIGAME_USERS.discard(self.player_id)
        for item in self.children:
            item.disabled = True

        while calculate_hand(self.dealer_cards) < 17:
            self.dealer_cards.append(draw_card())

        p_total = calculate_hand(self.player_cards)
        d_total = calculate_hand(self.dealer_cards)
        eco_user = get_eco_user(self.player_id)

        if d_total > 21 or p_total > d_total:
            payout = self.bet * 2
            eco_user["cash"] += payout
            update_eco_user(self.player_id, eco_user)
            result = f"🎉 **You Win!** You beat the dealer and won 💰 `${payout:,}` Dollars!"
        elif p_total == d_total:
            eco_user["cash"] += self.bet
            update_eco_user(self.player_id, eco_user)
            result = f"🤝 **Push (Tie)!** Your 💰 `${self.bet:,}` Dollars wager has been returned."
        else:
            result = f"💀 **Dealer Wins!** You lost 💰 `${self.bet:,}` Dollars."

        embed = self.build_embed(reveal_dealer=True, status_text=result)
        await interaction.response.edit_message(embed=embed, view=self)


# ==========================================
# 5. BEAST BATTLE CHALLENGE VIEW (0.5x - 3x BET MATCHING)
# ==========================================
class BeastChallengeView(discord.ui.View):
    def __init__(
        self,
        challenger_id: int,
        opponent_id: int,
        challenger_animal: str,
        challenger_bet: int,
        biome_map: str,
    ):
        super().__init__(timeout=180)
        self.challenger_id = challenger_id
        self.opponent_id = opponent_id
        self.challenger_animal = challenger_animal
        self.challenger_bet = challenger_bet
        self.biome_map = biome_map

        self.opponent_animal: str | None = None
        self.opponent_bet: int = 0
        self.challenger_confirmed = False
        self.opponent_confirmed = False
        self.resolved = False

    def is_valid_bet(self, opp_bet: int) -> bool:
        if self.challenger_bet == 0:
            return opp_bet == 0
        if opp_bet <= 0:
            return False
        min_allowed = max(1, int(self.challenger_bet * 0.5))
        max_allowed = int(self.challenger_bet * 3.0)
        return min_allowed <= opp_bet <= max_allowed

    def build_lobby_embed(self) -> discord.Embed:
        bet_info = (
            f"💰 `${self.challenger_bet:,}` Dollars (Opponent must bet between **${max(1, int(self.challenger_bet * 0.5)):,}** and **${int(self.challenger_bet * 3):,}**)"
            if self.challenger_bet > 0
            else "Friendly Battle (`$0` Wager)"
        )
        opp_animal_status = "✅ Animal Selected *(Hidden until battle!)*" if self.opponent_animal else "⏳ Waiting for Opponent to pick Beast & Bet..."
        opp_bet_display = f"💰 `${self.opponent_bet:,}`" if self.opponent_animal else "Pending"

        embed = discord.Embed(
            title="⚔️ 1HP Productions — Beast Battle Arena",
            description=(
                f"**Arena Map:** 🌍 `{self.biome_map}` *(+5% Power Boost to native beasts!)*\n"
                f"**Challenger:** <@{self.challenger_id}> — Animal: ✅ *Hidden* | Confirmed: {'✅' if self.challenger_confirmed else '❌'}\n"
                f"**Opponent:** <@{self.opponent_id}> — {opp_animal_status} | Confirmed: {'✅' if self.opponent_confirmed else '❌'}\n\n"
                f"**Wager Rule:** {bet_info}\n"
                f"**Challenger Bet:** 💰 `${self.challenger_bet:,}` • **Opponent Bet:** {opp_bet_display}\n\n"
                "*Both players must select their beast and press **Confirm Battle** to start!*"
            ),
            color=BRAND_COLOR,
        )
        return embed

    async def on_timeout(self):
        if not self.resolved:
            self.resolved = True
            ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
            ACTIVE_MINIGAME_USERS.discard(self.opponent_id)

    @discord.ui.button(label="Select Beast & Bet (Opponent)", style=discord.ButtonStyle.primary, emoji="🦁")
    async def select_opponent_beast(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent_id:
            await interaction.response.send_message(
                "Only the challenged opponent can use this button.", ephemeral=True
            )
            return
        if self.resolved:
            await interaction.response.send_message("This battle is already over.", ephemeral=True)
            return

        opp_eco = get_eco_user(self.opponent_id)
        await interaction.response.send_modal(
            OpponentBeastModal(self, opp_eco.get("animals", ["Chicken"]))
        )

    @discord.ui.button(label="Confirm Battle", style=discord.ButtonStyle.success, emoji="⚔️")
    async def confirm_battle(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id not in (self.challenger_id, self.opponent_id):
            await interaction.response.send_message("You are not part of this battle.", ephemeral=True)
            return
        if self.resolved:
            await interaction.response.send_message("This battle is already over.", ephemeral=True)
            return

        if interaction.user.id == self.challenger_id:
            self.challenger_confirmed = True
        else:
            if not self.opponent_animal:
                await interaction.response.send_message(
                    "Please click **Select Beast & Bet (Opponent)** first!", ephemeral=True
                )
                return
            self.opponent_confirmed = True

        if not (self.challenger_confirmed and self.opponent_confirmed):
            await interaction.response.edit_message(embed=self.build_lobby_embed(), view=self)
            return

        self.resolved = True
        for item in self.children:
            item.disabled = True

        c_eco = get_eco_user(self.challenger_id)
        o_eco = get_eco_user(self.opponent_id)

        if c_eco["cash"] < self.challenger_bet or o_eco["cash"] < self.opponent_bet:
            ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
            ACTIVE_MINIGAME_USERS.discard(self.opponent_id)
            await interaction.response.edit_message(
                content="❌ Battle cancelled because one player no longer has enough cash in hand for the bet.",
                embed=None,
                view=self,
            )
            return

        now_ts = int(datetime.now(timezone.utc).timestamp())
        c_eco["cash"] -= self.challenger_bet
        o_eco["cash"] -= self.opponent_bet
        c_eco["last_battle_ts"] = now_ts
        o_eco["last_battle_ts"] = now_ts
        c_eco["opponent_cooldowns"][str(self.opponent_id)] = now_ts
        o_eco["opponent_cooldowns"][str(self.challenger_id)] = now_ts
        c_eco["last_eco_active_ts"] = now_ts
        o_eco["last_eco_active_ts"] = now_ts

        c_info = ANIMALS[self.challenger_animal]
        o_info = ANIMALS[self.opponent_animal]

        c_power = float(c_info["power"])
        o_power = float(o_info["power"])

        c_biome_boost = self.biome_map in c_info["biomes"]
        o_biome_boost = self.biome_map in o_info["biomes"]
        if c_biome_boost:
            c_power *= 1.05
        if o_biome_boost:
            o_power *= 1.05

        tier_diff = c_info["tier"] - o_info["tier"]
        if abs(tier_diff) >= 3:
            c_win_prob = 0.97 if tier_diff > 0 else 0.03
        else:
            tier_bonus = 1.0 + (tier_diff * 0.25)
            weighted_c = max(1.0, c_power * max(0.35, tier_bonus))
            weighted_o = max(1.0, o_power)
            c_win_prob = min(0.92, max(0.08, weighted_c / (weighted_c + weighted_o)))

        challenger_won = random.random() < c_win_prob
        winner_id = self.challenger_id if challenger_won else self.opponent_id
        loser_id = self.opponent_id if challenger_won else self.challenger_id
        winner_animal = self.challenger_animal if challenger_won else self.opponent_animal
        loser_animal = self.opponent_animal if challenger_won else self.challenger_animal

        w_eco = c_eco if challenger_won else o_eco
        l_eco = o_eco if challenger_won else c_eco

        total_pot = self.challenger_bet + self.opponent_bet
        w_eco["cash"] += total_pot
        w_eco["crowns"] += 1
        w_eco["beast_wins"] += 1
        w_eco["beast_loss_streak"] = 0

        l_eco["beast_loss_streak"] += 1
        crown_penalty_text = ""
        if l_eco["beast_loss_streak"] >= 3:
            l_eco["beast_loss_streak"] = 0
            if l_eco["crowns"] > 0:
                l_eco["crowns"] = max(0, l_eco["crowns"] - 1)
                crown_penalty_text = "\n💔 **3 Losses in a Row!** The loser lost **1 👑 Crown**!"
            else:
                crown_penalty_text = "\n💔 **3 Losses in a Row!** (Crowns remain at **0 👑**)"

        update_eco_user(self.challenger_id, c_eco)
        update_eco_user(self.opponent_id, o_eco)

        ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
        ACTIVE_MINIGAME_USERS.discard(self.opponent_id)

        guild = interaction.guild
        w_member = guild.get_member(winner_id)
        tier_upgrade_msg = ""
        if w_member:
            new_tier = await sync_beast_tier_roles(w_member, w_eco)
            if new_tier:
                tier_upgrade_msg = f"\n🏅 <@{winner_id}> unlocked the **{new_tier}** role!"

        meme_line = random.choice(BATTLE_MEMES).format(
            winner=f"**{winner_animal}** (<@{winner_id}>)",
            loser=f"**{loser_animal}** (<@{loser_id}>)",
        )

        result_embed = discord.Embed(
            title="🏆 BEAST BATTLE RESULTS — 1HP Productions",
            description=(
                f"**Arena Map:** 🌍 `{self.biome_map}`\n\n"
                f"**Challenger (<@{self.challenger_id}>):** `{self.challenger_animal}` "
                f"(Power: `{c_info['power']}`{' +5% Map Boost' if c_biome_boost else ''}) — Win Odds: `{int(c_win_prob * 100)}%`\n"
                f"**Opponent (<@{self.opponent_id}>):** `{self.opponent_animal}` "
                f"(Power: `{o_info['power']}`{' +5% Map Boost' if o_biome_boost else ''}) — Win Odds: `{int((1 - c_win_prob) * 100)}%`\n\n"
                f"💥 {meme_line}\n\n"
                f"👑 **Winner:** <@{winner_id}> (+1 👑 Crown"
                f"{f' & 💰 `${total_pot:,}` Dollars' if total_pot > 0 else ''})"
                f"{crown_penalty_text}{tier_upgrade_msg}"
            ),
            color=BRAND_COLOR,
        )
        await interaction.response.edit_message(embed=result_embed, view=self)

    @discord.ui.button(label="Cancel Battle", style=discord.ButtonStyle.danger, emoji="✖️")
    async def cancel_battle(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id not in (self.challenger_id, self.opponent_id):
            await interaction.response.send_message("Only battle participants can cancel.", ephemeral=True)
            return
        if self.resolved:
            await interaction.response.send_message("The battle has already started!", ephemeral=True)
            return

        self.resolved = True
        ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
        ACTIVE_MINIGAME_USERS.discard(self.opponent_id)
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            content=f"🚫 Beast Battle cancelled by {interaction.user.mention}.",
            embed=None,
            view=self,
        )


class OpponentBeastModal(discord.ui.Modal):
    def __init__(self, challenge_view: BeastChallengeView, owned_animals: list[str]):
        super().__init__(title="Enter Your Beast & Wager")
        self.challenge_view = challenge_view
        self.owned_animals = owned_animals

        sample_list = ", ".join(owned_animals[:5])
        self.animal_input = discord.ui.TextInput(
            label="Beast Name (from your inventory)",
            placeholder=f"e.g. {sample_list}",
            required=True,
            max_length=50,
        )
        self.bet_input = discord.ui.TextInput(
            label=f"Your Bet (${max(1, int(challenge_view.challenger_bet * 0.5)):,} - ${int(challenge_view.challenger_bet * 3):,})"
            if challenge_view.challenger_bet > 0
            else "Bet Amount (Enter 0 for Friendly Match)",
            placeholder="0" if challenge_view.challenger_bet == 0 else str(challenge_view.challenger_bet),
            required=True,
            max_length=15,
        )
        self.add_item(self.animal_input)
        self.add_item(self.bet_input)

    async def on_submit(self, interaction: discord.Interaction):
        chosen_raw = self.animal_input.value.strip().lower()
        matched_animal = next(
            (a for a in self.owned_animals if a.lower() == chosen_raw), None
        )
        if not matched_animal:
            await interaction.response.send_message(
                f"You do not own `{self.animal_input.value}`. Check `/beast inventory` for your beasts.",
                ephemeral=True,
            )
            return

        try:
            opp_bet = int(self.bet_input.value.replace(",", "").replace("$", "").strip())
        except ValueError:
            await interaction.response.send_message("Please enter a valid whole number for your bet.", ephemeral=True)
            return

        if not self.challenge_view.is_valid_bet(opp_bet):
            min_b = max(1, int(self.challenge_view.challenger_bet * 0.5))
            max_b = int(self.challenge_view.challenger_bet * 3)
            await interaction.response.send_message(
                f"Your bet must match the **0.5x – 3x rule** (`${min_b:,}` to `${max_b:,}` Dollars).",
                ephemeral=True,
            )
            return

        opp_eco = get_eco_user(interaction.user.id)
        if opp_eco["cash"] < opp_bet:
            await interaction.response.send_message(
                f"You only have 💰 `${opp_eco['cash']:,}` in cash. Withdraw funds first with `/withdraw`.",
                ephemeral=True,
            )
            return

        self.challenge_view.opponent_animal = matched_animal
        self.challenge_view.opponent_bet = opp_bet
        await interaction.response.edit_message(
            embed=self.challenge_view.build_lobby_embed(), view=self.challenge_view
        )


# ==========================================
# 6. SUDDEN DEATH 50/50 VIEW
# ==========================================
class SuddenDeathView(discord.ui.View):
    def __init__(self, challenger_id: int, opponent_id: int, bet: int):
        super().__init__(timeout=120)
        self.challenger_id = challenger_id
        self.opponent_id = opponent_id
        self.bet = bet
        self.done = False

    async def on_timeout(self):
        if not self.done:
            self.done = True
            ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
            ACTIVE_MINIGAME_USERS.discard(self.opponent_id)

    @discord.ui.button(label="Accept 50/50 Sudden Death", style=discord.ButtonStyle.danger, emoji="💀")
    async def accept_sd(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent_id:
            await interaction.response.send_message("Only the challenged player can accept.", ephemeral=True)
            return
        if self.done:
            return
        self.done = True
        for item in self.children:
            item.disabled = True

        c_eco = get_eco_user(self.challenger_id)
        o_eco = get_eco_user(self.opponent_id)
        if c_eco["cash"] < self.bet or o_eco["cash"] < self.bet:
            ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
            ACTIVE_MINIGAME_USERS.discard(self.opponent_id)
            await interaction.response.edit_message(
                content="❌ Sudden Death cancelled—one player no longer has enough cash.",
                embed=None,
                view=self,
            )
            return

        now_ts = int(datetime.now(timezone.utc).timestamp())
        c_eco["cash"] -= self.bet
        o_eco["cash"] -= self.bet
        c_eco["last_eco_active_ts"] = now_ts
        o_eco["last_eco_active_ts"] = now_ts

        winner_id = random.choice([self.challenger_id, self.opponent_id])
        loser_id = self.opponent_id if winner_id == self.challenger_id else self.challenger_id

        w_eco = c_eco if winner_id == self.challenger_id else o_eco
        pot = self.bet * 2
        w_eco["cash"] += pot

        update_eco_user(self.challenger_id, c_eco)
        update_eco_user(self.opponent_id, o_eco)
        ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
        ACTIVE_MINIGAME_USERS.discard(self.opponent_id)

        embed = discord.Embed(
            title="💀 1HP SUDDEN DEATH — RESULT",
            description=(
                f"**Odds:** Strict `50% / 50%` Coin-Edge\n"
                f"**Winner:** <@{winner_id}> walked away with 💰 `${pot:,}` Dollars!\n"
                f"**Eliminated:** <@{loser_id}>"
            ),
            color=BRAND_COLOR,
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.secondary, emoji="✖️")
    async def decline_sd(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id not in (self.challenger_id, self.opponent_id):
            return
        if self.done:
            return
        self.done = True
        ACTIVE_MINIGAME_USERS.discard(self.challenger_id)
        ACTIVE_MINIGAME_USERS.discard(self.opponent_id)
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            content=f"Sudden Death declined by {interaction.user.mention}.",
            embed=None,
            view=self,
        )


# ==========================================
# 7. BOT CLIENT, EVENTS, BACKGROUND LOOPS & AI RAIDS
# ==========================================
class TicketBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await self.load_extension("bot2")
        self.add_view(AssistancePanelView())
        self.add_view(TicketControlView())
        self.add_view(SelfRolesView())

        giveaways = load_giveaways()
        for gw_id, gw in giveaways.items():
            if not gw.get("ended") and not gw.get("voided"):
                self.add_view(
                    GiveawayEntryView(
                        giveaway_id=gw_id,
                        entry_count=len(gw.get("entries", [])),
                        disabled=False,
                    )
                )

        self.check_giveaways_loop.start()
        self.ai_raid_loop.start()

        guild = discord.Object(id=GUILD_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

        self.tree.clear_commands(guild=None)
        await self.tree.sync(guild=None)

        print(f"Slash commands synced cleanly to guild {GUILD_ID}!")

    @tasks.loop(seconds=10)
    async def check_giveaways_loop(self):
        now_ts = datetime.now(timezone.utc).timestamp()
        giveaways = load_giveaways()
        for gw_id, gw in list(giveaways.items()):
            if not gw.get("ended") and not gw.get("voided") and now_ts >= gw["end_timestamp"]:
                await finalize_giveaway(self, gw_id)

    @check_giveaways_loop.before_loop
    async def before_check_giveaways(self):
        await self.wait_until_ready()

    @tasks.loop(minutes=45)
    async def ai_raid_loop(self):
        """Randomly triggers an AI heist/raid on one Level 5+ active economy user (max 1x per 24h per player)."""
        if random.random() > 0.35:
            return

        guild = self.get_guild(GUILD_ID)
        eco_channel = guild.get_channel(ECONOMY_GAME_CHANNEL_ID) if guild else None
        if not guild or not eco_channel:
            return

        now_ts = int(datetime.now(timezone.utc).timestamp())
        eco = load_economy()
        levels = load_levels()
        eligible_uids = []

        for uid_str, u_eco in eco.items():
            if int(uid_str) in ACTIVE_MINIGAME_USERS:
                continue
            lvl_data = levels.get(uid_str, {"level": 0})
            if lvl_data.get("level", 0) < 5:
                continue
            if now_ts - u_eco.get("last_eco_active_ts", 0) > 172800:
                continue
            if now_ts - u_eco.get("last_ai_raid_ts", 0) < 86400:
                continue
            member = guild.get_member(int(uid_str))
            if not member or member.bot:
                continue
            has_cash = u_eco.get("cash", 0) >= 100
            has_biz = len(u_eco.get("businesses", {})) > 0
            if has_cash or has_biz:
                eligible_uids.append(uid_str)

        if not eligible_uids:
            return

        target_uid = random.choice(eligible_uids)
        target_member = guild.get_member(int(target_uid))
        u_eco = eco[target_uid]
        u_eco["last_ai_raid_ts"] = now_ts

        # 20% AI Success Rate
        ai_succeeded = random.random() < 0.20

        if ai_succeeded:
            owned_biz = list(u_eco.get("businesses", {}).keys())
            if owned_biz and (u_eco.get("cash", 0) < 100 or random.random() < 0.5):
                biz_key = random.choice(owned_biz)
                biz_info = BUSINESSES[biz_key]
                stolen = max(1, int(biz_info["payout"] * 0.05))
                if u_eco["cash"] >= stolen:
                    u_eco["cash"] -= stolen
                else:
                    u_eco["bank"] = max(0, u_eco["bank"] - stolen)
                outcome_text = (
                    f"🚨 **BREACH SUCCESSFUL!** A rogue 1HP Syndicate AI infiltrated your "
                    f"**{biz_info['name']}** and siphoned **5%** of its payout (**💰 `${stolen:,}` Dollars**)!"
                )
            else:
                stolen = max(1, int(u_eco["cash"] * 0.05))
                u_eco["cash"] -= stolen
                outcome_text = (
                    f"🚨 **HEIST SUCCESSFUL!** A rogue 1HP Syndicate AI ambushed your wallet "
                    f"and stole **5%** of your cash (**💰 `${stolen:,}` Dollars**)!"
                )
        else:
            outcome_text = (
                "🛡️ **AI RAID DEFENDED!** A rogue 1HP Syndicate AI attempted to breach your accounts "
                "and businesses, but your security tripped the alarm—**$0** was stolen!"
            )

        eco[target_uid] = u_eco
        save_economy(eco)

        raid_embed = discord.Embed(
            title="🤖 1HP SYNDICATE AI — SECURITY ALERT",
            description=f"{target_member.mention}\n\n{outcome_text}",
            color=BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        await eco_channel.send(content=target_member.mention, embed=raid_embed)

    @ai_raid_loop.before_loop
    async def before_ai_raid(self):
        await self.wait_until_ready()


bot = TicketBot()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print(f"Ticket Banner found: {os.path.exists(BANNER_FILENAME)} ({BANNER_FILENAME})")
    print(f"Infraction Banner found: {os.path.exists(INFRACTION_BANNER_FILENAME)} ({INFRACTION_BANNER_FILENAME})")
    print(f"Community Banner found: {os.path.exists(COMMUNITY_BANNER_FILENAME)} ({COMMUNITY_BANNER_FILENAME})")
    print(f"Self-Roles Banner found: {os.path.exists(SELFROLES_BANNER_FILENAME)} ({SELFROLES_BANNER_FILENAME})")
    print("1HP Productions Bot System is ONLINE.")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild or message.guild.id != GUILD_ID:
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    levels = load_levels()
    uid = str(message.author.id)
    if uid not in levels:
        levels[uid] = {"xp": 0, "level": 0, "last_xp_ts": 0}

    user_lvl = levels[uid]
    if now_ts - user_lvl.get("last_xp_ts", 0) >= 60:
        user_lvl["last_xp_ts"] = now_ts
        user_lvl["xp"] += random.randint(15, 25)

        leveled_up = False
        while user_lvl["xp"] >= xp_required_for_next_level(user_lvl["level"]):
            user_lvl["xp"] -= xp_required_for_next_level(user_lvl["level"])
            user_lvl["level"] += 1
            leveled_up = True

            if user_lvl["level"] % 5 == 0:
                eco_u = get_eco_user(message.author.id)
                eco_u["crowns"] += 1
                update_eco_user(message.author.id, eco_u)

        levels[uid] = user_lvl
        save_levels(levels)

        if leveled_up:
            new_lvl = user_lvl["level"]
            new_role_name = await sync_level_roles(message.author, new_lvl)
            crown_bonus = " and earned **+1 👑 Crown**!" if new_lvl % 5 == 0 else "!"
            role_bonus = f" You unlocked the **{new_role_name}** role!" if new_role_name else ""
            await message.channel.send(
                f"🎉 {message.author.mention} leveled up to **Level {new_lvl}**{crown_bonus}{role_bonus}"
            )

    await bot.process_commands(message)


@bot.event
async def on_member_join(member: discord.Member):
    if member.guild.id != GUILD_ID:
        return

    auto_role = member.guild.get_role(AUTO_JOIN_ROLE_ID)
    if auto_role:
        try:
            await member.add_roles(auto_role, reason="1HP Productions Auto-Role on Join")
        except (discord.Forbidden, discord.HTTPException) as e:
            print(f"Could not assign auto-join role to {member}: {e}")

    member_count = member.guild.member_count

    welcome_channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
    if welcome_channel:
        welcome_text = (
            f"👋 Welcome to **1HP Productions** {member.mention} We're glad you're here! "
            f"We are now at **{member_count} members!**"
        )
        await welcome_channel.send(welcome_text)

    log_channel = member.guild.get_channel(JOIN_LEAVE_LOG_CHANNEL_ID)
    if log_channel:
        log_embed = discord.Embed(
            title="Member Joined",
            description=f"{member.mention} (`{member}` | `{member.id}`) joined the server.\n**New Member Count:** `{member_count}`",
            color=0x2ECC71,
            timestamp=datetime.now(timezone.utc),
        )
        log_embed.set_thumbnail(url=member.display_avatar.url)
        await log_channel.send(embed=log_embed)


@bot.event
async def on_member_remove(member: discord.Member):
    if member.guild.id != GUILD_ID:
        return

    member_count = member.guild.member_count

    log_channel = member.guild.get_channel(JOIN_LEAVE_LOG_CHANNEL_ID)
    if log_channel:
        log_embed = discord.Embed(
            title="Member Left",
            description=f"{member.mention} (`{member}` | `{member.id}`) left the server.\n**New Member Count:** `{member_count}`",
            color=0x990000,
            timestamp=datetime.now(timezone.utc),
        )
        log_embed.set_thumbnail(url=member.display_avatar.url)
        await log_channel.send(embed=log_embed)


# ==========================================
# 8. TICKET SLASH COMMANDS
# ==========================================
def is_ticket_channel(channel: discord.TextChannel) -> bool:
    return bool(channel.topic and "Ticket Owner ID:" in channel.topic)


@bot.tree.command(
    name="setup_tickets",
    description="Post the 1HP Productions Assistance Panel embed in this channel.",
)
@app_commands.default_permissions(administrator=True)
async def setup_tickets(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only Administrators can use this command.", ephemeral=True)
        return

    embed = discord.Embed(
        title="Assistance Panel",
        description=(
            "If you have any questions, concerns, claiming perks, wanting to affiliate, "
            "or need Management Support for serious inquiries, you are at the right place! We're here "
            "to provide you with top-notch support and ensure your experience with us is "
            "exceptional. To ensure a prompt and accurate response, please select the "
            "correct ticket option that best describes your inquiry."
        ),
        color=BRAND_COLOR,
    )

    if os.path.exists(BANNER_FILENAME):
        banner_file = discord.File(BANNER_FILENAME, filename=BANNER_FILENAME)
        embed.set_image(url=f"attachment://{BANNER_FILENAME}")
        await interaction.channel.send(file=banner_file, embed=embed, view=AssistancePanelView())
    else:
        await interaction.channel.send(embed=embed, view=AssistancePanelView())

    await interaction.followup.send("Assistance Panel has been posted!", ephemeral=True)


@bot.tree.command(name="add", description="Add a player to the current ticket channel.")
@app_commands.describe(member="The player you want to add to this ticket")
async def add_user(interaction: discord.Interaction, member: discord.Member):
    if not is_ticket_channel(interaction.channel):
        await interaction.response.send_message("This command can only be used inside an active ticket channel.", ephemeral=True)
        return
    await interaction.channel.set_permissions(
        member, view_channel=True, send_messages=True, read_message_history=True, attach_files=True, embed_links=True
    )
    embed = discord.Embed(description=f"{member.mention} has been added to the ticket by {interaction.user.mention}.", color=BRAND_COLOR)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="remove", description="Remove a player from the current ticket channel.")
@app_commands.describe(member="The player you want to remove from this ticket")
async def remove_user(interaction: discord.Interaction, member: discord.Member):
    if not is_ticket_channel(interaction.channel):
        await interaction.response.send_message("This command can only be used inside an active ticket channel.", ephemeral=True)
        return
    await interaction.channel.set_permissions(member, overwrite=None)
    embed = discord.Embed(description=f"{member.mention} has been removed from the ticket by {interaction.user.mention}.", color=BRAND_COLOR)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="blacklist", description="Blacklist a user from opening tickets.")
@app_commands.describe(member="The user to blacklist", reason="Reason for blacklisting")
async def blacklist_user(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    if not is_staff_or_admin(interaction):
        await interaction.response.send_message("Only Staff or Administrators can blacklist users.", ephemeral=True)
        return
    blacklisted = load_blacklist()
    if member.id in blacklisted:
        await interaction.response.send_message(f"{member.mention} is already blacklisted from tickets.", ephemeral=True)
        return
    blacklisted.append(member.id)
    save_blacklist(blacklisted)
    embed = discord.Embed(
        title="User Blacklisted from Tickets",
        description=f"**User:** {member.mention} (`{member.id}`)\n**Reason:** {reason}\n**By:** {interaction.user.mention}",
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="unblacklist", description="Remove a user from the ticket blacklist.")
@app_commands.describe(member="The user to unblacklist")
async def unblacklist_user(interaction: discord.Interaction, member: discord.Member):
    if not is_staff_or_admin(interaction):
        await interaction.response.send_message("Only Staff or Administrators can unblacklist users.", ephemeral=True)
        return
    blacklisted = load_blacklist()
    if member.id not in blacklisted:
        await interaction.response.send_message(f"{member.mention} is not on the ticket blacklist.", ephemeral=True)
        return
    blacklisted.remove(member.id)
    save_blacklist(blacklisted)
    embed = discord.Embed(
        title="User Removed from Ticket Blacklist",
        description=f"{member.mention} (`{member.id}`) can now open tickets again.",
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="blacklist_list", description="View all users currently blacklisted from tickets.")
async def blacklist_list(interaction: discord.Interaction):
    if not is_staff_or_admin(interaction):
        await interaction.response.send_message("Only Staff or Administrators can view the blacklist.", ephemeral=True)
        return
    blacklisted = load_blacklist()
    if not blacklisted:
        await interaction.response.send_message("No users are currently blacklisted from tickets.", ephemeral=True)
        return
    formatted = "\n".join([f"• <@{uid}> (`{uid}`)" for uid in blacklisted])
    embed = discord.Embed(title="1HP Productions — Ticket Blacklist", description=formatted, color=BRAND_COLOR)
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ==========================================
# 9. STAFF INFRACTION SLASH COMMANDS
# ==========================================
@bot.tree.command(name="infraction", description="Issue a private official staff infraction notice via DM and log it.")
@app_commands.describe(
    staff_member="The staff member receiving the infraction",
    punishment="Select the disciplinary action",
    reasoning="Reason for this infraction",
    notes="Additional notes or instructions (optional)",
)
@app_commands.choices(
    punishment=[
        app_commands.Choice(name="Notice", value="Notice"),
        app_commands.Choice(name="Warning 1", value="Warning 1"),
        app_commands.Choice(name="Warning 2", value="Warning 2"),
        app_commands.Choice(name="Strike 1", value="Strike 1"),
        app_commands.Choice(name="Strike 2", value="Strike 2"),
        app_commands.Choice(name="Demotion", value="Demotion"),
        app_commands.Choice(name="Suspension", value="Suspension"),
        app_commands.Choice(name="Termination", value="Termination"),
    ]
)
async def issue_infraction(
    interaction: discord.Interaction,
    staff_member: discord.Member,
    punishment: app_commands.Choice[str],
    reasoning: str,
    notes: str = "None",
):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("You do not have permission to issue staff infractions.", ephemeral=True)
        return

    all_infractions = load_infractions()
    user_key = str(staff_member.id)
    if user_key not in all_infractions:
        all_infractions[user_key] = []

    case_number = sum(len(records) for records in all_infractions.values()) + 1
    issued_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    record = {
        "case_id": case_number,
        "staff_id": staff_member.id,
        "staff_name": str(staff_member),
        "punishment": punishment.value,
        "reasoning": reasoning,
        "notes": notes,
        "issued_by_id": interaction.user.id,
        "issued_by_name": str(interaction.user),
        "issued_at": issued_at,
        "voided": False,
        "voided_by": None,
        "void_reason": None,
        "voided_at": None,
    }
    all_infractions[user_key].append(record)
    save_infractions(all_infractions)

    infraction_embed = discord.Embed(
        title="1HP Productions — Official Staff Infraction Notice",
        description=(
            "Please be advised that following a formal review by the 1HP Directive Team; "
            "a disciplinary infraction has been logged against your staff account due to "
            "conduct that violates our organizational standards and expectations."
        ),
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    infraction_embed.add_field(name="Staff Member", value=f"{staff_member.mention} (`{staff_member.id}`)", inline=True)
    infraction_embed.add_field(name="Punishment Type", value=f"**{punishment.value}**", inline=True)
    infraction_embed.add_field(name="Case ID", value=f"`#{case_number}`", inline=True)
    infraction_embed.add_field(name="Reasoning", value=f"```{reasoning}```", inline=False)
    infraction_embed.add_field(name="Notes", value=f"```{notes}```", inline=False)
    infraction_embed.set_footer(
        text=f"Issued by {interaction.user} • 1HP Directive Team",
        icon_url=interaction.user.display_avatar.url,
    )

    dm_status = "Delivered via DM"
    try:
        if os.path.exists(INFRACTION_BANNER_FILENAME):
            dm_banner = discord.File(INFRACTION_BANNER_FILENAME, filename=INFRACTION_BANNER_FILENAME)
            infraction_embed.set_image(url=f"attachment://{INFRACTION_BANNER_FILENAME}")
            await staff_member.send(file=dm_banner, embed=infraction_embed)
        else:
            await staff_member.send(embed=infraction_embed)
    except (discord.Forbidden, discord.HTTPException):
        dm_status = "Failed (Staff member has DMs disabled)"

    infraction_log_channel = interaction.guild.get_channel(INFRACTION_LOG_CHANNEL_ID)
    if infraction_log_channel:
        log_embed = infraction_embed.copy()
        log_embed.add_field(name="DM Delivery Status", value=dm_status, inline=False)
        if os.path.exists(INFRACTION_BANNER_FILENAME):
            log_banner = discord.File(INFRACTION_BANNER_FILENAME, filename=INFRACTION_BANNER_FILENAME)
            log_embed.set_image(url=f"attachment://{INFRACTION_BANNER_FILENAME}")
            await infraction_log_channel.send(file=log_banner, embed=log_embed)
        else:
            await infraction_log_channel.send(embed=log_embed)

    await interaction.followup.send(
        f"Infraction **Case #{case_number}** ({punishment.value}) logged for {staff_member.mention}.\n**DM Status:** {dm_status}",
        ephemeral=True,
    )


@bot.tree.command(name="void_infraction", description="Void an invalid staff infraction by Case ID.")
@app_commands.describe(case_id="The Case ID number of the staff infraction to void", reason="Reason for voiding")
async def void_infraction(interaction: discord.Interaction, case_id: int, reason: str = "Voided by management"):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("You do not have permission to void staff infractions.", ephemeral=True)
        return

    all_infractions = load_infractions()
    target_record = None
    target_user_id = None

    for uid, records in all_infractions.items():
        for rec in records:
            if rec.get("case_id") == case_id:
                target_record = rec
                target_user_id = int(uid)
                break
        if target_record:
            break

    if not target_record:
        await interaction.followup.send(f"No infraction found with **Case #{case_id}**.", ephemeral=True)
        return
    if target_record.get("voided"):
        await interaction.followup.send(f"**Case #{case_id}** is already voided.", ephemeral=True)
        return

    target_record["voided"] = True
    target_record["voided_by"] = str(interaction.user)
    target_record["void_reason"] = reason
    target_record["voided_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    save_infractions(all_infractions)

    staff_member = interaction.guild.get_member(target_user_id)
    staff_mention = staff_member.mention if staff_member else f"<@{target_user_id}>"

    void_embed = discord.Embed(
        title="1HP Productions — Staff Infraction Voided",
        description=f"~~**Case #{case_id} — {target_record['punishment']}**~~ has been officially **VOIDED**.",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    void_embed.add_field(name="Staff Member", value=f"{staff_mention} (`{target_user_id}`)", inline=True)
    void_embed.add_field(name="Original Punishment", value=f"~~{target_record['punishment']}~~", inline=True)
    void_embed.add_field(name="Void Reason", value=f"```{reason}```", inline=False)

    if staff_member:
        try:
            await staff_member.send(embed=void_embed)
        except (discord.Forbidden, discord.HTTPException):
            pass

    infraction_log_channel = interaction.guild.get_channel(INFRACTION_LOG_CHANNEL_ID)
    if infraction_log_channel:
        await infraction_log_channel.send(embed=void_embed)

    await interaction.followup.send(f"**Case #{case_id}** for {staff_mention} has been voided.", ephemeral=True)


@bot.tree.command(name="view_infractions", description="View all active and voided infractions for a staff member.")
@app_commands.describe(staff_member="The staff member whose infractions you want to view")
async def view_infractions(interaction: discord.Interaction, staff_member: discord.Member):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("You do not have permission to view staff infractions.", ephemeral=True)
        return

    all_infractions = load_infractions()
    records = all_infractions.get(str(staff_member.id), [])
    if not records:
        await interaction.followup.send(f"{staff_member.mention} has **0** logged infractions.", ephemeral=True)
        return

    active_count = sum(1 for r in records if not r.get("voided"))
    voided_count = sum(1 for r in records if r.get("voided"))

    embed = discord.Embed(
        title=f"1HP Productions — Infraction History ({staff_member.display_name})",
        description=f"**Staff Member:** {staff_member.mention} (`{staff_member.id}`)\n**Active:** `{active_count}` • **Voided:** `{voided_count}`",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_thumbnail(url=staff_member.display_avatar.url)

    for rec in records[-10:]:
        if rec.get("voided"):
            field_title = f"~~Case #{rec['case_id']} — {rec['punishment']} ({rec['issued_at']})~~ [VOIDED]"
            field_value = f"~~**Reasoning:** {rec['reasoning']}~~\n**Voided By:** {rec.get('voided_by', 'Admin')} — *{rec.get('void_reason', 'Voided')}*"
        else:
            field_title = f"Case #{rec['case_id']} — {rec['punishment']} ({rec['issued_at']})"
            field_value = f"**Reasoning:** {rec['reasoning']}\n**Notes:** {rec['notes']}\n**Issued By:** {rec['issued_by_name']}"
        embed.add_field(name=field_title, value=field_value, inline=False)

    if os.path.exists(INFRACTION_BANNER_FILENAME):
        banner_file = discord.File(INFRACTION_BANNER_FILENAME, filename=INFRACTION_BANNER_FILENAME)
        embed.set_image(url=f"attachment://{INFRACTION_BANNER_FILENAME}")
        await interaction.followup.send(file=banner_file, embed=embed, ephemeral=True)
    else:
        await interaction.followup.send(embed=embed, ephemeral=True)


# ==========================================
# 10. MODERATION SLASH COMMANDS
# ==========================================
@bot.tree.command(name="warn", description="Warn a member and log the warning.")
@app_commands.describe(member="The member to warn", reason="Reason for the warning")
async def warn_member(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    await interaction.response.defer(ephemeral=True)
    if not is_staff_or_admin(interaction):
        await interaction.followup.send("You do not have permission to warn members.", ephemeral=True)
        return
    if member.bot or member.id == interaction.user.id:
        await interaction.followup.send("You cannot warn yourself or a bot.", ephemeral=True)
        return

    all_warnings = load_warnings()
    user_key = str(member.id)
    if user_key not in all_warnings:
        all_warnings[user_key] = []

    warn_number = len(all_warnings[user_key]) + 1
    case_id = create_mod_case("Warning", member.id, str(member), interaction.user.id, str(interaction.user), reason, {"warn_number": warn_number})
    all_warnings[user_key].append({"case_id": case_id, "warn_id": warn_number, "reason": reason, "moderator": str(interaction.user), "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "voided": False})
    save_warnings(all_warnings)
    part2 = bot.get_cog("PartTwoCog")
    if part2:
        await part2.apply_points(interaction.guild, member, 1, f"Warning: {reason}", interaction.user)


    active_warns = sum(1 for w in all_warnings[user_key] if not w.get("voided"))
    dm_status = "Sent"
    try:
        dm_embed = discord.Embed(title="1HP Productions — Official Warning", description=f"You received a warning in **1HP Productions** (`{case_id}`).\n**Reason:** {reason}", color=BRAND_COLOR)
        await member.send(embed=dm_embed)
    except (discord.Forbidden, discord.HTTPException):
        dm_status = "Failed (DMs disabled)"

    log_embed = discord.Embed(title=f"Member Warned ({case_id})", color=BRAND_COLOR, timestamp=datetime.now(timezone.utc))
    log_embed.add_field(name="Member", value=f"{member.mention} (`{member.id}`)", inline=True)
    log_embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    log_embed.add_field(name="Active Warnings", value=f"`{active_warns}`", inline=True)
    log_embed.add_field(name="Reason", value=f"```{reason}```", inline=False)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"{member.mention} warned (**{case_id}**). DM Status: {dm_status}", ephemeral=True)


@bot.tree.command(name="mute", description="Timeout/mute a member for a flexible duration (e.g., 10m, 2h, 1d).")
@app_commands.describe(member="The member to mute", duration="Duration (e.g., 30s, 10m, 2h, 1d, 7d)", reason="Reason for mute")
async def mute_member(interaction: discord.Interaction, member: discord.Member, duration: str, reason: str = "No reason provided"):
    await interaction.response.defer(ephemeral=True)
    if not is_staff_or_admin(interaction):
        await interaction.followup.send("You do not have permission to mute members.", ephemeral=True)
        return
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.followup.send("I cannot mute that member due to role hierarchy.", ephemeral=True)
        return
    delta = parse_duration(duration)
    if not delta or delta > timedelta(days=28):
        await interaction.followup.send("Invalid duration (use `10m`, `2h`, `1d`, max `28d`).", ephemeral=True)
        return

    case_id = create_mod_case("Mute", member.id, str(member), interaction.user.id, str(interaction.user), reason, {"duration": duration})
    dm_status = "Sent"
    try:
        dm_embed = discord.Embed(title="1HP Productions — You Have Been Muted", description=f"Muted in **1HP Productions** for **{duration}** (`{case_id}`).\n**Reason:** {reason}", color=BRAND_COLOR)
        await member.send(embed=dm_embed)
    except (discord.Forbidden, discord.HTTPException):
        dm_status = "Failed (DMs disabled)"

    await member.timeout(delta, reason=f"{reason} ({case_id})")
    part2 = bot.get_cog("PartTwoCog")
    if part2:
        await part2.apply_points(interaction.guild, member, 2, f"Mute/Timeout: {reason}", interaction.user)

    log_embed = discord.Embed(title=f"Member Muted ({case_id})", color=BRAND_COLOR, timestamp=datetime.now(timezone.utc))
    log_embed.add_field(name="Member", value=f"{member.mention} (`{member.id}`)", inline=True)
    log_embed.add_field(name="Duration", value=f"`{duration}`", inline=True)
    log_embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    log_embed.add_field(name="Reason", value=f"```{reason}```", inline=False)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"{member.mention} muted for **{duration}** (**{case_id}**). DM: {dm_status}", ephemeral=True)


@bot.tree.command(name="unmute", description="Remove an active mute/timeout from a player.")
@app_commands.describe(member="The muted player to unmute", reason="Reason for unmuting")
async def unmute_member(interaction: discord.Interaction, member: discord.Member, reason: str = "Unmuted by staff"):
    await interaction.response.defer(ephemeral=True)
    if not is_staff_or_admin(interaction):
        await interaction.followup.send("You do not have permission to unmute members.", ephemeral=True)
        return
    if not member.is_timed_out():
        await interaction.followup.send(f"{member.mention} is not currently muted.", ephemeral=True)
        return
    await member.timeout(None, reason=f"{reason} (by {interaction.user})")
    log_embed = discord.Embed(title="Member Unmuted", color=BRAND_COLOR, timestamp=datetime.now(timezone.utc))
    log_embed.add_field(name="Member", value=f"{member.mention} (`{member.id}`)", inline=True)
    log_embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    log_embed.add_field(name="Reason", value=f"```{reason}```", inline=False)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"{member.mention} has been unmuted.", ephemeral=True)


@bot.tree.command(name="kick", description="DM the reason to a member and kick them from the server.")
@app_commands.describe(member="The member to kick", reason="Reason for the kick")
async def kick_member(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    await interaction.response.defer(ephemeral=True)
    if not is_staff_or_admin(interaction):
        await interaction.followup.send("You do not have permission to kick members.", ephemeral=True)
        return
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.followup.send("I cannot kick that member due to role hierarchy.", ephemeral=True)
        return

    case_id = create_mod_case("Kick", member.id, str(member), interaction.user.id, str(interaction.user), reason)
    dm_status = "Sent"
    try:
        dm_embed = discord.Embed(title="1HP Productions — You Have Been Kicked", description=f"Kicked from **1HP Productions** (`{case_id}`).\n**Reason:** {reason}", color=BRAND_COLOR)
        await member.send(embed=dm_embed)
    except (discord.Forbidden, discord.HTTPException):
        dm_status = "Failed (DMs disabled)"

    await member.kick(reason=f"{reason} ({case_id})")
    part2 = bot.get_cog("PartTwoCog")
    if part2:
        await part2.apply_points(interaction.guild, member, 5, f"Kick: {reason}", interaction.user)

    log_embed = discord.Embed(title=f"Member Kicked ({case_id})", color=BRAND_COLOR, timestamp=datetime.now(timezone.utc))
    log_embed.add_field(name="Member", value=f"`{member}` (`{member.id}`)", inline=True)
    log_embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    log_embed.add_field(name="Reason", value=f"```{reason}```", inline=False)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"**{member}** kicked (**{case_id}**). DM: {dm_status}", ephemeral=True)


@bot.tree.command(name="ban", description="DM the reason to a member and ban them from the server (Admin only).")
@app_commands.describe(member="The member to ban", reason="Reason for the ban")
async def ban_member(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only Administrators can ban members.", ephemeral=True)
        return
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.followup.send("I cannot ban that member due to role hierarchy.", ephemeral=True)
        return

    case_id = create_mod_case("Ban", member.id, str(member), interaction.user.id, str(interaction.user), reason)
    dm_status = "Sent"
    try:
        dm_embed = discord.Embed(title="1HP Productions — You Have Been Banned", description=f"Permanently banned from **1HP Productions** (`{case_id}`).\n**Reason:** {reason}", color=BRAND_COLOR)
        await member.send(embed=dm_embed)
    except (discord.Forbidden, discord.HTTPException):
        dm_status = "Failed (DMs disabled)"

    await member.ban(reason=f"{reason} ({case_id})")
    part2 = bot.get_cog("PartTwoCog")
    if part2:
        await part2.apply_points(interaction.guild, member, 10, f"Ban: {reason}", interaction.user)

    log_embed = discord.Embed(title=f"Member Banned ({case_id})", color=BRAND_COLOR, timestamp=datetime.now(timezone.utc))
    log_embed.add_field(name="Member", value=f"`{member}` (`{member.id}`)", inline=True)
    log_embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    log_embed.add_field(name="Reason", value=f"```{reason}```", inline=False)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"**{member}** banned (**{case_id}**). DM: {dm_status}", ephemeral=True)


@bot.tree.command(name="void_punishment", description="Void a logged punishment (Warning, Mute, Kick, or Ban) by Mod Case ID.")
@app_commands.describe(case_id="The Mod Case ID to void (e.g., MOD-1)", reason="Reason for voiding")
async def void_punishment(interaction: discord.Interaction, case_id: str, reason: str = "Voided by staff"):
    await interaction.response.defer(ephemeral=True)
    if not is_staff_or_admin(interaction):
        await interaction.followup.send("You do not have permission to void punishments.", ephemeral=True)
        return

    clean_id = case_id.strip().upper()
    cases = load_mod_cases()
    record = cases.get(clean_id)
    if not record:
        await interaction.followup.send(f"No punishment found with Case ID `{clean_id}`.", ephemeral=True)
        return
    if record.get("voided"):
        await interaction.followup.send(f"Punishment `{clean_id}` is already voided.", ephemeral=True)
        return

    action = record["action"]
    if action == "Ban" and not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only the Admin Team can void a ban.", ephemeral=True)
        return

    record["voided"] = True
    record["voided_by"] = str(interaction.user)
    record["void_reason"] = reason
    cases[clean_id] = record
    save_mod_cases(cases)

    target_id = record["target_id"]
    extra_note = ""
    if action == "Warning":
        all_warnings = load_warnings()
        for w in all_warnings.get(str(target_id), []):
            if w.get("case_id") == clean_id:
                w["voided"] = True
        save_warnings(all_warnings)
        extra_note = "Warning removed from active count."
    elif action == "Mute":
        member = interaction.guild.get_member(target_id)
        if member and member.is_timed_out():
            await member.timeout(None, reason=f"Mute voided ({clean_id})")
            extra_note = "Active mute cleared."
    elif action == "Ban":
        try:
            banned_user = await interaction.client.fetch_user(target_id)
            await interaction.guild.unban(banned_user, reason=f"Ban voided ({clean_id}): {reason}")
            extra_note = "User unbanned."
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            extra_note = "Could not unban automatically."

    log_embed = discord.Embed(title=f"Punishment Voided ({clean_id})", description=f"~~**{action}**~~ against `{record['target_name']}` **VOIDED**. {extra_note}", color=BRAND_COLOR)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"**{clean_id}** voided. {extra_note}", ephemeral=True)


@bot.tree.command(name="purge", description="Bulk delete messages in this channel (Admin only).")
@app_commands.describe(amount="Number of messages to delete (1–100)")
async def purge_messages(interaction: discord.Interaction, amount: int):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only Administrators can purge messages.", ephemeral=True)
        return
    if amount < 1 or amount > 100:
        await interaction.followup.send("Enter a number between 1 and 100.", ephemeral=True)
        return
    deleted = await interaction.channel.purge(limit=amount)
    log_embed = discord.Embed(title="Messages Purged", description=f"Deleted `{len(deleted)}` messages in {interaction.channel.mention} by {interaction.user.mention}.", color=BRAND_COLOR)
    await send_mod_log(interaction.guild, log_embed)
    await interaction.followup.send(f"Deleted **{len(deleted)}** messages.", ephemeral=True)


# ==========================================
# 11. GIVEAWAY & SELF-ROLES SLASH COMMANDS
# ==========================================
@bot.tree.command(name="giveaway", description="Start a 1HP Productions giveaway (Admin only).")
@app_commands.describe(
    prize="Giveaway prize",
    duration="Duration (e.g., 30m, 12h, 3d)",
    hosted_by="Host",
    requirements="Entry requirements",
    winners="Number of winners (default 1)",
    ping="Optional ping outside embed",
)
async def start_giveaway(
    interaction: discord.Interaction,
    prize: str,
    duration: str,
    hosted_by: discord.Member,
    requirements: str = "None",
    winners: int = 1,
    ping: str = "",
):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only the Admin Team can start giveaways.", ephemeral=True)
        return
    delta = parse_duration(duration)
    if not delta:
        await interaction.followup.send("Invalid duration format.", ephemeral=True)
        return

    giveaways = load_giveaways()
    giveaway_id = f"GW-{len(giveaways) + 1}"
    end_timestamp = int((datetime.now(timezone.utc) + delta).timestamp())
    gw_data = {
        "giveaway_id": giveaway_id,
        "channel_id": interaction.channel.id,
        "message_id": 0,
        "prize": prize,
        "hosted_by": hosted_by.mention,
        "requirements": requirements,
        "winners_count": max(1, winners),
        "end_timestamp": end_timestamp,
        "entries": [],
        "winners": [],
        "ended": False,
        "voided": False,
    }
    embed = build_giveaway_embed(gw_data, ended=False)
    view = GiveawayEntryView(giveaway_id=giveaway_id, entry_count=0, disabled=False)
    allowed = discord.AllowedMentions(everyone=True, roles=True, users=True)
    ping_content = ping.strip() if ping.strip() else None

    if os.path.exists(COMMUNITY_BANNER_FILENAME):
        banner_file = discord.File(COMMUNITY_BANNER_FILENAME, filename=COMMUNITY_BANNER_FILENAME)
        embed.set_image(url=f"attachment://{COMMUNITY_BANNER_FILENAME}")
        sent_msg = await interaction.channel.send(content=ping_content, file=banner_file, embed=embed, view=view, allowed_mentions=allowed)
    else:
        sent_msg = await interaction.channel.send(content=ping_content, embed=embed, view=view, allowed_mentions=allowed)

    gw_data["message_id"] = sent_msg.id
    giveaways[giveaway_id] = gw_data
    save_giveaways(giveaways)
    await interaction.followup.send(f"Giveaway **{giveaway_id}** started!", ephemeral=True)


@bot.tree.command(name="reroll", description="Reroll winner(s) for an ended giveaway by Giveaway ID.")
@app_commands.describe(giveaway_id="Giveaway ID (e.g., GW-1)", winners="Number of winners to reroll")
async def reroll_giveaway(interaction: discord.Interaction, giveaway_id: str, winners: int = 1):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only the Admin Team can reroll giveaways.", ephemeral=True)
        return
    clean_id = giveaway_id.strip().upper()
    gw = load_giveaways().get(clean_id)
    if not gw or gw.get("voided") or not gw.get("entries"):
        await interaction.followup.send(f"Cannot reroll `{clean_id}` (not found, voided, or 0 entries).", ephemeral=True)
        return
    new_winners = random.sample(gw["entries"], max(1, min(winners, len(gw["entries"]))))
    winner_mentions = [f"<@{uid}>" for uid in new_winners]
    channel = interaction.guild.get_channel(gw["channel_id"]) or interaction.channel
    await channel.send(f"🎉 **Giveaway Reroll (`{clean_id}`):** Congratulations {', '.join(winner_mentions)}! You won **{gw['prize']}**!")
    await interaction.followup.send(f"Rerolled `{clean_id}`!", ephemeral=True)


@bot.tree.command(name="void_giveaway", description="Void a giveaway by Giveaway ID (Admin only).")
@app_commands.describe(giveaway_id="Giveaway ID (e.g., GW-1)", reason="Reason for voiding")
async def void_giveaway(interaction: discord.Interaction, giveaway_id: str, reason: str = "Cancelled by management"):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only the Admin Team can void giveaways.", ephemeral=True)
        return
    clean_id = giveaway_id.strip().upper()
    giveaways = load_giveaways()
    gw = giveaways.get(clean_id)
    if not gw or gw.get("voided"):
        await interaction.followup.send(f"Giveaway `{clean_id}` not found or already voided.", ephemeral=True)
        return
    gw["voided"] = True
    gw["ended"] = True
    gw["void_reason"] = reason
    giveaways[clean_id] = gw
    save_giveaways(giveaways)

    channel = interaction.guild.get_channel(gw["channel_id"]) or interaction.channel
    voided_embed = build_giveaway_embed(gw, ended=True, voided=True, void_reason=reason)
    if os.path.exists(COMMUNITY_BANNER_FILENAME):
        voided_embed.set_image(url=f"attachment://{COMMUNITY_BANNER_FILENAME}")
    disabled_view = GiveawayEntryView(giveaway_id=clean_id, entry_count=len(gw.get("entries", [])), disabled=True)
    try:
        msg = await channel.fetch_message(gw["message_id"])
        await msg.edit(embed=voided_embed, view=disabled_view)
    except (discord.NotFound, discord.HTTPException):
        pass
    await channel.send(f"🚫 Giveaway `{clean_id}` (**{gw['prize']}**) has been **voided**. **Reason:** {reason}")
    await interaction.followup.send(f"Giveaway `{clean_id}` voided.", ephemeral=True)


@bot.tree.command(name="setup_selfroles", description="Post the 1HP Productions Self-Roles panel.")
@app_commands.default_permissions(administrator=True)
async def setup_selfroles(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    if not is_admin_or_high_rank(interaction):
        await interaction.followup.send("Only Administrators can use this command.", ephemeral=True)
        return

    embed = discord.Embed(
        title="1HP Productions — Self Roles",
        description=(
            "Select the roles from the dropdown menu below to customize which server "
            "notifications you receive. Selecting a role you already have will remove it.\n\n"
            f"📣 <@&{COMMUNITY_PING_ROLE_ID}> *for community announcements and server shout notifications.*\n"
            f"🎁 <@&{GIVEAWAY_PING_ROLE_ID}> *for giveaways and special community event notifications.*\n"
            f"❓ <@&{QOTD_PING_ROLE_ID}> *for daily Question of the Day notifications.*\n"
            f"💬 <@&{CHAT_REVIVE_PING_ROLE_ID}> *for chat engagement and revival notifications.*"
        ),
        color=BRAND_COLOR,
    )
    if os.path.exists(SELFROLES_BANNER_FILENAME):
        banner_file = discord.File(SELFROLES_BANNER_FILENAME, filename=SELFROLES_BANNER_FILENAME)
        embed.set_image(url=f"attachment://{SELFROLES_BANNER_FILENAME}")
        await interaction.channel.send(file=banner_file, embed=embed, view=SelfRolesView())
    else:
        await interaction.channel.send(embed=embed, view=SelfRolesView())
    await interaction.followup.send("Self-Roles panel posted!", ephemeral=True)


# ==========================================
# 12. LEVELING COMMANDS (/rank, /level_leaderboard)
# ==========================================
@bot.tree.command(name="rank", description="View your or another member's chat level and XP progress.")
@app_commands.describe(member="Member to check (optional)")
async def view_rank(interaction: discord.Interaction, member: discord.Member | None = None):
    target = member or interaction.user
    data = get_user_level_data(target.id)
    lvl = data["level"]
    xp = data["xp"]
    needed = xp_required_for_next_level(lvl)

    levels = load_levels()
    sorted_users = sorted(
        levels.items(), key=lambda x: (x[1].get("level", 0), x[1].get("xp", 0)), reverse=True
    )
    rank_pos = next((i + 1 for i, (uid, _) in enumerate(sorted_users) if uid == str(target.id)), len(sorted_users))

    filled = int((xp / max(1, needed)) * 12)
    bar = "█" * filled + "░" * (12 - filled)

    embed = discord.Embed(
        title=f"1HP Productions — Rank Card ({target.display_name})",
        description=(
            f"**Server Rank:** `#{rank_pos}`\n"
            f"**Current Level:** `{lvl}` *(Crown 👑 every 5 levels!)*\n"
            f"**XP Progress:** `{xp:,} / {needed:,} XP`\n"
            f"`[{bar}]`"
        ),
        color=BRAND_COLOR,
    )
    embed.set_thumbnail(url=target.display_avatar.url)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="level_leaderboard", description="View the top 10 highest level members in 1HP Productions.")
async def level_leaderboard(interaction: discord.Interaction):
    levels = load_levels()
    sorted_users = sorted(
        levels.items(), key=lambda x: (x[1].get("level", 0), x[1].get("xp", 0)), reverse=True
    )[:10]

    if not sorted_users:
        await interaction.response.send_message("No level data recorded yet.", ephemeral=True)
        return

    lines = [
        f"**#{i + 1}** <@{uid}> — Level `{d.get('level', 0)}` (`{d.get('xp', 0):,} XP`)"
        for i, (uid, d) in enumerate(sorted_users)
    ]
    embed = discord.Embed(
        title="🏆 1HP Productions — Level Leaderboard",
        description="\n".join(lines),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


# ==========================================
# 13. ECONOMY COMMANDS (CASH, BANK, DAILY, WORK, CRIME, ROB, GIVE)
# ==========================================
@bot.tree.command(name="balance", description="View your or another member's Dollars and Crowns.")
@app_commands.describe(member="Member to inspect (optional)")
async def view_balance(interaction: discord.Interaction, member: discord.Member | None = None):
    target = member or interaction.user
    eco_u = get_eco_user(target.id)
    lvl_u = get_user_level_data(target.id)

    embed = discord.Embed(
        title=f"1HP Productions — Account Balance ({target.display_name})",
        description=(
            f"💰 **Cash (Spendable / Robbable):** `${eco_u['cash']:,}` Dollars\n"
            f"🏦 **Bank (Protected / Must Withdraw to Spend):** `${eco_u['bank']:,}` Dollars\n"
            f"👑 **Crowns:** `{eco_u['crowns']:,}` Crowns\n"
            f"📊 **Level:** `{lvl_u['level']}` • **Owned Businesses:** `{len(eco_u.get('businesses', {}))}/26`"
        ),
        color=BRAND_COLOR,
    )
    embed.set_thumbnail(url=target.display_avatar.url)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="withdraw", description="Withdraw Dollars from your bank into spendable cash.")
@app_commands.describe(amount="Amount to withdraw (or 'all')")
async def withdraw_money(interaction: discord.Interaction, amount: str):
    eco_u = get_eco_user(interaction.user.id)
    if amount.strip().lower() == "all":
        amt = eco_u["bank"]
    else:
        try:
            amt = int(amount.replace(",", "").replace("$", "").strip())
        except ValueError:
            await interaction.response.send_message("Enter a valid number or `all`.", ephemeral=True)
            return

    if amt <= 0 or amt > eco_u["bank"]:
        await interaction.response.send_message(
            f"Invalid amount. Your bank balance is 💰 `${eco_u['bank']:,}` Dollars.", ephemeral=True
        )
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    eco_u["bank"] -= amt
    eco_u["cash"] += amt
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(interaction.user.id, eco_u)

    embed = discord.Embed(
        title="🏦 Withdrawal Complete",
        description=(
            f"Withdrew 💰 `${amt:,}` Dollars into your wallet.\n"
            f"**Cash:** 💰 `${eco_u['cash']:,}` • **Bank:** 🏦 `${eco_u['bank']:,}`"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="deposit", description="Deposit cash into your bank to protect it from robbers.")
@app_commands.describe(amount="Amount to deposit (or 'all')")
async def deposit_money(interaction: discord.Interaction, amount: str):
    eco_u = get_eco_user(interaction.user.id)
    if amount.strip().lower() == "all":
        amt = eco_u["cash"]
    else:
        try:
            amt = int(amount.replace(",", "").replace("$", "").strip())
        except ValueError:
            await interaction.response.send_message("Enter a valid number or `all`.", ephemeral=True)
            return

    if amt <= 0 or amt > eco_u["cash"]:
        await interaction.response.send_message(
            f"Invalid amount. Your cash balance is 💰 `${eco_u['cash']:,}` Dollars.", ephemeral=True
        )
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    eco_u["cash"] -= amt
    eco_u["bank"] += amt
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(interaction.user.id, eco_u)

    embed = discord.Embed(
        title="🏦 Deposit Complete",
        description=(
            f"Deposited 💰 `${amt:,}` Dollars into your bank.\n"
            f"**Cash:** 💰 `${eco_u['cash']:,}` • **Bank:** 🏦 `${eco_u['bank']:,}`"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="daily", description="Claim your role-based Dollars payout.")
async def claim_daily(interaction: discord.Interaction):
    member = interaction.user
    eco_u = get_eco_user(member.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())

    booster_role = interaction.guild.get_role(BOOSTER_ROLE_ID)
    exclusive_role = interaction.guild.get_role(EXCLUSIVE_ROLE_ID)
    contributor_role = interaction.guild.get_role(CONTRIBUTOR_ROLE_ID)

    has_booster = bool(booster_role and booster_role in member.roles)
    has_exclusive = bool(exclusive_role and exclusive_role in member.roles)
    has_contributor = bool(contributor_role and contributor_role in member.roles)

    if has_booster:
        payout = 3000
        cooldown_sec = 48 * 3600
        tier_label = "Server Booster (48h)"
    elif has_exclusive or has_contributor:
        payout = 1500
        cooldown_sec = 48 * 3600
        tier_label = "Exclusive / Contributor (48h)"
    else:
        payout = 50
        cooldown_sec = 24 * 3600
        tier_label = "Community Member (24h)"

    elapsed = now_ts - eco_u.get("last_daily_ts", 0)
    if elapsed < cooldown_sec:
        rem = format_seconds(cooldown_sec - elapsed)
        await interaction.response.send_message(
            f"⏳ Your **{tier_label}** income is on cooldown. Come back in **{rem}**.", ephemeral=True
        )
        return

    eco_u["cash"] += payout
    eco_u["last_daily_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(member.id, eco_u)

    embed = discord.Embed(
        title="💰 Income Claimed",
        description=(
            f"You claimed 💰 `${payout:,}` Dollars (**{tier_label}**)!\n"
            f"**Current Cash:** 💰 `${eco_u['cash']:,}` Dollars"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="work", description="Work a quick shift for $1–$200 Dollars (2m cooldown).")
async def work_command(interaction: discord.Interaction):
    eco_u = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    elapsed = now_ts - eco_u.get("last_work_ts", 0)
    if elapsed < 120:
        await interaction.response.send_message(
            f"⏳ You are resting from your last shift. Try again in **{format_seconds(120 - elapsed)}**.",
            ephemeral=True,
        )
        return

    earned = random.randint(1, 200)
    eco_u["cash"] += earned
    eco_u["last_work_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(interaction.user.id, eco_u)

    jobs = [
        "detailed a trackhawk at the 1HP garage",
        "tested a new 1HP Productions Roblox obby",
        "moderated global chat",
        "delivered supplies across the server",
        "edited a promotional trailer for 1HP Productions",
    ]
    embed = discord.Embed(
        title="💼 Shift Complete",
        description=f"You {random.choice(jobs)} and earned 💰 `${earned:,}` Dollars!",
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="crime", description="Commit a risky crime (50/50 chance to win or lose $100–$1,000).")
async def crime_command(interaction: discord.Interaction):
    eco_u = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    elapsed = now_ts - eco_u.get("last_crime_ts", 0)
    if elapsed < 300:
        await interaction.response.send_message(
            f"⏳ Lay low from the heat! Try `/crime` again in **{format_seconds(300 - elapsed)}**.",
            ephemeral=True,
        )
        return

    eco_u["last_crime_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts
    amount = random.randint(100, 1000)

    if random.random() < 0.50:
        eco_u["cash"] += amount
        update_eco_user(interaction.user.id, eco_u)
        embed = discord.Embed(
            title="🕶️ Crime Successful",
            description=f"You pulled off the heist cleanly and escaped with 💰 `${amount:,}` Dollars!",
            color=BRAND_COLOR,
        )
    else:
        fine = min(eco_u["cash"], amount)
        eco_u["cash"] -= fine
        update_eco_user(interaction.user.id, eco_u)
        embed = discord.Embed(
            title="🚓 Busted!",
            description=f"You got caught and paid a fine of 💰 `${fine:,}` Dollars!",
            color=BRAND_COLOR,
        )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="give", description="Give cash to another player (Level 5+, max $10,000 per 48h).")
@app_commands.describe(member="Player to receive Dollars", amount="Amount of cash to send (max $10,000 per 48h)")
async def give_money(interaction: discord.Interaction, member: discord.Member, amount: int):
    if member.bot or member.id == interaction.user.id:
        await interaction.response.send_message("You cannot give money to yourself or a bot.", ephemeral=True)
        return

    sender_lvl = get_user_level_data(interaction.user.id)["level"]
    if sender_lvl < 5:
        await interaction.response.send_message(
            f"🔒 You must be **Level 5+** to give money (Current Level: `{sender_lvl}`).", ephemeral=True
        )
        return

    if amount <= 0:
        await interaction.response.send_message("Enter an amount greater than `$0`.", ephemeral=True)
        return

    eco_sender = get_eco_user(interaction.user.id)
    if eco_sender["cash"] < amount:
        await interaction.response.send_message(
            f"You only have 💰 `${eco_sender['cash']:,}` in cash. Withdraw from your bank first.", ephemeral=True
        )
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    if now_ts - eco_sender.get("give_window_start", 0) >= 172800:
        eco_sender["give_window_start"] = now_ts
        eco_sender["give_window_sent"] = 0

    remaining_cap = 10000 - eco_sender["give_window_sent"]
    if amount > remaining_cap:
        reset_in = format_seconds(172800 - (now_ts - eco_sender["give_window_start"]))
        await interaction.response.send_message(
            f"🚫 **48-Hour Transfer Cap Reached!** You can only send 💰 `${remaining_cap:,}` more Dollars "
            f"(resets in **{reset_in}**).",
            ephemeral=True,
        )
        return

    eco_receiver = get_eco_user(member.id)
    eco_sender["cash"] -= amount
    eco_sender["give_window_sent"] += amount
    eco_sender["last_eco_active_ts"] = now_ts
    eco_receiver["cash"] += amount

    update_eco_user(interaction.user.id, eco_sender)
    update_eco_user(member.id, eco_receiver)

    embed = discord.Embed(
        title="💸 Cash Transfer Complete",
        description=(
            f"{interaction.user.mention} gave 💰 `${amount:,}` Dollars to {member.mention}!\n"
            f"**Remaining 48h Give Allowance:** 💰 `${10000 - eco_sender['give_window_sent']:,}`"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="rob", description="Attempt to rob cash from another player (Level 5+ required).")
@app_commands.describe(member="Target player to rob")
async def rob_player(interaction: discord.Interaction, member: discord.Member):
    if member.bot or member.id == interaction.user.id:
        await interaction.response.send_message("You cannot rob yourself or a bot.", ephemeral=True)
        return

    robber_lvl = get_user_level_data(interaction.user.id)["level"]
    if robber_lvl < 5:
        await interaction.response.send_message(
            f"🔒 You must be **Level 5+** to rob other players (Current Level: `{robber_lvl}`).", ephemeral=True
        )
        return

    if member.id in ACTIVE_MINIGAME_USERS:
        await interaction.response.send_message(
            f"🛡️ {member.mention} is currently inside an active minigame and cannot be robbed until it ends!",
            ephemeral=True,
        )
        return

    eco_robber = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    elapsed = now_ts - eco_robber.get("last_rob_ts", 0)
    if elapsed < 600:
        await interaction.response.send_message(
            f"⏳ You can attempt another robbery in **{format_seconds(600 - elapsed)}**.", ephemeral=True
        )
        return

    eco_target = get_eco_user(member.id)
    if eco_target["cash"] < 50:
        await interaction.response.send_message(
            f"{member.mention} doesn't have enough cash on hand to rob (banked money is safe).", ephemeral=True
        )
        return

    eco_robber["last_rob_ts"] = now_ts
    eco_robber["last_eco_active_ts"] = now_ts

    if random.random() < 0.45:
        pct = random.uniform(0.15, 0.40)
        stolen = max(1, int(eco_target["cash"] * pct))
        eco_target["cash"] -= stolen
        eco_robber["cash"] += stolen
        update_eco_user(interaction.user.id, eco_robber)
        update_eco_user(member.id, eco_target)

        embed = discord.Embed(
            title="🦹 Robbery Successful!",
            description=f"{interaction.user.mention} robbed 💰 `${stolen:,}` Dollars in cash from {member.mention}!",
            color=BRAND_COLOR,
        )
    else:
        penalty = min(eco_robber["cash"], random.randint(100, 500))
        eco_robber["cash"] -= penalty
        eco_target["cash"] += penalty
        update_eco_user(interaction.user.id, eco_robber)
        update_eco_user(member.id, eco_target)

        embed = discord.Embed(
            title="🚨 Robbery Failed!",
            description=f"{interaction.user.mention} got caught trying to rob {member.mention} and paid them 💰 `${penalty:,}` Dollars!",
            color=BRAND_COLOR,
        )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="economy_leaderboard", description="View the richest players in 1HP Productions.")
async def economy_leaderboard(interaction: discord.Interaction):
    eco = load_economy()
    sorted_eco = sorted(
        eco.items(), key=lambda x: x[1].get("cash", 0) + x[1].get("bank", 0), reverse=True
    )[:10]

    if not sorted_eco:
        await interaction.response.send_message("No economy data yet.", ephemeral=True)
        return

    lines = []
    for i, (uid, d) in enumerate(sorted_eco):
        net_worth = d.get("cash", 0) + d.get("bank", 0)
        lines.append(f"**#{i + 1}** <@{uid}> — 💰 `${net_worth:,}` (`{d.get('crowns', 0)}` 👑)")

    embed = discord.Embed(
        title="💰 1HP Productions — Wealth Leaderboard",
        description="\n".join(lines),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="eco_admin", description="Add or remove Dollars/Crowns for a player (Economy Admin Role only).")
@app_commands.describe(
    action="Add or Remove",
    currency="Dollars (Cash) or Crowns",
    member="Target player",
    amount="Amount",
)
@app_commands.choices(
    action=[app_commands.Choice(name="Add", value="add"), app_commands.Choice(name="Remove", value="remove")],
    currency=[app_commands.Choice(name="Dollars", value="dollars"), app_commands.Choice(name="Crowns", value="crowns")],
)
async def eco_admin(
    interaction: discord.Interaction,
    action: app_commands.Choice[str],
    currency: app_commands.Choice[str],
    member: discord.Member,
    amount: int,
):
    if not has_eco_admin(interaction):
        await interaction.response.send_message(
            "You do not have the required Economy Admin role to use this command.", ephemeral=True
        )
        return

    if amount <= 0:
        await interaction.response.send_message("Amount must be greater than 0.", ephemeral=True)
        return

    eco_u = get_eco_user(member.id)
    if currency.value == "dollars":
        if action.value == "add":
            eco_u["cash"] += amount
        else:
            eco_u["cash"] = max(0, eco_u["cash"] - amount)
        label = f"💰 `${amount:,}` Dollars"
    else:
        if action.value == "add":
            eco_u["crowns"] += amount
        else:
            eco_u["crowns"] = max(0, eco_u["crowns"] - amount)
        label = f"👑 `{amount:,}` Crowns"

    update_eco_user(member.id, eco_u)
    embed = discord.Embed(
        title="⚙️ Economy Balance Updated",
        description=f"**{action.name}ed** {label} {'to' if action.value == 'add' else 'from'} {member.mention}.",
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ==========================================
# 14. BUSINESS EMPIRE GROUP (/business shop, buy, portfolio, collect)
# ==========================================
business_group = app_commands.Group(name="business", description="Buy, view, and collect passive income from 1HP businesses.")


@business_group.command(name="shop", description="View all 26 businesses available to purchase (private view).")
async def business_shop(interaction: discord.Interaction):
    eco_u = get_eco_user(interaction.user.id)
    owned = eco_u.get("businesses", {})

    page1_lines = []
    page2_lines = []
    items = list(BUSINESSES.items())

    for idx, (key, b) in enumerate(items):
        status = "✅ OWNED" if key in owned else f"💰 `${b['cost']:,}`"
        cycle = "One-Time" if b["one_time"] else f"Every {b['hours']}h"
        line = f"**{b['name']}** (`{key}`) — {status} | Pays 💰 `${b['payout']:,}` ({cycle})"
        if idx < 13:
            page1_lines.append(line)
        else:
            page2_lines.append(line)

    embed1 = discord.Embed(
        title="🏢 1HP Productions Business Catalog (1/2)",
        description="\n".join(page1_lines),
        color=BRAND_COLOR,
    )
    embed2 = discord.Embed(
        title="🏢 1HP Productions Business Catalog (2/2)",
        description="\n".join(page2_lines) + "\n\n*Use `/business buy <key>` with cash in hand to purchase!*",
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embeds=[embed1, embed2], ephemeral=True)


@business_group.command(name="buy", description="Purchase a unique business using your withdrawn cash.")
@app_commands.describe(business_key="The business key shown in /business shop (e.g., streamer, bakery, bank)")
async def business_buy(interaction: discord.Interaction, business_key: str):
    key = business_key.strip().lower()
    if key not in BUSINESSES:
        await interaction.response.send_message(
            "Invalid business key. Open `/business shop` to see valid keys in parentheses.", ephemeral=True
        )
        return

    eco_u = get_eco_user(interaction.user.id)
    if key in eco_u.get("businesses", {}):
        await interaction.response.send_message(
            f"🚫 You already own **{BUSINESSES[key]['name']}**! Players can only own **one** of each business.",
            ephemeral=True,
        )
        return

    biz = BUSINESSES[key]
    if eco_u["cash"] < biz["cost"]:
        await interaction.response.send_message(
            f"You need 💰 `${biz['cost']:,}` in **cash** to buy **{biz['name']}** "
            f"(Current Cash: 💰 `${eco_u['cash']:,}`). Use `/withdraw` first!",
            ephemeral=True,
        )
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    eco_u["cash"] -= biz["cost"]
    eco_u["businesses"][key] = {"last_collected_ts": now_ts, "claimed_once": False}
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(interaction.user.id, eco_u)

    cycle_txt = "a one-time payout" if biz["one_time"] else f"every **{biz['hours']} hours**"
    embed = discord.Embed(
        title="🎉 Business Acquired!",
        description=(
            f"You purchased **{biz['name']}** for 💰 `${biz['cost']:,}` Dollars!\n"
            f"It generates 💰 `${biz['payout']:,}` Dollars ({cycle_txt}). Use `/business collect` when ready!"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@business_group.command(name="portfolio", description="View all of your owned businesses and collection timers.")
async def business_portfolio(interaction: discord.Interaction):
    eco_u = get_eco_user(interaction.user.id)
    owned = eco_u.get("businesses", {})
    if not owned:
        await interaction.response.send_message(
            "You don't own any businesses yet. Check `/business shop` to get started!", ephemeral=True
        )
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    lines = []
    for key, state in owned.items():
        if key not in BUSINESSES:
            continue
        biz = BUSINESSES[key]
        if biz["one_time"]:
            status = "✅ **One-Time Payout Claimed**" if state.get("claimed_once") else "🟢 **READY TO COLLECT!**"
        else:
            cd_sec = biz["hours"] * 3600
            elapsed = now_ts - state.get("last_collected_ts", 0)
            if elapsed >= cd_sec:
                status = "🟢 **READY TO COLLECT!**"
            else:
                status = f"⏳ Ready in `{format_seconds(cd_sec - elapsed)}`"
        lines.append(f"• **{biz['name']}** — 💰 `${biz['payout']:,}` | {status}")

    embed = discord.Embed(
        title=f"🏢 {interaction.user.display_name}'s Business Portfolio ({len(lines)}/26)",
        description="\n".join(lines),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@business_group.command(name="collect", description="Collect all ready income from your owned businesses.")
async def business_collect(interaction: discord.Interaction):
    eco_u = get_eco_user(interaction.user.id)
    owned = eco_u.get("businesses", {})
    if not owned:
        await interaction.response.send_message("You don't own any businesses yet!", ephemeral=True)
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    total_collected = 0
    collected_names = []
    waiting_lines = []

    for key, state in owned.items():
        if key not in BUSINESSES:
            continue
        biz = BUSINESSES[key]
        if biz["one_time"]:
            if not state.get("claimed_once"):
                state["claimed_once"] = True
                total_collected += biz["payout"]
                collected_names.append(f"**{biz['name']}** (+`${biz['payout']:,}`)")
            else:
                waiting_lines.append(f"• {biz['name']}: *One-time payout already claimed*")
        else:
            cd_sec = biz["hours"] * 3600
            elapsed = now_ts - state.get("last_collected_ts", 0)
            if elapsed >= cd_sec:
                state["last_collected_ts"] = now_ts
                total_collected += biz["payout"]
                collected_names.append(f"**{biz['name']}** (+`${biz['payout']:,}`)")
            else:
                waiting_lines.append(f"• {biz['name']}: Ready in `{format_seconds(cd_sec - elapsed)}`")

    if total_collected == 0:
        embed = discord.Embed(
            title="⏳ No Business Income Ready Yet",
            description="\n".join(waiting_lines[:15]),
            color=BRAND_COLOR,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    eco_u["cash"] += total_collected
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(interaction.user.id, eco_u)

    desc = (
        f"Collected 💰 `${total_collected:,}` Dollars into your wallet!\n\n"
        f"**Collected From:**\n" + "\n".join(f"✅ {n}" for n in collected_names)
    )
    if waiting_lines:
        desc += "\n\n**Still on Cooldown:**\n" + "\n".join(waiting_lines[:10])

    embed = discord.Embed(
        title="💰 Business Revenue Collected",
        description=desc,
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


bot.tree.add_command(business_group)


# ==========================================
# 15. CASINO GAMES (CHANNEL 1342232302343684146 ONLY)
# ==========================================
@bot.tree.command(name="roulette", description="Bet on Roulette in the economy channel (30s cooldown).")
@app_commands.describe(
    bet="Amount of cash to wager",
    choice="Pick 'red', 'black', 'green', or a number 0–36",
)
async def play_roulette(interaction: discord.Interaction, bet: int, choice: str):
    if not check_economy_channel(interaction):
        await interaction.response.send_message(
            f"🎰 Casino games can only be played in <#{ECONOMY_GAME_CHANNEL_ID}>!", ephemeral=True
        )
        return

    eco_u = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    elapsed = now_ts - eco_u.get("last_roulette_ts", 0)
    if elapsed < 30:
        await interaction.response.send_message(
            f"⏳ Roulette cooldown active! Try again in **{format_seconds(30 - elapsed)}**.", ephemeral=True
        )
        return

    if bet <= 0 or eco_u["cash"] < bet:
        await interaction.response.send_message(
            f"Invalid bet. You have 💰 `${eco_u['cash']:,}` in cash.", ephemeral=True
        )
        return

    clean_choice = choice.strip().lower()
    valid_colors = {"red", "black", "green"}
    is_num = clean_choice.isdigit() and 0 <= int(clean_choice) <= 36
    if clean_choice not in valid_colors and not is_num:
        await interaction.response.send_message(
            "Choose `red`, `black`, `green`, or a number from `0` to `36`.", ephemeral=True
        )
        return

    eco_u["cash"] -= bet
    eco_u["last_roulette_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts

    red_numbers = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
    landed_num = random.randint(0, 36)
    if landed_num == 0:
        landed_color = "green"
        color_emoji = "🟢"
    elif landed_num in red_numbers:
        landed_color = "red"
        color_emoji = "🔴"
    else:
        landed_color = "black"
        color_emoji = "⚫"

    payout = 0
    if is_num and int(clean_choice) == landed_num:
        payout = bet * 36
    elif clean_choice == "green" and landed_color == "green":
        payout = bet * 14
    elif clean_choice in ("red", "black") and clean_choice == landed_color:
        payout = bet * 2

    if payout > 0:
        eco_u["cash"] += payout
        result_txt = f"🎉 **WINNER!** You won 💰 `${payout:,}` Dollars!"
    else:
        result_txt = f"💀 **House Wins!** You lost 💰 `${bet:,}` Dollars."

    update_eco_user(interaction.user.id, eco_u)
    embed = discord.Embed(
        title="🎡 1HP Productions Casino — Roulette",
        description=(
            f"**Your Pick:** `{clean_choice.upper()}` • **Wager:** 💰 `${bet:,}`\n"
            f"**Ball Landed On:** {color_emoji} **{landed_num} ({landed_color.upper()})**\n\n"
            f"{result_txt}"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="blackjack", description="Play Blackjack against the dealer (30s cooldown).")
@app_commands.describe(bet="Amount of cash to wager")
async def play_blackjack(interaction: discord.Interaction, bet: int):
    if not check_economy_channel(interaction):
        await interaction.response.send_message(
            f"🃏 Blackjack can only be played in <#{ECONOMY_GAME_CHANNEL_ID}>!", ephemeral=True
        )
        return

    if interaction.user.id in ACTIVE_MINIGAME_USERS:
        await interaction.response.send_message("Finish your active game first!", ephemeral=True)
        return

    eco_u = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    elapsed = now_ts - eco_u.get("last_blackjack_ts", 0)
    if elapsed < 30:
        await interaction.response.send_message(
            f"⏳ Blackjack cooldown active! Try again in **{format_seconds(30 - elapsed)}**.", ephemeral=True
        )
        return

    if bet <= 0 or eco_u["cash"] < bet:
        await interaction.response.send_message(
            f"Invalid bet. You have 💰 `${eco_u['cash']:,}` in cash.", ephemeral=True
        )
        return

    eco_u["cash"] -= bet
    eco_u["last_blackjack_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts
    update_eco_user(interaction.user.id, eco_u)

    player_cards = [draw_card(), draw_card()]
    dealer_cards = [draw_card(), draw_card()]
    view = BlackjackView(interaction.user.id, bet, player_cards, dealer_cards)

    if calculate_hand(player_cards) == 21:
        payout = int(bet * 2.5)
        eco_u["cash"] += payout
        update_eco_user(interaction.user.id, eco_u)
        view.finished = True
        for item in view.children:
            item.disabled = True
        embed = view.build_embed(
            reveal_dealer=True,
            status_text=f"🔥 **NATURAL BLACKJACK!** You won 💰 `${payout:,}` Dollars!",
        )
        await interaction.response.send_message(embed=embed, view=view)
        return

    ACTIVE_MINIGAME_USERS.add(interaction.user.id)
    await interaction.response.send_message(embed=view.build_embed(reveal_dealer=False), view=view)


@bot.tree.command(name="coinflip", description="Flip a coin (max $50,000 bet, 30s cooldown).")
@app_commands.describe(side="Heads or Tails", bet="Amount of cash to wager (max $50,000)")
@app_commands.choices(
    side=[app_commands.Choice(name="Heads", value="heads"), app_commands.Choice(name="Tails", value="tails")]
)
async def play_coinflip(interaction: discord.Interaction, side: app_commands.Choice[str], bet: int):
    if not check_economy_channel(interaction):
        await interaction.response.send_message(
            f"🪙 Coinflip can only be played in <#{ECONOMY_GAME_CHANNEL_ID}>!", ephemeral=True
        )
        return

    if bet <= 0 or bet > 50000:
        await interaction.response.send_message(
            "🚫 Coinflip bets must be between 💰 `$1` and `$50,000` Dollars.", ephemeral=True
        )
        return

    eco_u = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    elapsed = now_ts - eco_u.get("last_coinflip_ts", 0)
    if elapsed < 30:
        await interaction.response.send_message(
            f"⏳ Coinflip cooldown active! Try again in **{format_seconds(3 - elapsed)}**.", ephemeral=True
        )
        return

    if eco_u["cash"] < bet:
        await interaction.response.send_message(
            f"You only have 💰 `${eco_u['cash']:,}` in cash.", ephemeral=True
        )
        return

    eco_u["cash"] -= bet
    eco_u["last_coinflip_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts

    result = random.choice(["heads", "tails"])
    if result == side.value:
        payout = bet * 2
        eco_u["cash"] += payout
        outcome = f"🎉 **It landed on {result.upper()}!** You won 💰 `${payout:,}` Dollars!"
    else:
        outcome = f"💀 **It landed on {result.upper()}!** You lost 💰 `${bet:,}` Dollars."

    update_eco_user(interaction.user.id, eco_u)
    embed = discord.Embed(
        title="🪙 1HP Productions — Coinflip",
        description=f"**Your Call:** `{side.name}` • **Bet:** 💰 `${bet:,}`\n\n{outcome}",
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


# ==========================================
# 16. BEAST BATTLE GROUP (/beast shop, buy_crate, inventory, battle, sudden_death, leaderboard)
# ==========================================
beast_group = app_commands.Group(name="beast", description="1HP Productions Beast Battle RPG & Crates.")


@beast_group.command(name="shop", description="View the 6 Beastmaster Crates & Tiers (private view).")
async def beast_shop(interaction: discord.Interaction):
    eco_u = get_eco_user(interaction.user.id)

    embed = discord.Embed(
        title="🦁 1HP Productions — Beastmaster Crate Shop",
        description=(
            f"**Your Crowns:** 👑 `{eco_u['crowns']:,}` • **Your Cash:** 💰 `${eco_u['cash']:,}`\n"
            "*Crates have a **24-hour** purchase cooldown. Stronger beasts have lower drop rates; "
            "duplicate pulls convert into a partial Crown refund!*\n\n"
            "**Tier 1 — Rookie Handler Crate** (`rookie`)\n"
            "• Cost: **5 👑 Crowns** | Power Range: `3 – 15` (20 Beasts)\n\n"
            "**Tier 2 — Apex Hunter Crate** (`hunter`)\n"
            "• Cost: **30 👑 Crowns** | Power Range: `16 – 30` (9 Beasts)\n\n"
            "**Tier 3 — Predator Slayer Crate** (`slayer`)\n"
            "• Cost: **50 👑 Crowns** | Power Range: `33 – 49` (8 Beasts)\n\n"
            "**Tier 4 — Heavyweight Tamer Crate** (`tamer`)\n"
            "• Cost: **100 👑 Crowns** | Power Range: `53 – 72` (8 Beasts)\n\n"
            "**Tier 5 — Apex Warden Crate** (`warden`)\n"
            "• Cost: **150 👑 Crowns** | Power Range: `75 – 94` (7 Beasts)\n\n"
            "**Tier 6 — Mythic Beastmaster Crate** (`mythic`)\n"
            "• Cost: **275 👑 Crowns + 💰 $1,000,000 Dollars** | Power Range: `95 – 100` (5 Beasts)\n\n"
            "*Use `/beast buy_crate` to unbox a random beast!*"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@beast_group.command(name="buy_crate", description="Purchase and open a random Beastmaster Crate (24h cooldown).")
@app_commands.describe(crate="Select which Beastmaster Crate to buy")
@app_commands.choices(
    crate=[
        app_commands.Choice(name="Rookie Handler Crate (5 Crowns)", value="rookie"),
        app_commands.Choice(name="Apex Hunter Crate (30 Crowns)", value="hunter"),
        app_commands.Choice(name="Predator Slayer Crate (50 Crowns)", value="slayer"),
        app_commands.Choice(name="Heavyweight Tamer Crate (100 Crowns)", value="tamer"),
        app_commands.Choice(name="Apex Warden Crate (150 Crowns)", value="warden"),
        app_commands.Choice(name="Mythic Beastmaster Crate (275 Crowns + $1,000,000)", value="mythic"),
    ]
)
async def beast_buy_crate(interaction: discord.Interaction, crate: app_commands.Choice[str]):
    eco_u = get_eco_user(interaction.user.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())

    elapsed = now_ts - eco_u.get("last_crate_ts", 0)
    if elapsed < 86400:
        await interaction.response.send_message(
            f"⏳ Crate cooldown active! You can buy another crate in **{format_seconds(86400 - elapsed)}**.",
            ephemeral=True,
        )
        return

    c_info = CRATES[crate.value]
    if eco_u["crowns"] < c_info["crowns"]:
        await interaction.response.send_message(
            f"You need **👑 {c_info['crowns']} Crowns** for the **{c_info['name']}** "
            f"(Current Crowns: 👑 `{eco_u['crowns']}`).",
            ephemeral=True,
        )
        return

    if eco_u["cash"] < c_info["dollars"]:
        await interaction.response.send_message(
            f"You need **💰 ${c_info['dollars']:,} Dollars** in cash for the **{c_info['name']}** "
            f"(Current Cash: 💰 `${eco_u['cash']:,}`).",
            ephemeral=True,
        )
        return

    eco_u["crowns"] -= c_info["crowns"]
    eco_u["cash"] -= c_info["dollars"]
    eco_u["last_crate_ts"] = now_ts
    eco_u["last_eco_active_ts"] = now_ts

    pool_names = [a[0] for a in c_info["animals"]]
    pool_weights = [a[1] for a in c_info["animals"]]
    pulled_animal = random.choices(pool_names, weights=pool_weights, k=1)[0]
    animal_stats = ANIMALS[pulled_animal]

    if pulled_animal in eco_u["animals"]:
        refund = c_info["refund_crowns"]
        eco_u["crowns"] += refund
        outcome_line = (
            f"♻️ **Duplicate Pull!** You already own **{pulled_animal}**, so it was converted into "
            f"a partial refund of **+{refund} 👑 Crowns**!"
        )
    else:
        eco_u["animals"].append(pulled_animal)
        outcome_line = (
            f"✨ **NEW BEAST UNLOCKED!** **{pulled_animal}** has been added to your roster!"
        )

    update_eco_user(interaction.user.id, eco_u)
    new_tier = await sync_beast_tier_roles(interaction.user, eco_u)
    tier_note = f"\n🏅 You unlocked the **{new_tier}** role!" if new_tier else ""

    embed = discord.Embed(
        title=f"📦 {c_info['name']} Opened!",
        description=(
            f"**Pulled Beast:** `{pulled_animal}`\n"
            f"**Rarity:** `{animal_stats['rarity']}` • **Power:** `{animal_stats['power']}`\n"
            f"**Favored Biome(s):** `{', '.join(animal_stats['biomes'])}`\n\n"
            f"{outcome_line}{tier_note}"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@beast_group.command(name="inventory", description="View your owned beasts, stats, and Beastmaster rank.")
@app_commands.describe(member="Member to inspect (optional)")
async def beast_inventory(interaction: discord.Interaction, member: discord.Member | None = None):
    target = member or interaction.user
    eco_u = get_eco_user(target.id)
    owned_list = eco_u.get("animals", ["Chicken"])

    sorted_beasts = sorted(
        owned_list, key=lambda name: ANIMALS.get(name, {}).get("power", 1), reverse=True
    )
    lines = []
    for name in sorted_beasts:
        st = ANIMALS.get(name, {"power": 1, "rarity": "Starter", "biomes": ["Temperate Grassland"]})
        lines.append(f"• **{name}** — Power: `{st['power']}` | `{st['rarity']}` | 🌍 {', '.join(st['biomes'][:2])}")

    embed = discord.Embed(
        title=f"🦁 {target.display_name}'s Beast Roster ({len(owned_list)} Beasts)",
        description=(
            f"**Total Wins:** `{eco_u.get('beast_wins', 0)}` • **Crowns:** 👑 `{eco_u.get('crowns', 0)}`\n"
            f"**Current Loss Streak:** `{eco_u.get('beast_loss_streak', 0)}/3`\n\n"
            + "\n".join(lines[:25])
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=(member is None))


@beast_group.command(name="battle", description="Challenge another player to a Beast Battle in the economy channel.")
@app_commands.describe(
    opponent="Player you want to challenge",
    animal="Exact name of your beast from /beast inventory",
    bet="Optional cash wager (0 for friendly; opponent must match within 0.5x–3x)",
)
async def beast_battle(
    interaction: discord.Interaction,
    opponent: discord.Member,
    animal: str,
    bet: int = 0,
):
    if not check_economy_channel(interaction):
        await interaction.response.send_message(
            f"⚔️ Beast Battles can only be fought in <#{ECONOMY_GAME_CHANNEL_ID}>!", ephemeral=True
        )
        return

    if opponent.bot or opponent.id == interaction.user.id:
        await interaction.response.send_message("You cannot battle yourself or a bot.", ephemeral=True)
        return

    if interaction.user.id in ACTIVE_MINIGAME_USERS or opponent.id in ACTIVE_MINIGAME_USERS:
        await interaction.response.send_message(
            "One of the players is already in an active game or battle!", ephemeral=True
        )
        return

    c_eco = get_eco_user(interaction.user.id)
    o_eco = get_eco_user(opponent.id)
    now_ts = int(datetime.now(timezone.utc).timestamp())

    # 10-minute global battle cooldown
    if now_ts - c_eco.get("last_battle_ts", 0) < 600:
        rem = format_seconds(600 - (now_ts - c_eco["last_battle_ts"]))
        await interaction.response.send_message(
            f"⏳ Your beasts are resting! You can battle again in **{rem}**.", ephemeral=True
        )
        return
    if now_ts - o_eco.get("last_battle_ts", 0) < 600:
        rem = format_seconds(600 - (now_ts - o_eco["last_battle_ts"]))
        await interaction.response.send_message(
            f"⏳ {opponent.mention}'s beasts are resting for **{rem}**.", ephemeral=True
        )
        return

    # 30-minute same-opponent cooldown
    last_vs_opp = c_eco.get("opponent_cooldowns", {}).get(str(opponent.id), 0)
    if now_ts - last_vs_opp < 1800:
        rem = format_seconds(1800 - (now_ts - last_vs_opp))
        await interaction.response.send_message(
            f"⏳ You already fought {opponent.mention} recently! Wait **{rem}** before rematching them.",
            ephemeral=True,
        )
        return

    matched_animal = next(
        (a for a in c_eco.get("animals", ["Chicken"]) if a.lower() == animal.strip().lower()),
        None,
    )
    if not matched_animal:
        await interaction.response.send_message(
            f"You do not own `{animal}`. Check `/beast inventory` for your exact beast names.",
            ephemeral=True,
        )
        return

    if bet < 0 or c_eco["cash"] < bet:
        await interaction.response.send_message(
            f"Invalid bet. You have 💰 `${c_eco['cash']:,}` in cash.", ephemeral=True
        )
        return

    biome_map = random.choice(BIOME_MAPS)
    ACTIVE_MINIGAME_USERS.add(interaction.user.id)
    ACTIVE_MINIGAME_USERS.add(opponent.id)

    view = BeastChallengeView(
        challenger_id=interaction.user.id,
        opponent_id=opponent.id,
        challenger_animal=matched_animal,
        challenger_bet=bet,
        biome_map=biome_map,
    )
    await interaction.response.send_message(
        content=f"{opponent.mention}, {interaction.user.mention} has challenged you to a **Beast Battle**!",
        embed=view.build_lobby_embed(),
        view=view,
    )


@beast_group.command(name="sudden_death", description="1HP Sudden Death: Pure 50/50 PvP wager (max $50,000).")
@app_commands.describe(opponent="Player to challenge", bet="Cash wager ($1 to $50,000)")
async def beast_sudden_death(interaction: discord.Interaction, opponent: discord.Member, bet: int):
    if not check_economy_channel(interaction):
        await interaction.response.send_message(
            f"💀 Sudden Death can only be played in <#{ECONOMY_GAME_CHANNEL_ID}>!", ephemeral=True
        )
        return

    if opponent.bot or opponent.id == interaction.user.id:
        await interaction.response.send_message("You cannot challenge yourself or a bot.", ephemeral=True)
        return

    if bet <= 0 or bet > 50000:
        await interaction.response.send_message(
            "🚫 Sudden Death bets must be between 💰 `$1` and `$50,000` Dollars.", ephemeral=True
        )
        return

    if interaction.user.id in ACTIVE_MINIGAME_USERS or opponent.id in ACTIVE_MINIGAME_USERS:
        await interaction.response.send_message("One of the players is already in an active game!", ephemeral=True)
        return

    c_eco = get_eco_user(interaction.user.id)
    o_eco = get_eco_user(opponent.id)
    if c_eco["cash"] < bet or o_eco["cash"] < bet:
        await interaction.response.send_message(
            "Both players must have at least the bet amount in cash on hand.", ephemeral=True
        )
        return

    ACTIVE_MINIGAME_USERS.add(interaction.user.id)
    ACTIVE_MINIGAME_USERS.add(opponent.id)

    view = SuddenDeathView(interaction.user.id, opponent.id, bet)
    embed = discord.Embed(
        title="💀 1HP SUDDEN DEATH CHALLENGE",
        description=(
            f"{interaction.user.mention} has challenged {opponent.mention} to **1HP Sudden Death**!\n\n"
            f"**Wager:** 💰 `${bet:,}` Dollars each (Winner takes 💰 `${bet * 2:,}`)\n"
            "**Rules:** Beasts do not matter—strict **50% / 50%** coin-edge elimination!"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(content=opponent.mention, embed=embed, view=view)


@beast_group.command(name="leaderboard", description="View the top Beast Battle Wins and Most Crowns.")
async def beast_leaderboard(interaction: discord.Interaction):
    eco = load_economy()
    top_wins = sorted(eco.items(), key=lambda x: x[1].get("beast_wins", 0), reverse=True)[:10]
    top_crowns = sorted(eco.items(), key=lambda x: x[1].get("crowns", 0), reverse=True)[:10]

    wins_lines = [
        f"**#{i + 1}** <@{uid}> — `{d.get('beast_wins', 0)}` Wins"
        for i, (uid, d) in enumerate(top_wins)
        if d.get("beast_wins", 0) > 0
    ]
    crown_lines = [
        f"**#{i + 1}** <@{uid}> — 👑 `{d.get('crowns', 0)}` Crowns"
        for i, (uid, d) in enumerate(top_crowns)
        if d.get("crowns", 0) > 0
    ]

    embed = discord.Embed(
        title="👑 1HP Productions — Beastmaster & Crown Leaderboards",
        color=BRAND_COLOR,
    )
    embed.add_field(
        name="⚔️ Most Beast Battle Wins",
        value="\n".join(wins_lines) if wins_lines else "No battles fought yet.",
        inline=True,
    )
    embed.add_field(
        name="👑 Most Crowns",
        value="\n".join(crown_lines) if crown_lines else "No crowns earned yet.",
        inline=True,
    )
    await interaction.response.send_message(embed=embed)


bot.tree.add_command(beast_group)


# ==========================================
# 17. FULL SERVER AUDIT LOGGING (CHANNEL 1342249369511923757)
# ==========================================
AUDIT_LOG_CHANNEL_ID = 1342249369511923757


async def fetch_audit_executor(
    guild: discord.Guild,
    action: discord.AuditLogAction,
    target_id: int | None = None,
    max_age_seconds: int = 10,
) -> str:
    """Finds who triggered an action via Discord's Audit Log within the last few seconds."""
    now = datetime.now(timezone.utc)
    try:
        async for entry in guild.audit_logs(limit=5, action=action):
            if (now - entry.created_at).total_seconds() > max_age_seconds:
                continue
            if target_id is None or (entry.target and entry.target.id == target_id):
                return f"{entry.user.mention} (`{entry.user}`)"
    except (discord.Forbidden, discord.HTTPException):
        return "Unknown *(Missing View Audit Log permission)*"
    return "Unknown / System"


async def send_audit_embed(guild: discord.Guild, embed: discord.Embed) -> None:
    if guild.id != GUILD_ID:
        return
    channel = guild.get_channel(AUDIT_LOG_CHANNEL_ID)
    if channel:
        try:
            await channel.send(embed=embed)
        except (discord.Forbidden, discord.HTTPException):
            pass


@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    if after.guild.id != GUILD_ID:
        return

    # 1. Role Additions & Removals
    if before.roles != after.roles:
        added = [r for r in after.roles if r not in before.roles]
        removed = [r for r in before.roles if r not in after.roles]
        if added or removed:
            executor = await fetch_audit_executor(
                after.guild, discord.AuditLogAction.member_role_update, after.id
            )
            embed = discord.Embed(
                title="📋 Audit Log — Member Roles Updated",
                color=BRAND_COLOR,
                timestamp=datetime.now(timezone.utc),
            )
            embed.set_thumbnail(url=after.display_avatar.url)
            embed.add_field(name="Member", value=f"{after.mention} (`{after.id}`)", inline=True)
            embed.add_field(name="Updated By", value=executor, inline=True)
            if added:
                embed.add_field(
                    name="Roles Added",
                    value=", ".join(r.mention for r in added),
                    inline=False,
                )
            if removed:
                embed.add_field(
                    name="Roles Removed",
                    value=", ".join(r.mention for r in removed),
                    inline=False,
                )
            await send_audit_embed(after.guild, embed)

    # 2. Server Nickname Changes
    if before.nick != after.nick:
        executor = await fetch_audit_executor(
            after.guild, discord.AuditLogAction.member_update, after.id
        )
        embed = discord.Embed(
            title="📋 Audit Log — Nickname Changed",
            color=BRAND_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        embed.add_field(name="Member", value=f"{after.mention} (`{after.id}`)", inline=True)
        embed.add_field(name="Changed By", value=executor, inline=True)
        embed.add_field(name="Before", value=f"`{before.nick or before.name}`", inline=True)
        embed.add_field(name="After", value=f"`{after.nick or after.name}`", inline=True)
        await send_audit_embed(after.guild, embed)


@bot.event
async def on_message_delete(message: discord.Message):
    if not message.guild or message.guild.id != GUILD_ID or message.author.bot:
        return

    executor = await fetch_audit_executor(
        message.guild, discord.AuditLogAction.message_delete, message.author.id
    )
    content = message.content[:1000] if message.content else "*[No text content — embed/attachment only]*"
    att_info = (
        "\n".join(f"• {a.filename} ({a.url})" for a in message.attachments)
        if message.attachments
        else None
    )

    embed = discord.Embed(
        title="🗑️ Audit Log — Message Deleted",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Author", value=f"{message.author.mention} (`{message.author.id}`)", inline=True)
    embed.add_field(name="Channel", value=message.channel.mention, inline=True)
    embed.add_field(name="Deleted By", value=executor if executor != "Unknown / System" else f"{message.author.mention} *(Self or Bulk)*", inline=True)
    embed.add_field(name="Message Content", value=f"```{content}```", inline=False)
    if att_info:
        embed.add_field(name="Attachments", value=att_info[:1000], inline=False)
    await send_audit_embed(message.guild, embed)


@bot.event
async def on_message_edit(before: discord.Message, after: discord.Message):
    if not after.guild or after.guild.id != GUILD_ID or after.author.bot:
        return
    if before.content == after.content:
        return

    before_txt = before.content[:500] if before.content else "*[Empty]*"
    after_txt = after.content[:500] if after.content else "*[Empty]*"

    embed = discord.Embed(
        title="✏️ Audit Log — Message Edited",
        description=f"[Jump to Message]({after.jump_url})",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Author", value=f"{after.author.mention} (`{after.author.id}`)", inline=True)
    embed.add_field(name="Channel", value=after.channel.mention, inline=True)
    embed.add_field(name="Before", value=f"```{before_txt}```", inline=False)
    embed.add_field(name="After", value=f"```{after_txt}```", inline=False)
    await send_audit_embed(after.guild, embed)


@bot.event
async def on_guild_channel_create(channel: discord.abc.GuildChannel):
    if channel.guild.id != GUILD_ID:
        return
    executor = await fetch_audit_executor(
        channel.guild, discord.AuditLogAction.channel_create, channel.id
    )
    embed = discord.Embed(
        title="📁 Audit Log — Channel Created",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Channel", value=f"{channel.mention} (`#{channel.name}` | `{channel.id}`)", inline=True)
    embed.add_field(name="Type", value=f"`{str(channel.type).title()}`", inline=True)
    embed.add_field(name="Created By", value=executor, inline=True)
    await send_audit_embed(channel.guild, embed)


@bot.event
async def on_guild_channel_delete(channel: discord.abc.GuildChannel):
    if channel.guild.id != GUILD_ID:
        return
    executor = await fetch_audit_executor(
        channel.guild, discord.AuditLogAction.channel_delete, channel.id
    )
    embed = discord.Embed(
        title="🗑️ Audit Log — Channel Deleted",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Channel Name", value=f"`#{channel.name}` (`{channel.id}`)", inline=True)
    embed.add_field(name="Type", value=f"`{str(channel.type).title()}`", inline=True)
    embed.add_field(name="Deleted By", value=executor, inline=True)
    await send_audit_embed(channel.guild, embed)


@bot.event
async def on_guild_channel_update(before: discord.abc.GuildChannel, after: discord.abc.GuildChannel):
    if after.guild.id != GUILD_ID:
        return
    changes = []
    if before.name != after.name:
        changes.append(f"**Name:** `#{before.name}` → `#{after.name}`")
    if getattr(before, "topic", None) != getattr(after, "topic", None):
        changes.append("**Topic Updated**")
    if before.overwrites != after.overwrites:
        changes.append("**Channel Permissions Updated**")
    if not changes:
        return

    executor = await fetch_audit_executor(
        after.guild, discord.AuditLogAction.channel_update, after.id
    )
    embed = discord.Embed(
        title="⚙️ Audit Log — Channel Updated",
        description="\n".join(changes),
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Channel", value=f"{after.mention} (`{after.id}`)", inline=True)
    embed.add_field(name="Updated By", value=executor, inline=True)
    await send_audit_embed(after.guild, embed)


@bot.event
async def on_guild_role_create(role: discord.Role):
    if role.guild.id != GUILD_ID:
        return
    executor = await fetch_audit_executor(
        role.guild, discord.AuditLogAction.role_create, role.id
    )
    embed = discord.Embed(
        title="🏷️ Audit Log — Role Created",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Role", value=f"{role.mention} (`{role.name}` | `{role.id}`)", inline=True)
    embed.add_field(name="Created By", value=executor, inline=True)
    await send_audit_embed(role.guild, embed)


@bot.event
async def on_guild_role_delete(role: discord.Role):
    if role.guild.id != GUILD_ID:
        return
    executor = await fetch_audit_executor(
        role.guild, discord.AuditLogAction.role_delete, role.id
    )
    embed = discord.Embed(
        title="🗑️ Audit Log — Role Deleted",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Role Name", value=f"`@{role.name}` (`{role.id}`)", inline=True)
    embed.add_field(name="Deleted By", value=executor, inline=True)
    await send_audit_embed(role.guild, embed)


@bot.event
async def on_guild_role_update(before: discord.Role, after: discord.Role):
    if after.guild.id != GUILD_ID:
        return
    changes = []
    if before.name != after.name:
        changes.append(f"**Name:** `{before.name}` → `{after.name}`")
    if before.color != after.color:
        changes.append(f"**Color:** `{before.color}` → `{after.color}`")
    if before.permissions != after.permissions:
        changes.append("**Role Permissions Modified**")
    if not changes:
        return

    executor = await fetch_audit_executor(
        after.guild, discord.AuditLogAction.role_update, after.id
    )
    embed = discord.Embed(
        title="🛠️ Audit Log — Role Updated",
        description="\n".join(changes),
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="Role", value=f"{after.mention} (`{after.id}`)", inline=True)
    embed.add_field(name="Updated By", value=executor, inline=True)
    await send_audit_embed(after.guild, embed)


@bot.event
async def on_member_ban(guild: discord.Guild, user: discord.User | discord.Member):
    if guild.id != GUILD_ID:
        return
    executor = await fetch_audit_executor(guild, discord.AuditLogAction.ban, user.id)
    embed = discord.Embed(
        title="🔨 Audit Log — Member Banned",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="User", value=f"`{user}` (`{user.id}`)", inline=True)
    embed.add_field(name="Banned By", value=executor, inline=True)
    await send_audit_embed(guild, embed)


@bot.event
async def on_member_unban(guild: discord.Guild, user: discord.User):
    if guild.id != GUILD_ID:
        return
    executor = await fetch_audit_executor(guild, discord.AuditLogAction.unban, user.id)
    embed = discord.Embed(
        title="🔓 Audit Log — Member Unbanned",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name="User", value=f"`{user}` (`{user.id}`)", inline=True)
    embed.add_field(name="Unbanned By", value=executor, inline=True)
    await send_audit_embed(guild, embed)


@bot.event
async def on_voice_state_update(
    member: discord.Member, before: discord.VoiceState, after: discord.VoiceState
):
    if member.guild.id != GUILD_ID or member.bot:
        return
    if before.channel == after.channel:
        return

    if before.channel is None and after.channel is not None:
        desc = f"{member.mention} joined voice channel {after.channel.mention}."
        title = "🔊 Audit Log — Voice Join"
    elif before.channel is not None and after.channel is None:
        desc = f"{member.mention} left voice channel {before.channel.mention}."
        title = "🔇 Audit Log — Voice Leave"
    else:
        desc = f"{member.mention} moved from {before.channel.mention} to {after.channel.mention}."
        title = "🔁 Audit Log — Voice Move"

    embed = discord.Embed(
        title=title,
        description=desc,
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    await send_audit_embed(member.guild, embed)


# ==========================================
# 18. COMMUNITY, CREWS, QUESTS, TEMP VOICE, AUTO-MOD & SUGGESTIONS
# ==========================================
from datetime import time as dt_time
from zoneinfo import ZoneInfo

QOTD_CHANNEL_ID = 1562514508457451550
QOTD_ANSWER_CHANNEL_ID = 1561826064567767080
HALL_OF_FAME_CHANNEL_ID = 1582800195253706803

CREATE_VOICE_CHANNEL_ID = 1582807353571418193
SLEEP_VOICE_CHANNEL_ID = 1365779628278681700

SUGGEST_COMMAND_CHANNEL_ID = 1342232243409649696
SUGGEST_POST_CHANNEL_ID = 1399361765178998894

CREWS_FILE = os.path.join(DATA_DIR, "crews.json")
HALL_OF_FAME_FILE = os.path.join(DATA_DIR, "hall_of_fame.json")
SUGGESTIONS_FILE = os.path.join(DATA_DIR, "suggestions.json")
QOTD_HISTORY_FILE = os.path.join(DATA_DIR, "qotd_history.json")


CREW_COLORS = {
    "red": ("Red", 0xE74C3C),
    "orange": ("Orange", 0xE67E22),
    "yellow": ("Yellow", 0xF1C40F),
    "green": ("Green", 0x2ECC71),
    "teal": ("Teal", 0x1ABC9C),
    "blue": ("Blue", 0x3498DB),
    "purple": ("Purple", 0x9B59B6),
    "pink": ("Pink", 0xE91E63),
    "brown": ("Brown", 0x8B5A2B),
    "white": ("White", 0xFFFFFF),
    "grey": ("Grey", 0x95A5A6),
    "black": ("Black", 0x111111),
}

QOTD_QUESTIONS = [
    "If you could wake up tomorrow with one skill completely mastered, what would it be?",
    "What is a game you could play for 1,000 hours and never get tired of?",
    "If you won $10,000,000 today, what is the very first thing you are buying?",
    "What is the most underrated food combination that everyone else sleeps on?",
    "If you could live inside any video game or movie world for a week, which one are you picking?",
    "What is one rule you think every Discord server should have?",
    "Would you rather have unlimited money in real life or a superpower of your choice?",
    "What is the funniest moment you have ever experienced while gaming with friends?",
    "If you were stranded on an island with only 3 items, what are you bringing?",
    "What song never gets skipped whenever it comes on your playlist?",
    "If you could start any business in real life with zero startup costs, what would it be?",
    "What is the hardest boss fight or level you have ever beaten in a game?",
    "Night owl or early bird—and what is your go-to late-night snack?",
    "If you could meet any athlete, artist, or creator for dinner, who would it be?",
    "What is one thing on your bucket list you are determined to do before you turn 30?",
]

# Runtime Trackers
TEMP_VOICE_CHANNELS: dict[int, int] = {}  # voice_channel_id -> owner_id
VOICE_ACTIVE_SINCE: dict[int, float] = {}  # user_id -> timestamp when joined unmuted
RECENT_MSG_TIMESTAMPS: dict[int, list[float]] = {}
RECENT_MSG_CONTENT: dict[int, tuple[str, int]] = {}
RECENT_JOIN_TIMESTAMPS: list[float] = []
GLOBAL_LAST_SUGGESTION_TS: int = 0
USER_LAST_SUGGESTION_TS: dict[int, int] = {}


# ------------------------------------------
# A. DAILY QOTD SCHEDULER (5:00 PM EST)
# ------------------------------------------
@tasks.loop(time=dt_time(hour=17, minute=0, tzinfo=ZoneInfo("America/New_York")))
async def daily_qotd_loop():
    guild = bot.get_guild(GUILD_ID)
    if not guild:
        return
    qotd_channel = guild.get_channel(QOTD_CHANNEL_ID)
    if not qotd_channel:
        return

    history = load_json_file(QOTD_HISTORY_FILE, {"used": []})
    used = history.get("used", [])
    available = [q for q in QOTD_QUESTIONS if q not in used]
    if not available:
        used = []
        available = list(QOTD_QUESTIONS)

    chosen_q = random.choice(available)
    used.append(chosen_q)
    history["used"] = used
    save_json_file(QOTD_HISTORY_FILE, history)

    qotd_role = guild.get_role(QOTD_PING_ROLE_ID)
    ping_text = qotd_role.mention if qotd_role else ""

    embed = discord.Embed(
        title="❓ 1HP Productions — Question of the Day",
        description=(
            f"**{chosen_q}**\n\n"
            f"💬 **Join the Discussion:** Head over to <#{QOTD_ANSWER_CHANNEL_ID}> and share your answer with the community!"
        ),
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_footer(text="1HP Productions • Daily Community Prompt (5:00 PM EST)")
    await qotd_channel.send(
        content=ping_text,
        embed=embed,
        allowed_mentions=discord.AllowedMentions(roles=True),
    )


@daily_qotd_loop.before_loop
async def before_daily_qotd():
    await bot.wait_until_ready()


# ------------------------------------------
# B. ADMIN-ONLY HALL OF FAME (⭐ REACTION -> 1582800195253706803)
# ------------------------------------------
@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    if payload.guild_id != GUILD_ID or str(payload.emoji) != "⭐":
        return

    guild = bot.get_guild(GUILD_ID)
    if not guild:
        return

    member = payload.member or guild.get_member(payload.user_id)
    if not member or member.bot:
        return

    admin_role = guild.get_role(ADMIN_ROLE_ID)
    is_admin = member.guild_permissions.administrator or (admin_role in member.roles if admin_role else False)
    if not is_admin:
        return

    hof_data = load_json_file(HALL_OF_FAME_FILE, {"starred_ids": []})
    if payload.message_id in hof_data["starred_ids"]:
        return

    source_channel = guild.get_channel(payload.channel_id)
    hof_channel = guild.get_channel(HALL_OF_FAME_CHANNEL_ID)
    if not source_channel or not hof_channel or source_channel.id == HALL_OF_FAME_CHANNEL_ID:
        return

    try:
        message = await source_channel.fetch_message(payload.message_id)
    except (discord.NotFound, discord.Forbidden, discord.HTTPException):
        return

    hof_data["starred_ids"].append(payload.message_id)
    save_json_file(HALL_OF_FAME_FILE, hof_data)

    embed = discord.Embed(
        title="⭐ 1HP Productions — Hall of Fame",
        description=message.content if message.content else "*[Media / Attachment Post]*",
        color=0xF1C40F,
        timestamp=message.created_at,
    )
    embed.set_author(
        name=f"{message.author.display_name} ({message.author})",
        icon_url=message.author.display_avatar.url,
    )
    embed.add_field(name="Channel", value=source_channel.mention, inline=True)
    embed.add_field(name="Inducted By", value=member.mention, inline=True)
    embed.add_field(name="Original Message", value=f"[Jump to Message]({message.jump_url})", inline=True)

    if message.attachments:
        first_att = message.attachments[0]
        if first_att.content_type and first_att.content_type.startswith("image/"):
            embed.set_image(url=first_att.url)

    await hof_channel.send(embed=embed)


# ------------------------------------------
# C. SYNDICATE CREW SYSTEM (MAX 12 CREWS, 12 COLORS, MAX 10 MEMBERS, $100K)
# ------------------------------------------
def load_crews() -> dict:
    return load_json_file(CREWS_FILE, {})


def save_crews(data: dict) -> None:
    save_json_file(CREWS_FILE, data)


def get_user_crew(user_id: int, crews: dict) -> tuple[str | None, dict | None]:
    for c_key, c_data in crews.items():
        if user_id in c_data.get("members", []):
            return c_key, c_data
    return None, None


crew_group = app_commands.Group(name="crew", description="Create, manage, and compete in 1HP Syndicate Crews.")


@crew_group.command(name="create", description="Found a Syndicate Crew ($100,000 cash, max 12 crews server-wide).")
@app_commands.describe(name="Unique crew name", color="Unique crew color")
@app_commands.choices(
    color=[app_commands.Choice(name=label, value=key) for key, (label, _) in CREW_COLORS.items()]
)
async def crew_create(interaction: discord.Interaction, name: str, color: app_commands.Choice[str]):
    crews = load_crews()
    if len(crews) >= 12:
        await interaction.response.send_message(
            "🚫 All **12** Syndicate Crew slots in 1HP Productions are currently full!", ephemeral=True
        )
        return

    existing_key, _ = get_user_crew(interaction.user.id, crews)
    if existing_key:
        await interaction.response.send_message(
            "🚫 You are already in a crew! Leave or disband your current crew first.", ephemeral=True
        )
        return

    clean_name = name.strip()
    if len(clean_name) < 2 or len(clean_name) > 28:
        await interaction.response.send_message("Crew name must be between 2 and 28 characters.", ephemeral=True)
        return

    for c_data in crews.values():
        if c_data["name"].lower() == clean_name.lower():
            await interaction.response.send_message(
                f"🚫 A crew named **{c_data['name']}** already exists!", ephemeral=True
            )
            return
        if c_data["color_key"] == color.value:
            await interaction.response.send_message(
                f"🚫 The color **{color.name}** is already claimed by **{c_data['name']}**!", ephemeral=True
            )
            return

    eco_u = get_eco_user(interaction.user.id)
    if eco_u["cash"] < 100000:
        await interaction.response.send_message(
            f"You need 💰 `$100,000` in **cash** to register a Syndicate Crew "
            f"(Current Cash: 💰 `${eco_u['cash']:,}`). Use `/withdraw` first!",
            ephemeral=True,
        )
        return

    color_label, color_hex = CREW_COLORS[color.value]
    role_id = None
    try:
        new_role = await interaction.guild.create_role(
            name=f"[{clean_name}]",
            color=discord.Color(color_hex),
            hoist=False,
            mentionable=True,
            reason=f"1HP Syndicate Crew created by {interaction.user}",
        )
        await interaction.user.add_roles(new_role, reason="Crew Founder")
        role_id = new_role.id
    except (discord.Forbidden, discord.HTTPException):
        pass

    eco_u["cash"] -= 100000
    update_eco_user(interaction.user.id, eco_u)

    crew_id = f"crew_{int(datetime.now(timezone.utc).timestamp())}"
    crews[crew_id] = {
        "name": clean_name,
        "color_key": color.value,
        "color_label": color_label,
        "color_hex": color_hex,
        "role_id": role_id,
        "leader_id": interaction.user.id,
        "members": [interaction.user.id],
        "vault": 0,
    }
    save_crews(crews)

    embed = discord.Embed(
        title=f"🏴 Syndicate Crew Founded — {clean_name}",
        description=(
            f"**Founder:** {interaction.user.mention}\n"
            f"**Crew Color:** `{color_label}`\n"
            f"**Roster:** `1 / 10` Members\n"
            "Use `/crew invite @player` to recruit up to 9 more members!"
        ),
        color=color_hex,
    )
    await interaction.response.send_message(embed=embed)


@crew_group.command(name="invite", description="Invite a player to join your Syndicate Crew (Leader only, max 10).")
@app_commands.describe(member="Player to invite")
async def crew_invite(interaction: discord.Interaction, member: discord.Member):
    if member.bot or member.id == interaction.user.id:
        await interaction.response.send_message("You cannot invite yourself or a bot.", ephemeral=True)
        return

    crews = load_crews()
    c_key, c_data = get_user_crew(interaction.user.id, crews)
    if not c_data or c_data["leader_id"] != interaction.user.id:
        await interaction.response.send_message("Only a Crew Leader can send invites.", ephemeral=True)
        return

    if len(c_data["members"]) >= 10:
        await interaction.response.send_message("🚫 Your crew is already at the maximum capacity of **10 members**.", ephemeral=True)
        return

    target_crew, _ = get_user_crew(member.id, crews)
    if target_crew:
        await interaction.response.send_message(f"{member.mention} is already in another crew!", ephemeral=True)
        return

    view = CrewInviteView(c_key, c_data["name"], member.id, interaction.user.id)
    embed = discord.Embed(
        title=f"🏴 Crew Recruitment — {c_data['name']}",
        description=f"{member.mention}, {interaction.user.mention} invited you to join **{c_data['name']}** (`{c_data['color_label']}`)!",
        color=c_data["color_hex"],
    )
    await interaction.response.send_message(content=member.mention, embed=embed, view=view)


class CrewInviteView(discord.ui.View):
    def __init__(self, crew_key: str, crew_name: str, target_id: int, leader_id: int):
        super().__init__(timeout=120)
        self.crew_key = crew_key
        self.crew_name = crew_name
        self.target_id = target_id
        self.leader_id = leader_id

    @discord.ui.button(label="Accept Crew Invite", style=discord.ButtonStyle.success, emoji="🤝")
    async def accept_invite(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.target_id:
            await interaction.response.send_message("This invite is not for you.", ephemeral=True)
            return

        crews = load_crews()
        c_data = crews.get(self.crew_key)
        if not c_data:
            await interaction.response.edit_message(content="This crew no longer exists.", embed=None, view=None)
            return
        if len(c_data["members"]) >= 10:
            await interaction.response.edit_message(content="This crew is now full (10/10).", embed=None, view=None)
            return
        existing, _ = get_user_crew(self.target_id, crews)
        if existing:
            await interaction.response.edit_message(content="You are already in a crew.", embed=None, view=None)
            return

        c_data["members"].append(self.target_id)
        crews[self.crew_key] = c_data
        save_crews(crews)

        if c_data.get("role_id"):
            role = interaction.guild.get_role(c_data["role_id"])
            if role:
                try:
                    await interaction.user.add_roles(role, reason="Joined 1HP Syndicate Crew")
                except (discord.Forbidden, discord.HTTPException):
                    pass

        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            content=f"🎉 {interaction.user.mention} officially joined **{self.crew_name}** (`{len(c_data['members'])}/10`)!",
            embed=None,
            view=self,
        )

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.secondary, emoji="✖️")
    async def decline_invite(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.target_id:
            return
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            content=f"{interaction.user.mention} declined the invite to **{self.crew_name}**.",
            embed=None,
            view=self,
        )


@crew_group.command(name="info", description="View your Syndicate Crew roster, color, and shared vault.")
async def crew_info(interaction: discord.Interaction):
    crews = load_crews()
    _, c_data = get_user_crew(interaction.user.id, crews)
    if not c_data:
        await interaction.response.send_message(
            "You are not in a crew. Found one for 💰 `$100,000` with `/crew create`!", ephemeral=True
        )
        return

    eco = load_economy()
    total_wins = sum(eco.get(str(uid), {}).get("beast_wins", 0) for uid in c_data["members"])
    roster = "\n".join(
        f"• <@{uid}> {'👑 *(Leader)*' if uid == c_data['leader_id'] else ''}"
        for uid in c_data["members"]
    )
    embed = discord.Embed(
        title=f"🏴 Syndicate Crew — {c_data['name']}",
        description=(
            f"**Color:** `{c_data['color_label']}` • **Members:** `{len(c_data['members'])}/10`\n"
            f"**Shared Crew Vault:** 💰 `${c_data.get('vault', 0):,}` Dollars\n"
            f"**Combined Beast Wins:** ⚔️ `{total_wins}`\n\n"
            f"**Roster:**\n{roster}"
        ),
        color=c_data["color_hex"],
    )
    await interaction.response.send_message(embed=embed)


@crew_group.command(name="vault", description="Deposit or withdraw Dollars from your Crew Vault.")
@app_commands.describe(action="Deposit or Withdraw (Leader only)", amount="Amount of Dollars")
@app_commands.choices(
    action=[app_commands.Choice(name="Deposit", value="deposit"), app_commands.Choice(name="Withdraw", value="withdraw")]
)
async def crew_vault(interaction: discord.Interaction, action: app_commands.Choice[str], amount: int):
    if amount <= 0:
        await interaction.response.send_message("Enter an amount greater than `$0`.", ephemeral=True)
        return

    crews = load_crews()
    c_key, c_data = get_user_crew(interaction.user.id, crews)
    if not c_data:
        await interaction.response.send_message("You are not in a crew.", ephemeral=True)
        return

    eco_u = get_eco_user(interaction.user.id)
    if action.value == "deposit":
        if eco_u["cash"] < amount:
            await interaction.response.send_message(
                f"You only have 💰 `${eco_u['cash']:,}` in cash.", ephemeral=True
            )
            return
        eco_u["cash"] -= amount
        c_data["vault"] = c_data.get("vault", 0) + amount
        msg = f"Deposited 💰 `${amount:,}` into **{c_data['name']}**'s Vault (New Total: 💰 `${c_data['vault']:,}`)."
    else:
        if c_data["leader_id"] != interaction.user.id:
            await interaction.response.send_message("Only the Crew Leader can withdraw from the Crew Vault.", ephemeral=True)
            return
        if c_data.get("vault", 0) < amount:
            await interaction.response.send_message(
                f"The Crew Vault only has 💰 `${c_data.get('vault', 0):,}`.", ephemeral=True
            )
            return
        c_data["vault"] -= amount
        eco_u["cash"] += amount
        msg = f"Withdrew 💰 `${amount:,}` from **{c_data['name']}**'s Vault."

    update_eco_user(interaction.user.id, eco_u)
    crews[c_key] = c_data
    save_crews(crews)
    await interaction.response.send_message(msg)


@crew_group.command(name="leave", description="Leave your current crew (or disband if you are the leader).")
async def crew_leave(interaction: discord.Interaction):
    crews = load_crews()
    c_key, c_data = get_user_crew(interaction.user.id, crews)
    if not c_data:
        await interaction.response.send_message("You are not in a crew.", ephemeral=True)
        return

    if c_data["leader_id"] == interaction.user.id:
        if c_data.get("role_id"):
            role = interaction.guild.get_role(c_data["role_id"])
            if role:
                try:
                    await role.delete(reason="Crew disbanded by leader")
                except (discord.Forbidden, discord.HTTPException):
                    pass
        del crews[c_key]
        save_crews(crews)
        await interaction.response.send_message(f"💥 You disbanded **{c_data['name']}**.")
    else:
        c_data["members"].remove(interaction.user.id)
        crews[c_key] = c_data
        save_crews(crews)
        if c_data.get("role_id"):
            role = interaction.guild.get_role(c_data["role_id"])
            if role:
                try:
                    await interaction.user.remove_roles(role, reason="Left crew")
                except (discord.Forbidden, discord.HTTPException):
                    pass
        await interaction.response.send_message(f"You left **{c_data['name']}**.")


@crew_group.command(name="kick", description="Kick a member from your Syndicate Crew (Leader only).")
@app_commands.describe(member="Crew member to remove")
async def crew_kick(interaction: discord.Interaction, member: discord.Member):
    crews = load_crews()
    c_key, c_data = get_user_crew(interaction.user.id, crews)
    if not c_data or c_data["leader_id"] != interaction.user.id:
        await interaction.response.send_message("Only the Crew Leader can kick members.", ephemeral=True)
        return
    if member.id == interaction.user.id or member.id not in c_data["members"]:
        await interaction.response.send_message("That user is not in your crew.", ephemeral=True)
        return

    c_data["members"].remove(member.id)
    crews[c_key] = c_data
    save_crews(crews)
    if c_data.get("role_id"):
        role = interaction.guild.get_role(c_data["role_id"])
        if role:
            try:
                await member.remove_roles(role, reason="Kicked from crew")
            except (discord.Forbidden, discord.HTTPException):
                pass
    await interaction.response.send_message(f"👢 {member.mention} was removed from **{c_data['name']}**.")


@crew_group.command(name="leaderboard", description="View all active Syndicate Crews ranked by Beast Wins & Vault.")
async def crew_leaderboard(interaction: discord.Interaction):
    crews = load_crews()
    if not crews:
        await interaction.response.send_message("No Syndicate Crews have been created yet!", ephemeral=True)
        return

    eco = load_economy()
    ranked = []
    for c_data in crews.values():
        wins = sum(eco.get(str(uid), {}).get("beast_wins", 0) for uid in c_data["members"])
        ranked.append((wins, c_data.get("vault", 0), c_data))

    ranked.sort(key=lambda x: (x[0], x[1]), reverse=True)
    lines = [
        f"**#{i + 1} {c['name']}** (`{c['color_label']}`) — ⚔️ `{wins}` Wins | 💰 `${vault:,}` Vault | `{len(c['members'])}/10` Members"
        for i, (wins, vault, c) in enumerate(ranked)
    ]
    embed = discord.Embed(
        title=f"🏴 1HP Productions — Syndicate Crews ({len(crews)}/12 Active)",
        description="\n".join(lines),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed)


@crew_group.command(name="admin_disband", description="Force-disband and delete any Syndicate Crew (Admin only).")
@app_commands.describe(crew_name="Exact name of the crew to remove", reason="Reason for disbanding")
async def crew_admin_disband(interaction: discord.Interaction, crew_name: str, reason: str = "Removed by Administration"):
    if not is_admin_or_high_rank(interaction):
        await interaction.response.send_message("Only Administrators can force-disband crews.", ephemeral=True)
        return

    crews = load_crews()
    target_key = next(
        (k for k, v in crews.items() if v["name"].lower() == crew_name.strip().lower()), None
    )
    if not target_key:
        await interaction.response.send_message(f"No crew found matching `{crew_name}`.", ephemeral=True)
        return

    removed = crews.pop(target_key)
    save_crews(crews)
    if removed.get("role_id"):
        role = interaction.guild.get_role(removed["role_id"])
        if role:
            try:
                await role.delete(reason=f"Crew force-disbanded by {interaction.user}: {reason}")
            except (discord.Forbidden, discord.HTTPException):
                pass

    await interaction.response.send_message(
        f"🔨 Crew **{removed['name']}** (`{removed['color_label']}`) was permanently disbanded by {interaction.user.mention}.\n**Reason:** {reason}"
    )


bot.tree.add_command(crew_group)


# ------------------------------------------
# D. SCALING DAILY QUESTS (+1 CROWN PER TASK, SCALES WITH COMPLETIONS)
# ------------------------------------------
def ensure_user_quests(user_id: int) -> dict:
    eco_u = get_eco_user(user_id)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    q_state = eco_u.get("daily_quests")

    if not q_state or now_ts - q_state.get("assigned_ts", 0) >= 86400:
        tier = eco_u.get("quest_difficulty_tier", 1)
        scale = 1 + ((tier - 1) * 0.35)
        pool = [
            {"type": "messages", "label": "Send {target} messages in chat", "target": max(10, int(15 * scale)), "progress": 0, "claimed": False},
            {"type": "work", "label": "Complete {target} /work shifts", "target": max(2, int(2 * scale)), "progress": 0, "claimed": False},
            {"type": "crime", "label": "Attempt {target} /crime heists", "target": max(1, int(2 * scale)), "progress": 0, "claimed": False},
            {"type": "beast_wins", "label": "Win {target} Beast Battles", "target": max(1, int(1 * scale)), "progress": 0, "claimed": False},
            {"type": "casino", "label": "Play {target} Casino games", "target": max(2, int(2 * scale)), "progress": 0, "claimed": False},
        ]
        chosen = random.sample(pool, 3)
        q_state = {"assigned_ts": now_ts, "tasks": chosen}
        eco_u["daily_quests"] = q_state
        update_eco_user(user_id, eco_u)
    return eco_u


def increment_quest_progress(user_id: int, quest_type: str, amount: int = 1) -> int:
    """Increments matching quest progress and auto-awards +1 Crown per newly completed task."""
    eco_u = ensure_user_quests(user_id)
    q_state = eco_u["daily_quests"]
    crowns_earned = 0
    all_done_before = all(t["claimed"] for t in q_state["tasks"])

    for task in q_state["tasks"]:
        if task["type"] == quest_type and not task["claimed"]:
            task["progress"] = min(task["target"], task["progress"] + amount)
            if task["progress"] >= task["target"]:
                task["claimed"] = True
                eco_u["crowns"] += 1
                crowns_earned += 1

    if not all_done_before and all(t["claimed"] for t in q_state["tasks"]):
        eco_u["quest_difficulty_tier"] = eco_u.get("quest_difficulty_tier", 1) + 1

    update_eco_user(user_id, eco_u)
    return crowns_earned


@bot.tree.command(name="quests", description="View your 3 daily challenges (each completed task awards +1 Crown!).")
async def view_daily_quests(interaction: discord.Interaction):
    eco_u = ensure_user_quests(interaction.user.id)
    q_state = eco_u["daily_quests"]
    tier = eco_u.get("quest_difficulty_tier", 1)
    now_ts = int(datetime.now(timezone.utc).timestamp())
    reset_in = format_seconds(max(1, 86400 - (now_ts - q_state["assigned_ts"])))

    lines = []
    for i, t in enumerate(q_state["tasks"], 1):
        desc = t["label"].format(target=t["target"])
        status = "✅ **COMPLETED (+1 👑)**" if t["claimed"] else f"`{t['progress']}/{t['target']}`"
        lines.append(f"**{i}.** {desc} — {status}")

    embed = discord.Embed(
        title=f"📜 Daily Quests — {interaction.user.display_name} (Difficulty Tier {tier})",
        description=(
            "Complete tasks to earn **+1 👑 Crown** each! Finishing all 3 increases your personal Difficulty Tier tomorrow.\n\n"
            + "\n".join(lines)
            + f"\n\n⏳ **New Quests In:** `{reset_in}`"
        ),
        color=BRAND_COLOR,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ------------------------------------------
# E. TEMP VOICE CHANNELS (UNDER 1582807353571418193) + 2H IDLE MOVE TO SLEEP (1365779628278681700)
# ------------------------------------------
class TempVoiceControlView(discord.ui.View):
    def __init__(self, owner_id: int, voice_channel_id: int):
        super().__init__(timeout=None)
        self.owner_id = owner_id
        self.voice_channel_id = voice_channel_id

    @discord.ui.button(label="Lock", style=discord.ButtonStyle.danger, emoji="🔒")
    async def lock_vc(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("Only the voice channel creator can use this.", ephemeral=True)
            return
        vc = interaction.guild.get_channel(self.voice_channel_id)
        if vc:
            await vc.set_permissions(interaction.guild.default_role, connect=False)
            await interaction.response.send_message("🔒 Your voice channel is now **locked**.", ephemeral=True)

    @discord.ui.button(label="Unlock", style=discord.ButtonStyle.success, emoji="🔓")
    async def unlock_vc(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("Only the voice channel creator can use this.", ephemeral=True)
            return
        vc = interaction.guild.get_channel(self.voice_channel_id)
        if vc:
            await vc.set_permissions(interaction.guild.default_role, connect=None)
            await interaction.response.send_message("🔓 Your voice channel is now **unlocked**.", ephemeral=True)

    @discord.ui.button(label="Set Limit (5)", style=discord.ButtonStyle.secondary, emoji="👥")
    async def limit_5_vc(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("Only the voice channel creator can use this.", ephemeral=True)
            return
        vc = interaction.guild.get_channel(self.voice_channel_id)
        if vc:
            new_limit = 0 if vc.user_limit == 5 else 5
            await vc.edit(user_limit=new_limit)
            label = "unlimited" if new_limit == 0 else "5 users"
            await interaction.response.send_message(f"👥 User limit set to **{label}**.", ephemeral=True)


@bot.listen("on_voice_state_update")
async def temp_vc_and_sleep_tracker(
    member: discord.Member, before: discord.VoiceState, after: discord.VoiceState
):
    if member.guild.id != GUILD_ID or member.bot:
        return

    now_ts = datetime.now(timezone.utc).timestamp()

    # Track unmuted voice presence for 2-hour Sleep Channel move
    if after.channel is None or after.channel.id == SLEEP_VOICE_CHANNEL_ID or after.self_mute:
        VOICE_ACTIVE_SINCE.pop(member.id, None)
    else:
        if before.channel != after.channel or before.self_mute != after.self_mute:
            VOICE_ACTIVE_SINCE[member.id] = now_ts

    # 1. Joined "Create Voice" (1582807353571418193)
    if after.channel and after.channel.id == CREATE_VOICE_CHANNEL_ID:
        hub = after.channel
        category = hub.category
        try:
            new_vc = await member.guild.create_voice_channel(
                name=f"🔊 {member.display_name}'s VC",
                category=category,
                position=hub.position + 1,
                reason=f"1HP Temp Voice created for {member}",
            )
            TEMP_VOICE_CHANNELS[new_vc.id] = member.id
            await member.move_to(new_vc)

            ctrl_embed = discord.Embed(
                title="🎙️ 1HP Temporary Voice Controls",
                description=(
                    f"Welcome {member.mention}! Use the buttons below to lock, unlock, or limit your voice room.\n"
                    "*This channel will automatically delete once everyone leaves.*"
                ),
                color=BRAND_COLOR,
            )
            await new_vc.send(
                content=member.mention,
                embed=ctrl_embed,
                view=TempVoiceControlView(member.id, new_vc.id),
            )
        except (discord.Forbidden, discord.HTTPException):
            pass

    # 2. Left a Temp Voice Channel -> Delete if empty
    if before.channel and before.channel.id in TEMP_VOICE_CHANNELS:
        vc = member.guild.get_channel(before.channel.id)
        if vc and len(vc.members) == 0:
            TEMP_VOICE_CHANNELS.pop(vc.id, None)
            try:
                await vc.delete(reason="1HP Temp Voice empty")
            except (discord.Forbidden, discord.HTTPException):
                pass


@tasks.loop(minutes=5)
async def voice_sleep_check_loop():
    """Moves unmuted users idle in voice for > 2 hours into the Sleep Channel (1365779628278681700)."""
    guild = bot.get_guild(GUILD_ID)
    if not guild:
        return
    sleep_vc = guild.get_channel(SLEEP_VOICE_CHANNEL_ID)
    if not isinstance(sleep_vc, discord.VoiceChannel):
        return

    now_ts = datetime.now(timezone.utc).timestamp()
    for uid, joined_ts in list(VOICE_ACTIVE_SINCE.items()):
        if now_ts - joined_ts < 7200:
            continue
        member = guild.get_member(uid)
        if not member or not member.voice or not member.voice.channel:
            VOICE_ACTIVE_SINCE.pop(uid, None)
            continue
        if member.voice.channel.id == SLEEP_VOICE_CHANNEL_ID or member.voice.self_mute:
            VOICE_ACTIVE_SINCE.pop(uid, None)
            continue
        try:
            await member.move_to(sleep_vc, reason="Idle unmuted in voice for over 2 hours")
            await member.edit(mute=True, reason="Moved to 1HP Sleep Channel")
        except (discord.Forbidden, discord.HTTPException):
            pass
        VOICE_ACTIVE_SINCE.pop(uid, None)


@voice_sleep_check_loop.before_loop
async def before_voice_sleep_check():
    await bot.wait_until_ready()


# ------------------------------------------
# F. ANTI-SPAM & BOT/RAID ALERT AUTO-MOD (PINGS ADMIN TEAM ONLY, NO AUTO-KICKS)
# ------------------------------------------
@bot.listen("on_message")
async def automod_and_quest_listener(message: discord.Message):
    if message.author.bot or not message.guild or message.guild.id != GUILD_ID:
        return

    # Track daily chat quest progress
    increment_quest_progress(message.author.id, "messages", 1)

    # Skip staff/admin from spam checks
    admin_role = message.guild.get_role(ADMIN_ROLE_ID)
    support_role = message.guild.get_role(SUPPORT_ROLE_ID)
    if (
        message.author.guild_permissions.administrator
        or (admin_role and admin_role in message.author.roles)
        or (support_role and support_role in message.author.roles)
    ):
        return

    now_ts = datetime.now(timezone.utc).timestamp()
    uid = message.author.id

    # 1. Rapid Flood Check (6+ messages in 5 seconds)
    timestamps = [t for t in RECENT_MSG_TIMESTAMPS.get(uid, []) if now_ts - t <= 5.0]
    timestamps.append(now_ts)
    RECENT_MSG_TIMESTAMPS[uid] = timestamps

    # 2. Duplicate Message Spam (4+ identical messages in a row)
    clean_content = message.content.strip().lower()
    prev_text, repeat_count = RECENT_MSG_CONTENT.get(uid, ("", 0))
    if clean_content and clean_content == prev_text:
        repeat_count += 1
    else:
        repeat_count = 1
    RECENT_MSG_CONTENT[uid] = (clean_content, repeat_count)

    # 3. Mass Mention (5+ pings) or Scam Links
    total_mentions = len(message.mentions) + len(message.role_mentions)
    scam_patterns = ("discord-nitro", "free-nitro", "steamcommunity-gift", "airdrop-nitro")
    has_scam_link = any(p in clean_content for p in scam_patterns)

    trigger_reason = None
    if len(timestamps) >= 6:
        trigger_reason = "Rapid Message Flood (6+ messages in 5 seconds)"
    elif repeat_count >= 4:
        trigger_reason = "Repeated Duplicate Message Spam (4+ identical messages)"
    elif total_mentions >= 5:
        trigger_reason = f"Mass Mention Spam ({total_mentions} pings in one message)"
    elif has_scam_link:
        trigger_reason = "Suspicious Phishing / Scam Link Detected"

    if trigger_reason:
        RECENT_MSG_TIMESTAMPS[uid] = []
        RECENT_MSG_CONTENT[uid] = ("", 0)
        try:
            await message.delete()
        except (discord.Forbidden, discord.HTTPException):
            pass
        try:
            await message.author.timeout(timedelta(minutes=10), reason=f"Auto-Mod: {trigger_reason}")
        except (discord.Forbidden, discord.HTTPException):
            pass

        mod_channel = message.guild.get_channel(MOD_LOG_CHANNEL_ID)
        if mod_channel:
            admin_ping = admin_role.mention if admin_role else ""
            alert_embed = discord.Embed(
                title="🚨 Auto-Mod Alert — Spam / Violation Blocked",
                description=(
                    f"**Member:** {message.author.mention} (`{message.author.id}`)\n"
                    f"**Channel:** {message.channel.mention}\n"
                    f"**Trigger:** `{trigger_reason}`\n"
                    "**Action Taken:** Message deleted + 10-minute timeout applied *(No kick/ban)*."
                ),
                color=0xE74C3C,
                timestamp=datetime.now(timezone.utc),
            )
            await mod_channel.send(
                content=admin_ping,
                embed=alert_embed,
                allowed_mentions=discord.AllowedMentions(roles=True),
            )


@bot.listen("on_member_join")
async def raid_and_bot_join_alert(member: discord.Member):
    if member.guild.id != GUILD_ID:
        return

    mod_channel = member.guild.get_channel(MOD_LOG_CHANNEL_ID)
    admin_role = member.guild.get_role(ADMIN_ROLE_ID)
    admin_ping = admin_role.mention if admin_role else ""

    # 1. Alert Admin Team immediately if a Bot / App joins
    if member.bot and mod_channel:
        verified_flag = "Verified Bot/App" if member.public_flags.verified_bot else "Unverified Bot/App"
        bot_embed = discord.Embed(
            title="🤖 Security Alert — Bot / App Added to Server",
            description=(
                f"**Bot:** {member.mention} (`{member}` | `{member.id}`)\n"
                f"**Status:** `{verified_flag}`\n"
                "Please verify that an authorized Administrator added this integration."
            ),
            color=0xE67E22,
            timestamp=datetime.now(timezone.utc),
        )
        await mod_channel.send(
            content=admin_ping,
            embed=bot_embed,
            allowed_mentions=discord.AllowedMentions(roles=True),
        )
        return

    # 2. Wave / Raid Join Alert ONLY (Does NOT kick or ban players)
    now_ts = datetime.now(timezone.utc).timestamp()
    RECENT_JOIN_TIMESTAMPS[:] = [t for t in RECENT_JOIN_TIMESTAMPS if now_ts - t <= 15.0]
    RECENT_JOIN_TIMESTAMPS.append(now_ts)

    if len(RECENT_JOIN_TIMESTAMPS) == 8 and mod_channel:
        raid_embed = discord.Embed(
            title="⚠️ High Join-Rate / Wave Alert (No Auto-Kicks)",
            description=(
                "**8+ accounts joined within the last 15 seconds.**\n"
                "No members were kicked (in case this is from a sponsor or giveaway wave), "
                "but Admin Team is being notified to monitor chat."
            ),
            color=0xF1C40F,
            timestamp=datetime.now(timezone.utc),
        )
        await mod_channel.send(
            content=admin_ping,
            embed=raid_embed,
            allowed_mentions=discord.AllowedMentions(roles=True),
        )


# ------------------------------------------
# G. SUGGESTION BOARD WITH AUTO-THREAD & COOLDOWNS (/suggest)
# ------------------------------------------
class SuggestionVoteView(discord.ui.View):
    def __init__(self, suggestion_id: str, up_count: int = 0, down_count: int = 0):
        super().__init__(timeout=None)
        self.suggestion_id = suggestion_id

        up_btn = discord.ui.Button(
            label=f"Upvote ({up_count})",
            style=discord.ButtonStyle.success,
            emoji="👍",
            custom_id=f"1hp_sug_up_{suggestion_id}",
        )
        down_btn = discord.ui.Button(
            label=f"Downvote ({down_count})",
            style=discord.ButtonStyle.danger,
            emoji="👎",
            custom_id=f"1hp_sug_down_{suggestion_id}",
        )
        up_btn.callback = self.vote_up
        down_btn.callback = self.vote_down
        self.add_item(up_btn)
        self.add_item(down_btn)

    async def process_vote(self, interaction: discord.Interaction, vote_type: str):
        all_sug = load_json_file(SUGGESTIONS_FILE, {})
        sug = all_sug.get(self.suggestion_id)
        if not sug:
            await interaction.response.send_message("Suggestion data not found.", ephemeral=True)
            return

        uid = interaction.user.id
        upvotes: list[int] = sug.get("upvotes", [])
        downvotes: list[int] = sug.get("downvotes", [])

        if vote_type == "up":
            if uid in upvotes:
                upvotes.remove(uid)
            else:
                upvotes.append(uid)
                if uid in downvotes:
                    downvotes.remove(uid)
        else:
            if uid in downvotes:
                downvotes.remove(uid)
            else:
                downvotes.append(uid)
                if uid in upvotes:
                    upvotes.remove(uid)

        sug["upvotes"] = upvotes
        sug["downvotes"] = downvotes
        all_sug[self.suggestion_id] = sug
        save_json_file(SUGGESTIONS_FILE, all_sug)

        updated_view = SuggestionVoteView(self.suggestion_id, len(upvotes), len(downvotes))
        await interaction.response.edit_message(view=updated_view)

    async def vote_up(self, interaction: discord.Interaction):
        await self.process_vote(interaction, "up")

    async def vote_down(self, interaction: discord.Interaction):
        await self.process_vote(interaction, "down")


@bot.tree.command(name="suggest", description="Submit a server or game suggestion (2h global / 24h personal cooldown).")
@app_commands.describe(idea="Your detailed suggestion for 1HP Productions")
async def submit_suggestion(interaction: discord.Interaction, idea: str):
    global GLOBAL_LAST_SUGGESTION_TS

    if interaction.channel_id != SUGGEST_COMMAND_CHANNEL_ID:
        await interaction.response.send_message(
            f"💡 Please run `/suggest` inside <#{SUGGEST_COMMAND_CHANNEL_ID}>!", ephemeral=True
        )
        return

    now_ts = int(datetime.now(timezone.utc).timestamp())
    uid = interaction.user.id

    # 24-hour personal cooldown
    user_elapsed = now_ts - USER_LAST_SUGGESTION_TS.get(uid, 0)
    if user_elapsed < 86400:
        await interaction.response.send_message(
            f"⏳ You can only submit one suggestion every **24 hours** (try again in **{format_seconds(86400 - user_elapsed)}**).",
            ephemeral=True,
        )
        return

    # 2-hour server-wide cooldown between any member's suggestion
    global_elapsed = now_ts - GLOBAL_LAST_SUGGESTION_TS
    if global_elapsed < 7200:
        await interaction.response.send_message(
            f"⏳ Someone submitted a suggestion recently! Global suggestion cooldown ends in **{format_seconds(7200 - global_elapsed)}**.",
            ephemeral=True,
        )
        return

    target_channel = interaction.guild.get_channel(SUGGEST_POST_CHANNEL_ID)
    if not target_channel:
        await interaction.response.send_message("Suggestions display channel not found.", ephemeral=True)
        return

    all_sug = load_json_file(SUGGESTIONS_FILE, {})
    sug_num = len(all_sug) + 1
    sug_id = f"SUG-{sug_num}"

    GLOBAL_LAST_SUGGESTION_TS = now_ts
    USER_LAST_SUGGESTION_TS[uid] = now_ts

    embed = discord.Embed(
        title=f"💡 Suggestion #{sug_num} (`{sug_id}`)",
        description=f"```{idea}```",
        color=BRAND_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_author(
        name=f"Submitted by {interaction.user.display_name}",
        icon_url=interaction.user.display_avatar.url,
    )
    embed.set_footer(text="Vote using the buttons below or join the discussion thread!")

    view = SuggestionVoteView(sug_id, 0, 0)
    posted_msg = await target_channel.send(embed=embed, view=view)

    try:
        await posted_msg.create_thread(
            name=f"Discussion — Suggestion #{sug_num}",
            auto_archive_duration=1440,
        )
    except (discord.Forbidden, discord.HTTPException):
        pass

    all_sug[sug_id] = {
        "suggestion_id": sug_id,
        "author_id": uid,
        "idea": idea,
        "message_id": posted_msg.id,
        "upvotes": [],
        "downvotes": [],
    }
    save_json_file(SUGGESTIONS_FILE, all_sug)

    await interaction.response.send_message(
        f"✅ Your suggestion (**{sug_id}**) has been posted in {target_channel.mention} with a discussion thread!",
        ephemeral=True,
    )


# ------------------------------------------
# START NEW BACKGROUND LOOPS & PERSISTENT VIEWS ON READY
# ------------------------------------------
@bot.listen("on_ready")
async def start_addon_loops():
    if not daily_qotd_loop.is_running():
        daily_qotd_loop.start()
    if not voice_sleep_check_loop.is_running():
        voice_sleep_check_loop.start()

    all_sug = load_json_file(SUGGESTIONS_FILE, {})
    for s_id, s_data in all_sug.items():
        bot.add_view(
            SuggestionVoteView(
                s_id,
                len(s_data.get("upvotes", [])),
                len(s_data.get("downvotes", [])),
            )
        )


# ==========================================
# RUN BOT FROM token.txt
# ==========================================
if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    TOKEN = os.getenv("DISCORD_TOKEN")
    if not TOKEN and os.path.exists("token.txt"):
        with open("token.txt", "r") as f:
            TOKEN = f.read().strip()
    bot.run(TOKEN)
