import discord
from discord import app_commands

from service_client import (
    send_request,
    CONTACT_SERVICE_URL
)

from campaign_commands import send_error


@app_commands.command(
    name="contact",
    description="Get developer support contact information"
)
async def contact_support(
    interaction: discord.Interaction
):

    await interaction.response.defer(ephemeral=True)

    status, data = await send_request(
        CONTACT_SERVICE_URL,
        "GET",
        "/contact"
    )

    if status != 200:
        await send_error(interaction, data)
        return

    embed = discord.Embed(
        title="Contact the Developer",
        description=(
            "Have a question, encountered a bug, "
            "or want to suggest a new feature?"
        ),
        color=discord.Color.blue()
    )

    embed.add_field(
        name="Support Email",
        value=data["email"],
        inline=False
    )

    embed.add_field(
        name="Suggested Subject",
        value=data["subject"],
        inline=False
    )

    embed.set_footer(
        text="Powered by the Contact Service"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )