import discord
from discord import app_commands

from service_client import (
    send_request,
    QUEST_SERVICE_URL
)

campaign_group = app_commands.Group(
    name="campaign",
    description="Manage RPG campaigns",
    guild_only=True
)

async def register_player(user):

    return await send_request(
        QUEST_SERVICE_URL,
        "POST",
        "/players",
        payload={
            "discord_user_id": str(user.id),
            "display_name": user.display_name
        }
    )

async def validate_campaign(interaction, campaign_id):

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        f"/campaigns/{campaign_id}"
    )

    if status != 200:
        return status, data

    campaign = data["campaign"]

    if campaign["discord_guild_id"] != str(interaction.guild_id):

        return 404, {
            "error": "Campaign not found in this server."
        }

    return 200, data

async def send_error(interaction, data):

    message = data.get(
        "error",
        "An unexpected error occurred."
    )

    await interaction.followup.send(
        message[:2000],
        ephemeral=True
    )

@campaign_group.command(
    name="create",
    description="Create a new RPG campaign"
)
@app_commands.describe(
    name="Name of the campaign"
)
async def create_campaign(
    interaction: discord.Interaction,
    name: str
):

    await interaction.response.defer(ephemeral=True)

    status, data = await register_player(interaction.user)

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "POST",
        "/campaigns",
        payload={
            "discord_guild_id": str(interaction.guild_id),
            "name": name,
            "dm_user_id": str(interaction.user.id)
        }
    )

    if status != 201:
        await send_error(interaction, data)
        return

    embed = discord.Embed(
        title="Campaign Created",
        color=discord.Color.green()
    )

    embed.add_field(
        name="Campaign",
        value=name[:1024],
        inline=False
    )

    embed.add_field(
        name="Campaign ID",
        value=str(data["campaign_id"])
    )

    embed.add_field(
        name="Dungeon Master",
        value=interaction.user.mention
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@campaign_group.command(
    name="list",
    description="List campaigns in this server"
)
async def list_campaigns(
    interaction: discord.Interaction
):

    await interaction.response.defer(ephemeral=True)

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        "/campaigns",
        params={
            "discord_guild_id": str(interaction.guild_id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    campaigns = data["campaigns"]

    if not campaigns:
        await interaction.followup.send(
            "No campaigns found in this server.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="Server Campaigns",
        color=discord.Color.blue()
    )

    for campaign in campaigns[:25]:

        embed.add_field(
            name=campaign["name"][:100],
            value=(
                f"Campaign ID: {campaign['campaign_id']}\n"
                f"DM: <@{campaign['dm_user_id']}>"
            ),
            inline=False
        )

    embed.set_footer(
        text=f"Showing {min(len(campaigns), 25)} "
             f"of {len(campaigns)} campaigns"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@campaign_group.command(
    name="view",
    description="View campaign information"
)
@app_commands.describe(
    campaign_id="ID of the campaign"
)
async def view_campaign(
    interaction: discord.Interaction,
    campaign_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_campaign(
        interaction,
        campaign_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    campaign = data["campaign"]

    embed = discord.Embed(
        title=campaign["name"][:256],
        color=discord.Color.blue()
    )

    embed.add_field(
        name="Campaign ID",
        value=str(campaign["campaign_id"])
    )

    embed.add_field(
        name="Dungeon Master",
        value=f"<@{campaign['dm_user_id']}>"
    )

    embed.add_field(
        name="Created At (UTC)",
        value=campaign["created_at"],
        inline=False
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@campaign_group.command(
    name="add-member",
    description="Add a player to your campaign"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    member="Discord member to add"
)
async def add_member(
    interaction: discord.Interaction,
    campaign_id: int,
    member: discord.Member
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_campaign(
        interaction,
        campaign_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    campaign = data["campaign"]

    if campaign["dm_user_id"] != str(interaction.user.id):

        await interaction.followup.send(
            "Only the campaign DM can add members.",
            ephemeral=True
        )
        return

    if member.bot:

        await interaction.followup.send(
            "Bots cannot be added as campaign players.",
            ephemeral=True
        )
        return

    status, data = await register_player(member)

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "POST",
        f"/campaigns/{campaign_id}/members",
        payload={
            "discord_user_id": str(member.id),
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        f"{member.mention} has been added to "
        f"campaign #{campaign_id}.",
        ephemeral=True
    )

@campaign_group.command(
    name="members",
    description="List members of a campaign"
)
@app_commands.describe(
    campaign_id="ID of the campaign"
)
async def list_members(
    interaction: discord.Interaction,
    campaign_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_campaign(
        interaction,
        campaign_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    campaign = data["campaign"]

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        f"/campaigns/{campaign_id}/members"
    )

    if status != 200:
        await send_error(interaction, data)
        return

    members = data["members"]

    if not any(
        member["discord_user_id"] == str(interaction.user.id)
        for member in members
    ):

        await interaction.followup.send(
            "You are not a member of this campaign.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"{campaign['name']} - Members"[:256],
        color=discord.Color.blue()
    )

    for member in members[:25]:

        user_id = member["discord_user_id"]

        role = (
            "Dungeon Master"
            if user_id == campaign["dm_user_id"]
            else "Player"
        )

        embed.add_field(
            name=role,
            value=f"<@{user_id}>",
            inline=False
        )

    embed.set_footer(
        text=f"Showing {min(len(members), 25)} "
             f"of {len(members)} members"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )