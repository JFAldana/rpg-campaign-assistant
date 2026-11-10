# RPG Campaign Assistant

A Discord bot designed to help Game Masters and players manage tabletop role-playing game campaigns.

## Project Overview

RPG Campaign Assistant is a Python-based Discord bot developed for Oregon State University's CS361 Software Engineering I course.

The project aims to simplify common tabletop RPG tasks, including dice rolling, character management, NPC management, and campaign organization.

The bot is being developed incrementally, with additional functionality planned for future milestones.

## Milestone 1: Completed Features

### Dice Rolling
- Use the `/roll` command with standard RPG dice notation.
- Supports expressions such as `2d6+3` and `5d20-2`.
- Displays individual dice results, modifiers, and the final total.
- Validates dice notation and rejects invalid inputs.

### Create Player Character
- Use `/character-create` to create a character.
- Store the character's name, class, and level.
- Save character information in a local SQLite database.
- Associate characters with their Discord user IDs.

### View Player Character
- Use `/character-view` to retrieve a saved character.
- Display the character's ID, name, class, and level.
- Prevent users from accessing characters belonging to other users.
- Display an error when a character cannot be found or accessed.

## Technologies

- Python 3
- discord.py
- SQLite
- python-dotenv
- Git and GitHub

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/JFAldana/rpg-campaign-assistant.git
cd rpg-campaign-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install discord.py python-dotenv
```

### 4. Configure the Discord bot

Create a `.env` file in the project directory containing:

```env
DISCORD_TOKEN=your_discord_bot_token
```

Obtain a bot token through the Discord Developer Portal.

The `.env` file is excluded from GitHub using `.gitignore`.

### 5. Run the application

```bash
python bot.py
```

The bot initializes its SQLite database and connects to Discord.

For Milestone 1, slash commands are registered to the configured testing server.

## Testing

Milestone 1 was tested in a Discord testing server.

- Verified dice rolling and modifiers.
- Verified invalid dice notation handling.
- Created and retrieved saved player characters.
- Confirmed character data persists after restarting the bot.
- Tested character ownership using two different Discord accounts.

## Future Development

Planned features include:

- NPC creation, lookup, editing, and deletion.
- Campaign notes and quest tracking.
- Combat initiative tracking.
- AI-assisted NPC generation.
- Integration with the team's pooled microservices.
- Migration from local SQLite storage to a service-based database architecture.

## Acknowledgements

Developed as part of CS361 Software Engineering I at Oregon State University.
