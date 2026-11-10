
import os
import random
import re
import discord
from database import initialize_database, create_character, get_character
from discord import app_commands
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
TEST_GUILD = discord.Object(id=1569521745721823232)

# Configure Discord permissions
intents = discord.Intents.default()



# Create the custom Discord client
class RPGClient(discord.Client):
    async def setup_hook(self):

        # Initialize the SQLite database
        initialize_database()
        print("Database initialized successfully")

        # Remove previously registered global slash commands.
        tree.clear_commands(guild=None)
        global_commands = await tree.sync()
        print(f"Global commands remaining: {len(global_commands)}")

        # Publish commands directly to the test server.
        server_commands = await tree.sync(guild=TEST_GUILD)
        print(f"Synced {len(server_commands)} commands to test server")


client = RPGClient(intents=intents)
tree = app_commands.CommandTree(client)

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
    # Validate the character information
    if not name.strip() or not character_class.strip():
        await interaction.response.send_message(
            "Character name and class cannot be empty.",
            ephemeral=True
        )
        return

    if level < 1 or level > 20:
        await interaction.response.send_message(
            "Character level must be between 1 and 20.",
            ephemeral=True
        )
        return

    # Save the character to SQLite
    character_id = create_character(
        interaction.user.id,
        name.strip(),
        character_class.strip(),
        level
    )

    # Confirm successful creation
    await interaction.response.send_message(
        f"Character created successfully!\n"
        f"**ID:** {character_id}\n"
        f"**Name:** {name}\n"
        f"**Class:** {character_class}\n"
        f"**Level:** {level}"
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
    character = get_character(
        interaction.user.id,
        character_id
    )

    # Check whether the character was found
    if character is None:
        await interaction.response.send_message(
            "Character not found. Check the ID and try again.",
            ephemeral=True
        )
        return

    # Unpack the database record
    saved_id, name, character_class, level = character

    await interaction.response.send_message(
        f"**Character Sheet**\n"
        f"**ID:** {saved_id}\n"
        f"**Name:** {name}\n"
        f"**Class:** {character_class}\n"
        f"**Level:** {level}"
    )

# Make sure the token exists
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing from .env")

# Start the bot
client.run(TOKEN)
