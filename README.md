# RPG Campaign Assistant

A Discord bot designed to help Game Masters and players manage tabletop role-playing game campaigns.

## Project Overview

RPG Campaign Assistant is a Python-based Discord bot developed for Oregon State University's CS361 Software Engineering I course.

The project aims to simplify common tabletop RPG tasks, including dice rolling, character management, NPC management, and campaign organization.

The bot is being developed incrementally using a microservice-based architecture to improve modularity, maintainability, and scalability.

## Completed Features

### Bot Availability

- Use `/ping` to verify that the RPG bot is online.

### Dice Rolling

- Use the `/roll` command with standard RPG dice notation.
- Supports expressions such as `2d6+3` and `5d20-2`.
- Displays individual dice results, modifiers, and the final total.
- Validates dice notation and rejects invalid inputs.
- Dice rolling is currently handled internally by the RPG bot.

### Create Player Character

- Use `/character-create` to create a character.
- Store the character's name, class, and level.
- Associate characters with their Discord user IDs.
- Send character information to the Character Management Microservice using an HTTP POST request.
- Display confirmation and the assigned character ID.

### View Player Character

- Use `/character-view` to retrieve a saved character.
- Retrieve character information from the Character Management Microservice using an HTTP GET request.
- Display the character's ID, name, class, and level.
- Check character ownership using Discord user IDs.
- Display an error when a character cannot be found or accessed.

## System Architecture

The RPG Campaign Assistant uses a microservice-based architecture. The main Discord bot handles user interactions, command registration, and response formatting. Character management and persistent character storage are handled by an independent microservice.

Communication between the RPG bot and the Character Management Microservice is performed using asynchronous HTTP requests and JSON responses.

```mermaid
flowchart TD
    A[Discord User] <--> B[RPG Campaign Assistant]
    B --> C[Ping Function]
    B --> D[Dice Rolling Function]
    B <-->|HTTP and JSON| E[Character Management Microservice]
    E <--> F[(SQLite Database)]
```

## Integrated Microservices

### Character Management Microservice

Repository:

https://github.com/JFAldana/RPG_character_management

The Character Management Microservice is responsible for:

- Character creation.
- Character retrieval.
- Character input validation.
- Character ownership checks.
- Persistent character storage.

The microservice operates independently of the Discord bot and communicates through a REST API.

Default service address:

```text
http://127.0.0.1:5001
```

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check service availability |
| POST | `/characters` | Create a character |
| GET | `/characters/{character_id}` | Retrieve a character |

Additional information regarding request parameters, JSON responses, HTTP status codes, and testing is available in the microservice repository's README.

## Technologies

- Python 3
- discord.py
- aiohttp
- python-dotenv
- Flask (Character Management Microservice)
- SQLite (Character Management Microservice)
- HTTP and JSON
- Git and GitHub

## Installation and Setup

### 1. Clone the RPG bot repository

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

If PowerShell prevents the activation script from running, use the following temporary execution policy exception:

```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
```

Then activate the virtual environment again.

### 3. Install dependencies

```bash
python -m pip install discord.py python-dotenv aiohttp
```

### 4. Configure the Discord bot

Create a `.env` file in the project directory containing:

```env
DISCORD_TOKEN=your_discord_bot_token
```

Obtain a bot token through the Discord Developer Portal.

The `.env` file is excluded from GitHub using `.gitignore`.

The bot is currently configured to register slash commands to a designated Discord testing server. Update the `TEST_GUILD` value in `bot.py` to match your Discord server ID if necessary.

### 5. Set up the Character Management Microservice

Clone the Character Management Microservice into a separate directory:

```bash
git clone https://github.com/JFAldana/RPG_character_management.git
cd RPG_character_management
```

Create and activate a separate virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the microservice dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the microservice:

```bash
python app.py
```

The microservice automatically initializes its SQLite database and listens for HTTP requests on port 5001.

### 6. Run the RPG bot

With the Character Management Microservice running, open a separate terminal in the RPG bot directory and activate its virtual environment.

Start the bot:

```bash
python bot.py
```

Both applications must be running to use the character management commands.

The `/ping` and `/roll` commands remain available even when the Character Management Microservice is offline.

## Available Commands

| Command | Description |
|---|---|
| `/ping` | Verify that the RPG bot is online |
| `/roll` | Roll dice using standard RPG notation |
| `/character-create` | Create and save a new player character |
| `/character-view` | Retrieve a previously saved player character |

## Error Handling

The RPG bot and Character Management Microservice provide error handling for:

- Invalid dice notation.
- Unsupported dice quantities or dice sizes.
- Invalid character names and classes.
- Character levels outside the supported range of 1–20.
- Nonexistent characters.
- Character ownership mismatches.
- Microservice connection failures.
- HTTP request timeouts.

If the Character Management Microservice becomes unavailable, the RPG bot displays an error message without interrupting unrelated commands.

## Testing

### Character Management Microservice Testing

The Character Management Microservice includes eight automated tests covering:

- Service availability.
- Successful character creation.
- Successful character retrieval.
- Invalid character levels.
- Empty character names.
- Incorrect character ownership.
- Missing Discord user IDs.
- Nonexistent characters.

All eight automated tests passed during development.

### Integration Testing

Integration testing was conducted using a Discord testing server with the RPG bot and Character Management Microservice running as separate applications.

| Test | Result |
|---|---|
| Bot availability using `/ping` | Passed |
| Dice rolling using `/roll` | Passed |
| Character creation through the microservice | Passed |
| Character retrieval through the microservice | Passed |
| Automated microservice tests | Passed |
| Invalid character level rejection | Passed |
| Nonexistent character rejection | Passed |
| Microservice unavailability handling | Passed |
| Character persistence after microservice restart | Passed |

Integration testing confirmed that the RPG bot communicates with the Character Management Microservice through HTTP requests rather than directly accessing the SQLite database.

## Current Limitations

- The application and microservice are currently intended for local development.
- Character editing and deletion are not currently supported.
- The Character Management Microservice does not independently authenticate API callers.
- Character records created before the microservice integration have not yet been migrated to the new database.

## Future Development

Planned features include:

- NPC creation, lookup, editing, and deletion.
- Player character editing and deletion.
- Campaign notes and quest tracking.
- Discord backlog and task management.
- Combat initiative tracking.
- AI-assisted NPC generation.
- A shared RPG Game Tools Microservice for dice rolling and other gameplay utilities.
- Integration with the team's pooled microservices.

## Acknowledgements

Developed as part of CS361 Software Engineering I at Oregon State University.