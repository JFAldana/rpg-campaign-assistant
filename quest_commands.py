import discord
from discord import app_commands

from service_client import (
    send_request,
    QUEST_SERVICE_URL
)

from campaign_commands import (
    validate_campaign,
    send_error
)

quest_group = app_commands.Group(
    name="quest",
    description="Manage RPG campaign quests",
    guild_only=True
)

async def validate_quest(interaction, quest_id):

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        f"/quests/{quest_id}",
        params={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        return status, data

    quest = data["quest"]

    status, campaign_data = await validate_campaign(
        interaction,
        quest["campaign_id"]
    )

    if status != 200:
        return status, campaign_data

    return 200, data

async def validate_campaign_membership(
    interaction, campaign_id
):

    status, data = await validate_campaign(
        interaction,
        campaign_id
    )

    if status != 200:
        return status, data

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        f"/campaigns/{campaign_id}/members"
    )

    if status != 200:
        return status, data

    user_id = str(interaction.user.id)

    if not any(
        member["discord_user_id"] == user_id
        for member in data["members"]
    ):
        return 403, {
            "error": "You are not a member of this campaign."
        }

    return 200, data

@quest_group.command(
    name="create",
    description="Create a new campaign quest"
)
@app_commands.describe(
    campaign_id="ID of the campaign",
    title="Title of the quest",
    description="Description of the quest"
)
async def create_quest(
    interaction: discord.Interaction,
    campaign_id: int,
    title: str,
    description: str
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_campaign(
        interaction,
        campaign_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "POST",
        f"/campaigns/{campaign_id}/quests",
        payload={
            "title": title,
            "description": description,
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 201:
        await send_error(interaction, data)
        return

    embed = discord.Embed(
        title="Quest Created",
        description=description[:4096],
        color=discord.Color.green()
    )

    embed.add_field(
        name="Quest",
        value=title[:1024],
        inline=False
    )

    embed.add_field(
        name="Quest ID",
        value=str(data["quest_id"])
    )

    embed.add_field(
        name="Campaign ID",
        value=str(campaign_id)
    )

    embed.add_field(
        name="Status",
        value="Pending"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@quest_group.command(
    name="list",
    description="List your accessible campaign quests"
)
@app_commands.describe(
    campaign_id="ID of the campaign"
)
async def list_quests(
    interaction: discord.Interaction,
    campaign_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_campaign_membership(
        interaction,
        campaign_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        f"/campaigns/{campaign_id}/quests",
        params={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    quests = data["quests"]

    if not quests:
        await interaction.followup.send(
            "No accessible quests found.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"Campaign #{campaign_id} - Quests",
        color=discord.Color.blue()
    )

    for quest in quests[:25]:

        embed.add_field(
            name=quest["title"][:100],
            value=(
                f"Quest ID: {quest['quest_id']}\n"
                f"Status: {quest['status']}"
            ),
            inline=False
        )

    embed.set_footer(
        text=f"Showing {min(len(quests), 25)} "
             f"of {len(quests)} quests"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@quest_group.command(
    name="view",
    description="View detailed quest information"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def view_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    quest = data["quest"]

    status_colors = {
        "Pending": discord.Color.greyple(),
        "In Progress": discord.Color.blue(),
        "Awaiting Approval": discord.Color.orange(),
        "Completed": discord.Color.green(),
        "Failed": discord.Color.red()
    }

    embed = discord.Embed(
        title=quest["title"][:256],
        description=quest["description"][:4096],
        color=status_colors.get(
            quest["status"],
            discord.Color.blue()
        )
    )

    embed.add_field(
        name="Quest ID",
        value=str(quest["quest_id"])
    )

    embed.add_field(
        name="Campaign ID",
        value=str(quest["campaign_id"])
    )

    embed.add_field(
        name="Status",
        value=quest["status"]
    )

    embed.add_field(
        name="Progress",
        value=(quest["progress"] or "No progress recorded.")[:1024],
        inline=False
    )

    embed.add_field(
        name="Created At (UTC)",
        value=quest["created_at"],
        inline=False
    )

    if quest["completed_at"]:

        embed.add_field(
            name="Completed At (UTC)",
            value=quest["completed_at"],
            inline=False
        )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@quest_group.command(
    name="delete",
    description="Permanently delete a quest"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def delete_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "DELETE",
        f"/quests/{quest_id}",
        params={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        f"Quest #{quest_id} has been deleted.",
        ephemeral=True
    )

@quest_group.command(
    name="assign",
    description="Assign a quest to a player"
)
@app_commands.describe(
    quest_id="ID of the quest",
    member="Player to assign the quest to"
)
async def assign_quest(
    interaction: discord.Interaction,
    quest_id: int,
    member: discord.Member
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "POST",
        f"/quests/{quest_id}/assignments",
        payload={
            "discord_user_id": str(member.id),
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 201:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        f"Quest #{quest_id} has been assigned "
        f"to {member.mention}.",
        ephemeral=True
    )

@quest_group.command(
    name="assign-party",
    description="Assign a quest to the entire party"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def assign_party(
    interaction: discord.Interaction,
    quest_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "POST",
        f"/quests/{quest_id}/assignments/party",
        payload={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    assigned_count = data["assigned_count"]

    await interaction.followup.send(
        f"Quest #{quest_id} assigned to "
        f"{assigned_count} additional party member(s).",
        ephemeral=True
    )

@quest_group.command(
    name="assignments",
    description="View players assigned to a quest"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def list_assignments(
    interaction: discord.Interaction,
    quest_id: int
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    quest = data["quest"]

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "GET",
        f"/quests/{quest_id}/assignments",
        params={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    assignments = data["assignments"]

    if not assignments:
        await interaction.followup.send(
            f"No players assigned to quest #{quest_id}.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="Quest Assignments",
        description=quest["title"][:256],
        color=discord.Color.blue()
    )

    for assignment in assignments[:25]:

        embed.add_field(
            name="Assigned Player",
            value=f"<@{assignment['discord_user_id']}>",
            inline=False
        )

    embed.set_footer(
        text=f"Showing {min(len(assignments), 25)} "
             f"of {len(assignments)} assigned players"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@quest_group.command(
    name="unassign",
    description="Remove a player's quest assignment"
)
@app_commands.describe(
    quest_id="ID of the quest",
    member="Player to remove from the quest"
)
async def unassign_quest(
    interaction: discord.Interaction,
    quest_id: int,
    member: discord.Member
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "DELETE",
        f"/quests/{quest_id}/assignments/{member.id}",
        params={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        f"{member.mention} has been removed "
        f"from quest #{quest_id}.",
        ephemeral=True
    )

async def handle_quest_action(
    interaction,
    quest_id,
    action,
    success_message
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "POST",
        f"/quests/{quest_id}/{action}",
        payload={
            "requester_id": str(interaction.user.id)
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    await interaction.followup.send(
        success_message,
        ephemeral=True
    )

@quest_group.command(
    name="start",
    description="Begin working on a quest"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def start_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await handle_quest_action(
        interaction,
        quest_id,
        "start",
        f"Quest #{quest_id} is now In Progress."
    )

@quest_group.command(
    name="progress",
    description="Update shared quest progress"
)
@app_commands.describe(
    quest_id="ID of the quest",
    progress="Current progress on the quest"
)
async def update_progress(
    interaction: discord.Interaction,
    quest_id: int,
    progress: str
):

    await interaction.response.defer(ephemeral=True)

    status, data = await validate_quest(
        interaction,
        quest_id
    )

    if status != 200:
        await send_error(interaction, data)
        return

    status, data = await send_request(
        QUEST_SERVICE_URL,
        "PATCH",
        f"/quests/{quest_id}/progress",
        payload={
            "requester_id": str(interaction.user.id),
            "progress": progress
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    embed = discord.Embed(
        title="Quest Progress Updated",
        description=progress[:4096],
        color=discord.Color.blue()
    )

    embed.add_field(
        name="Quest ID",
        value=str(quest_id)
    )

    embed.add_field(
        name="Updated By",
        value=interaction.user.mention
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@quest_group.command(
    name="submit",
    description="Submit a quest for DM approval"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def submit_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await handle_quest_action(
        interaction,
        quest_id,
        "submit",
        f"Quest #{quest_id} has been submitted "
        "and is Awaiting Approval."
    )

@quest_group.command(
    name="approve",
    description="Approve quest completion"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def approve_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await handle_quest_action(
        interaction,
        quest_id,
        "approve",
        f"Quest #{quest_id} has been Completed!"
    )

@quest_group.command(
    name="reject",
    description="Reject a quest completion request"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def reject_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await handle_quest_action(
        interaction,
        quest_id,
        "reject",
        f"Quest #{quest_id} completion was rejected. "
        "The quest is now In Progress."
    )

@quest_group.command(
    name="fail",
    description="Mark a quest as failed"
)
@app_commands.describe(
    quest_id="ID of the quest"
)
async def fail_quest(
    interaction: discord.Interaction,
    quest_id: int
):

    await handle_quest_action(
        interaction,
        quest_id,
        "fail",
        f"Quest #{quest_id} has been marked as Failed."
    )