import discord
from discord import app_commands
from typing import Optional

from service_client import (
    send_request,
    JOURNAL_SERVICE_URL
)

from campaign_commands import send_error

from quest_commands import validate_campaign_membership


journal_group = app_commands.Group(
    name="journal",
    description="Manage your personal campaign journal",
    guild_only=True
)

def get_journal_scope(interaction, campaign_id):

    return {
        "discord_user_id": str(interaction.user.id),
        "discord_guild_id": str(interaction.guild_id),
        "campaign_id": campaign_id
    }

async def prepare_journal_command(
    interaction,
    campaign_id
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_campaign_membership(
        interaction,
        campaign_id
    )

    if status != 200:
        await send_error(interaction, data)
        return None

    return get_journal_scope(
        interaction,
        campaign_id
    )

@journal_group.command(
    name="create",
    description="Create a personal journal entry"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    title="Title of your journal entry",
    content="Content of your journal entry"
)
async def create_entry(
    interaction: discord.Interaction,
    campaign_id: int,
    title: str,
    content: str
):

    scope = await prepare_journal_command(
        interaction,
        campaign_id
    )

    if scope is None:
        return

    status, data = await send_request(
        JOURNAL_SERVICE_URL,
        "POST",
        "/entries",
        payload={
            **scope,
            "title": title,
            "content": content
        }
    )

    if status != 201:
        await send_error(interaction, data)
        return

    embed = discord.Embed(
        title="Journal Entry Created",
        description=content[:4096],
        color=discord.Color.green()
    )

    embed.add_field(
        name="Entry Title",
        value=title[:1024],
        inline=False
    )

    embed.add_field(
        name="Entry ID",
        value=str(data["entry_id"])
    )

    embed.add_field(
        name="Campaign ID",
        value=str(campaign_id)
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@journal_group.command(
    name="list",
    description="List your personal journal entries"
)
@app_commands.describe(
    campaign_id="ID of the campaign"
)
async def list_entries(
    interaction: discord.Interaction,
    campaign_id: int
):

    scope = await prepare_journal_command(
        interaction,
        campaign_id
    )

    if scope is None:
        return

    status, data = await send_request(
        JOURNAL_SERVICE_URL,
        "GET",
        "/entries",
        params=scope
    )

    if status != 200:
        await send_error(interaction, data)
        return

    entries = data["entries"]

    if not entries:

        await interaction.followup.send(
            "You have no journal entries in this campaign.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="Your Campaign Journal",
        color=discord.Color.blue()
    )

    for entry in entries[:25]:

        embed.add_field(
            name=entry["title"][:100],
            value=(
                f"Entry ID: {entry['entry_id']}\n"
                f"Created: {entry['created_at']} UTC"
            ),
            inline=False
        )

    embed.set_footer(
        text=f"Showing {min(len(entries), 25)} "
             f"of {len(entries)} entries"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@journal_group.command(
    name="view",
    description="Read a personal journal entry"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    entry_id="ID of the journal entry"
)
async def view_entry(
    interaction: discord.Interaction,
    campaign_id: int,
    entry_id: int
):

    scope = await prepare_journal_command(
        interaction,
        campaign_id
    )

    if scope is None:
        return

    status, data = await send_request(
        JOURNAL_SERVICE_URL,
        "GET",
        f"/entries/{entry_id}",
        params=scope
    )

    if status != 200:
        await send_error(interaction, data)
        return

    entry = data["entry"]

    embed = discord.Embed(
        title=entry["title"][:256],
        description=entry["content"][:4096],
        color=discord.Color.blue()
    )

    embed.add_field(
        name="Entry ID",
        value=str(entry["entry_id"])
    )

    embed.add_field(
        name="Campaign ID",
        value=str(entry["campaign_id"])
    )

    embed.add_field(
        name="Created At (UTC)",
        value=entry["created_at"],
        inline=False
    )

    embed.add_field(
        name="Last Updated (UTC)",
        value=entry["updated_at"],
        inline=False
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@journal_group.command(
    name="edit",
    description="Edit a personal journal entry"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    entry_id="ID of the journal entry",
    title="New title (optional)",
    content="New content (optional)"
)
async def edit_entry(
    interaction: discord.Interaction,
    campaign_id: int,
    entry_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None
):

    scope = await prepare_journal_command(
        interaction,
        campaign_id
    )

    if scope is None:
        return

    if title is None and content is None:

        await interaction.followup.send(
            "Provide a new title, content, or both.",
            ephemeral=True
        )
        return

    payload = {**scope}

    if title is not None:
        payload["title"] = title

    if content is not None:
        payload["content"] = content

    status, data = await send_request(
        JOURNAL_SERVICE_URL,
        "PATCH",
        f"/entries/{entry_id}",
        payload=payload
    )

    if status != 200:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        f"Journal entry #{entry_id} has been updated.",
        ephemeral=True
    )

@journal_group.command(
    name="delete",
    description="Delete a personal journal entry"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    entry_id="ID of the journal entry"
)
async def delete_entry(
    interaction: discord.Interaction,
    campaign_id: int,
    entry_id: int
):

    scope = await prepare_journal_command(
        interaction,
        campaign_id
    )

    if scope is None:
        return

    status, data = await send_request(
        JOURNAL_SERVICE_URL,
        "DELETE",
        f"/entries/{entry_id}",
        params=scope
    )

    if status != 200:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        f"Journal entry #{entry_id} has been deleted.",
        ephemeral=True
    )

@journal_group.command(
    name="search",
    description="Search your personal journal"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    keyword="Keyword to search for"
)
async def search_entries(
    interaction: discord.Interaction,
    campaign_id: int,
    keyword: str
):

    scope = await prepare_journal_command(
        interaction,
        campaign_id
    )

    if scope is None:
        return

    status, data = await send_request(
        JOURNAL_SERVICE_URL,
        "GET",
        "/entries/search",
        params={
            **scope,
            "keyword": keyword
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    entries = data["entries"]

    if not entries:

        await interaction.followup.send(
            "No matching journal entries found.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="Journal Search Results",
        description=f"Keyword: {keyword[:200]}",
        color=discord.Color.blue()
    )

    for entry in entries[:15]:

        content = entry["content"]

        preview = content[:200]

        if len(content) > 200:
            preview += "..."

        embed.add_field(
            name=entry["title"][:100],
            value=(
                f"Entry ID: {entry['entry_id']}\n"
                f"{preview}"
            ),
            inline=False
        )

    embed.set_footer(
        text=f"Showing {min(len(entries), 15)} "
             f"of {len(entries)} matching entries"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )