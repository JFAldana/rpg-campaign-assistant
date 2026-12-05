
import os
import random
import re
import discord
import aiohttp
from campaign_commands import campaign_group
from quest_commands import quest_group
from journal_commands import journal_group
from contact_commands import contact_support
from datetime_commands import current_time, session_time
from discord import app_commands
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
TEST_GUILD = discord.Object(id=1569521745721823232)

# Character management microservice URL
CHARACTER_SERVICE_URL = "http://127.0.0.1:5001"

# Configure Discord permissions
intents = discord.Intents.default()



# Create the custom Discord client
class RPGClient(discord.Client):
    async def setup_hook(self):
        # Remove previously registered global slash commands.
        tree.clear_commands(guild=None)
        global_commands = await tree.sync()
        print(f"Global commands remaining: {len(global_commands)}")

        # Publish commands directly to the test server.
        server_commands = await tree.sync(guild=TEST_GUILD)
        print(f"Synced {len(server_commands)} commands to test server")


client = RPGClient(intents=intents)
tree = app_commands.CommandTree(client)
tree.add_command(campaign_group, guild=TEST_GUILD)
tree.add_command(quest_group, guild=TEST_GUILD)
tree.add_command(journal_group, guild=TEST_GUILD)
tree.add_command(current_time, guild=TEST_GUILD)
tree.add_command(session_time, guild=TEST_GUILD)
tree.add_command(contact_support, guild=TEST_GUILD)


# Runs when the bot connects to Discord
@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


# First slash command /ping
@tree.command(name="ping", description="Check if the RPG bot is online", guild=TEST_GUILD)
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong! RPG Bot is online.")

# Second slash command /roll
@tree.command(name="roll", description="Roll dice using RPG notation", guild=TEST_GUILD)
@app_commands.describe(notation="Dice notation, such as 2d6+3")
async def roll(interaction: discord.Interaction, notation: str):

    # Check if the notation follows the correct format
    pattern = r"(\d+)d(\d+)([+-]\d+)?"
    match = re.fullmatch(pattern, notation.strip(), re.IGNORECASE)

    if not match:
        await interaction.response.send_message(
            "Invalid notation! Use something like 1d20 or 2d6+3.",
            ephemeral=True
        )
        return

    # Extract the numbers from the notation
    count = int(match.group(1))
    sides = int(match.group(2))
    modifier = int(match.group(3) or 0)

    # Prevent unreasonable dice rolls
    if not (1 <= count <= 100 and 2 <= sides <= 1000):
        await interaction.response.send_message(
            "Choose 1-100 dice, each with 2-1000 sides.",
            ephemeral=True
        )
        return

    # Roll each die and store the results
    rolls = []

    for _ in range(count):
        result = random.randint(1, sides)
        rolls.append(result)

    # Calculate the final total
    total = sum(rolls) + modifier

    # Send the results to Discord
    await interaction.response.send_message(
        f"🎲 Rolling {notation}\n"
        f"Dice: {rolls}\n"
        f"Modifier: {modifier:+d}\n"
        f"**Total: {total}**"
    )

# Third slash command /character-create
@tree.command(
    name="character-create",
    description="Create a new RPG character",
    guild=TEST_GUILD
)
@app_commands.describe(
    name="Your character's name",
    character_class="Your character's class",
    level="Your character's starting level"
)
async def character_create(
    interaction: discord.Interaction,
    name: str,
    character_class: str,
    level: int
):

    # Prepare character information for the microservice
    payload = {
        "discord_user_id": str(interaction.user.id),
        "name": name,
        "character_class": character_class,
        "level": level
    }

    # Acknowledge the Discord interaction
    await interaction.response.defer()

    try:
        # Establish an HTTP client session
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=5)
        ) as session:

            # Send a POST request to the microservice
            async with session.post(
                f"{CHARACTER_SERVICE_URL}/characters",
                json=payload
            ) as response:

                data = await response.json()

                # Check whether character creation was successful
                if response.status == 201:
                    await interaction.followup.send(
                        f"Character created successfully!\n"
                        f"**ID:** {data['character_id']}\n"
                        f"**Name:** {data['name']}\n"
                        f"**Class:** {data['character_class']}\n"
                        f"**Level:** {data['level']}"
                    )

                else:
                    await interaction.followup.send(
                        data.get("error", "Character creation failed."),
                        ephemeral=True
                    )

    # Handle unavailable microservice
    except (aiohttp.ClientError, TimeoutError):
        await interaction.followup.send(
            "Character management service is unavailable.",
            ephemeral=True
        )

# Fourth slash command /character-view
@tree.command(
    name="character-view",
    description="View one of your saved RPG characters",
    guild=TEST_GUILD
)
@app_commands.describe(
    character_id="ID of the character you want to view"
)
async def character_view(
    interaction: discord.Interaction,
    character_id: int
):

    # Prepare the query parameters
    params = {
        "discord_user_id": str(interaction.user.id)
    }

    # Acknowledge the Discord interaction
    await interaction.response.defer()

    try:
        # Establish an HTTP client session
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=5)
        ) as session:

            # Send a GET request to the microservice
            async with session.get(
                f"{CHARACTER_SERVICE_URL}/characters/{character_id}",
                params=params
            ) as response:

                data = await response.json()

                # Check whether the character was found
                if response.status == 200:
                    await interaction.followup.send(
                        f"**Character Sheet**\n"
                        f"**ID:** {data['character_id']}\n"
                        f"**Name:** {data['name']}\n"
                        f"**Class:** {data['character_class']}\n"
                        f"**Level:** {data['level']}"
                    )

                else:
                    await interaction.followup.send(
                        data.get("error", "Character retrieval failed."),
                        ephemeral=True
                    )

    # Handle unavailable microservice
    except (aiohttp.ClientError, TimeoutError):
        await interaction.followup.send(
            "Character management service is unavailable.",
            ephemeral=True
        )

# Make sure the token exists
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing from .env")

# Start the bot
client.run(TOKEN)
