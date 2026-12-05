import asyncio
import discord
from discord import app_commands

from service_client import (
    send_request,
    DATETIME_SERVICE_URL
)

from campaign_commands import send_error

@app_commands.command(
    name="time",
    description="Get the current date and time"
)
@app_commands.describe(
    timezone="Timezone, such as Asia/Tokyo or America/New_York"
)
async def current_time(
    interaction: discord.Interaction,
    timezone: str = "UTC"
):

    await interaction.response.defer(ephemeral=True)

    status, data = await send_request(
        DATETIME_SERVICE_URL,
        "GET",
        "/datetime",
        params={
            "timezone": timezone
        }
    )

    if status != 200:
        await send_error(interaction, data)
        return

    embed = discord.Embed(
        title="Current Date and Time",
        color=discord.Color.blue()
    )

    embed.add_field(
        name="Date",
        value=data["date"]
    )

    embed.add_field(
        name="Time",
        value=data["time"]
    )

    embed.add_field(
        name="Timezone",
        value=data["timezone"],
        inline=False
    )

    embed.set_footer(
        text="Powered by the Date/Time Microservice"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )

@app_commands.command(
    name="session-time",
    description="Compare current times across player timezones"
)
@app_commands.describe(
    timezone1="First player timezone",
    timezone2="Second player timezone",
    timezone3="Third player timezone (optional)",
    timezone4="Fourth player timezone (optional)"
)
async def session_time(
    interaction: discord.Interaction,
    timezone1: str,
    timezone2: str,
    timezone3: str = None,
    timezone4: str = None
):

    await interaction.response.defer(ephemeral=True)

    timezones = [
        timezone for timezone in
        [timezone1, timezone2, timezone3, timezone4]
        if timezone is not None
    ]

    # Remove duplicate timezones
    timezones = list(dict.fromkeys(timezones))

    # Request all timezones concurrently
    results = await asyncio.gather(
        *[
            send_request(
                DATETIME_SERVICE_URL,
                "GET",
                "/datetime",
                params={"timezone": timezone}
            )
            for timezone in timezones
        ]
    )

    embed = discord.Embed(
        title="Campaign Session Time",
        description="Current time across player timezones",
        color=discord.Color.blue()
    )

    for timezone, result in zip(timezones, results):

        status, data = result

        if status == 200:

            embed.add_field(
                name=data["timezone"],
                value=(
                    f"Date: {data['date']}\n"
                    f"Time: {data['time']}"
                ),
                inline=False
            )

        else:

            embed.add_field(
                name=timezone[:256],
                value=data.get(
                    "error",
                    "Unable to retrieve time."
                )[:1024],
                inline=False
            )

    embed.set_footer(
        text="Powered by the Date/Time Microservice"
    )

    await interaction.followup.send(
        embed=embed,
        ephemeral=True
    )