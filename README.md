# RPG Campaign Assistant

A Discord bot designed to help Game Masters and players manage tabletop role-playing game campaigns.

## Project Overview

RPG Campaign Assistant is a Python-based Discord bot developed for Oregon State University's CS361 Software Engineering I course.

The project aims to simplify common tabletop RPG tasks, including dice rolling, character management, quest tracking, and campaign organization. The bot is being developed incrementally, with independent microservices providing persistent storage and business logic.

## Milestone 1: Completed Features

### Dice Rolling
- Use `/roll` with standard RPG dice notation, such as `2d6+3` and `5d20-2`.
- Displays individual dice results, modifiers, and the final total.
- Validates dice notation and rejects invalid inputs.

### Create Player Character
- Use `/character-create` to create a character with a name, class, and level.
- Associates characters with their Discord user IDs.
- Character storage is now handled by the Character Management microservice using SQLite.

### View Player Character
- Use `/character-view` to retrieve a saved character by ID.
- Displays the character's ID, name, class, and level.
- Restricts character retrieval to the owner and handles missing or inaccessible characters.

## Current Milestone: Microservice Integration

### Campaign Management
- Create and list multiple campaigns within a Discord server.
- View campaign information and manage campaign membership.
- Restrict member additions to the campaign Dungeon Master (DM).

### Quest Tracker (Big Pool)
- Create, view, list, and delete campaign quests.
- Assign quests to individual campaign members or the entire party.
- Maintain shared quest progress and status.
- Allow assigned players and the DM to start quests and submit completion requests.
- Restrict assignment management, quest creation/deletion, and completion approval, rejection, and failure to the DM.

### Player Journal (Big Pool)
- Create, list, view, edit, delete, and search personal journal entries.
- Organize entries by Discord user, server, and campaign.
- Require campaign membership before accessing journal commands.
- Use ephemeral Discord responses so journal content is not posted publicly.
- Support partial edits and case-insensitive search for ordinary ASCII text in titles and content.

### Date/Time Service (Small Pool)
- `/time` retrieves the current date and time in a specified IANA timezone (UTC by default).
- `/session-time` compares two to four timezones using concurrent HTTP requests, removes duplicates, and displays individual errors without discarding successful results.

### Contact Service (Big Pool)
- `/contact` retrieves the configured support email and suggested subject.
- Displays contact information privately; does not send email or store messages.

## System Architecture

The Discord bot communicates with independent Flask microservices using HTTP requests and JSON responses. Character Management, Quest Tracker, and Player Journal each manage their own SQLite database. Date/Time and Contact are stateless services. Dice rolling remains part of the main bot.

```mermaid
flowchart TD
    U[Discord Users] <--> B[RPG Campaign Assistant]
    B <--> C[Character Management :5001]
    B <--> Q[Quest Tracker :5002]
    B <--> J[Player Journal :5003]
    B <--> T[Date/Time :5004]
    B <--> S[Contact :5005]
    C <--> CD[(Character SQLite DB)]
    Q <--> QD[(Quest SQLite DB)]
    J <--> JD[(Journal SQLite DB)]
```

| Microservice | Local URL | Repository |
| --- | --- | --- |
| Character Management | `http://127.0.0.1:5001` | Character Management service repository (see note below) |
| Quest Tracker | `http://127.0.0.1:5002` | [RPG_quest_tracker](https://github.com/JFAldana/RPG_quest_tracker) |
| Player Journal | `http://127.0.0.1:5003` | [RPG_player_journal](https://github.com/JFAldana/RPG_player_journal) |

| Date/Time (Small Pool) | `http://127.0.0.1:5004` | [date-time-service](https://github.com/daltonrydell/date-time-service) |
| Contact (Big Pool 3) | `http://127.0.0.1:5005` | [contact-service](https://github.com/CandlerRogers/contact-service) |

The Character Management repository URL should be added once confirmed. Character Management is an additional service; the three Big Pool integrations are Quest Tracker, Player Journal, and Contact, and the Small Pool integration is Date/Time.

### Main Application Files

| File | Responsibility |
| --- | --- |
| `bot.py` | Discord client, command registration, dice rolling, character commands |
| `service_client.py` | Shared asynchronous HTTP client for microservice requests |
| `campaign_commands.py` | Campaign commands and campaign validation |
| `quest_commands.py` | Quest commands and campaign membership validation |
| `journal_commands.py` | Personal journal commands |
| `datetime_commands.py` | Date/time and timezone comparison commands |
| `contact_commands.py` | Developer support contact command |

### Microservice Communication

The bot uses GET, POST, PATCH, and DELETE requests. JSON request bodies or query parameters carry the identifiers and data required by each operation. The bot obtains user and server identifiers from Discord interactions rather than accepting arbitrary user IDs for personal operations.

For example, creating a journal entry sends `POST /entries` to port 5003 with the following JSON structure (illustrative values):

```json
{
  "discord_user_id": "123456789",
  "discord_guild_id": "987654321",
  "campaign_id": 2,
  "title": "Secrets of the Windmill",
  "content": "We discovered a hidden basement."
}
```

A successful creation returns HTTP 201 with a message and generated `entry_id`. The bot first checks campaign membership through the Quest Tracker. The shared HTTP client handles request timeouts and connection errors. See the individual service READMEs for full API contracts and standalone testing instructions.

## Technologies

- Python 3 (development environment: Python 3.11)
- discord.py
- aiohttp
- Flask (microservices)
- SQLite
- python-dotenv
- Git and GitHub

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/JFAldana/rpg-campaign-assistant.git
cd rpg-campaign-assistant
```

Clone the five microservice repositories into separate directories as well. Follow their individual README instructions.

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
python -m pip install discord.py python-dotenv aiohttp
```

Install each microservice's dependencies in its own virtual environment according to its README.

### 4. Configure the Discord bot

Create a `.env` file in the main project directory containing:

```env
DISCORD_TOKEN=your_discord_bot_token
```

Obtain a bot token through the Discord Developer Portal. Invite the bot to your testing server with the `bot` and `applications.commands` scopes and permissions to send messages and embed links. Set `TEST_GUILD` in `bot.py` to your testing server's ID.

The `.env` file is excluded from GitHub using `.gitignore`. Never commit the bot token.

### 5. Start the microservices

Open a separate terminal for each service, navigate to its repository, activate its virtual environment, and run:

```powershell
python app.py
```

For the three SQLite-backed services, use the startup command above. They listen on ports 5001 (Character Management), 5002 (Quest Tracker), and 5003 (Player Journal). Their SQLite databases are managed independently by the services.

#### Date/Time Service (port 5004)

In a separate terminal, clone Dalton's repository, create and activate its own virtual environment, and install its dependencies:

```powershell
git clone https://github.com/daltonrydell/date-time-service.git
cd date-time-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m flask --app app run --host 127.0.0.1 --port 5004
```

The Flask CLI overrides the original port to avoid a conflict with Quest Tracker. If timezone data is missing on Windows, install `tzdata` in this environment.

#### Contact Service (port 5005)

In another terminal:

```powershell
git clone https://github.com/CandlerRogers/contact-service.git
cd contact-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a local `.env` containing `SUPPORT_EMAIL=developer@example.com` (replace with your support address). The upstream service returns the subject `SimVest Support Request`; the tested local copy changes the subject in `app.py` to `RPG Bot Contact Support`. This local customization does not change the API contract. Do not push the local configuration or customization to the teammate's upstream repository.

```powershell
python -m flask --app app run --host 127.0.0.1 --port 5005
```

Keep all five services running. The bot uses the corresponding localhost URLs.

### 6. Run the application

In a sixth terminal, navigate to the main RPG Campaign Assistant repository, activate its virtual environment, and run:

```powershell
python bot.py
```

The bot connects to Discord and synchronizes ten top-level slash commands or command groups to the configured testing server.

## Discord Commands

### General and Character Commands

| Command | Parameters | Description |
| --- | --- | --- |
| `/ping` | None | Check whether the bot is online |
| `/roll` | `notation` | Roll dice using RPG notation |
| `/character-create` | `name`, `character_class`, `level` | Create a player character |
| `/character-view` | `character_id` | View an owned character |

### Campaign Commands

| Command | Parameters | Description |
| --- | --- | --- |
| `/campaign create` | `name` | Create a campaign and become its DM |
| `/campaign list` | None | List campaigns in the current server |
| `/campaign view` | `campaign_id` | View campaign details |
| `/campaign add-member` | `campaign_id`, `member` | Add a player (DM only) |
| `/campaign members` | `campaign_id` | List campaign members (members only) |

### Quest Commands

| Command | Parameters | Description |
| --- | --- | --- |
| `/quest create` | `campaign_id`, `title`, `description` | Create a quest (DM only) |
| `/quest list` | `campaign_id` | List visible quests |
| `/quest view` | `quest_id` | View an accessible quest |
| `/quest delete` | `quest_id` | Delete a quest (DM only) |
| `/quest assign` | `quest_id`, `member` | Assign a quest to a campaign member (DM only) |
| `/quest assign-party` | `quest_id` | Assign to all current members except the DM (DM only) |
| `/quest assignments` | `quest_id` | View assigned players (DM only) |
| `/quest unassign` | `quest_id`, `member` | Remove an assignment (DM only) |
| `/quest start` | `quest_id` | Begin a quest |
| `/quest progress` | `quest_id`, `progress` | Replace shared quest progress |
| `/quest submit` | `quest_id` | Request completion approval |
| `/quest approve` | `quest_id` | Approve completion (DM only) |
| `/quest reject` | `quest_id` | Return a submitted quest to In Progress (DM only) |
| `/quest fail` | `quest_id` | Mark a nonterminal quest as failed (DM only) |

Quest visibility is restricted to the DM and assigned players. Campaign membership is required for listing quests. Starting, updating progress, and submitting quests are available to the DM and assigned players, subject to valid status transitions.

#### Quest Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> InProgress: Start
    InProgress --> AwaitingApproval: Submit
    AwaitingApproval --> Completed: Approve
    AwaitingApproval --> InProgress: Reject
    Pending --> Failed: Fail
    InProgress --> Failed: Fail
    AwaitingApproval --> Failed: Fail
    Completed --> [*]
    Failed --> [*]
```

Progress can only be updated while a quest is In Progress. Completed and Failed are terminal states.

### Journal Commands

| Command | Parameters | Description |
| --- | --- | --- |
| `/journal create` | `campaign_id`, `title`, `content` | Create a personal entry |
| `/journal list` | `campaign_id` | List personal entries |
| `/journal view` | `campaign_id`, `entry_id` | Read an entry |
| `/journal edit` | `campaign_id`, `entry_id`, optional `title` and `content` | Edit one or both fields |
| `/journal delete` | `campaign_id`, `entry_id` | Permanently delete an entry |
| `/journal search` | `campaign_id`, `keyword` | Search titles and content |

Journal commands are designed to restrict access to the entry owner, including when the requester is a DM. All journal responses are ephemeral. At least one editable field is required for an edit.

### Date/Time and Contact Commands

| Command | Parameters | Description |
| --- | --- | --- |
| `/time` | optional `timezone` (UTC default) | Retrieve current date and time |
| `/session-time` | `timezone1`, `timezone2`, optional `timezone3`, `timezone4` | Compare current times across player timezones |
| `/contact` | None | Retrieve support email and suggested subject |

These commands use ephemeral responses. Date/Time calls `GET /datetime?timezone=Asia/Tokyo`, returning `date`, `time`, `timezone`, and `timestamp` (ISO 8601). Invalid timezones return HTTP 400. Contact calls `GET /contact`, returning `email` and `subject`; missing support configuration returns HTTP 503. Contact also provides `GET /health`.

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5004/datetime?timezone=Asia/Tokyo"
Invoke-RestMethod -Uri "http://127.0.0.1:5005/health"
Invoke-RestMethod -Uri "http://127.0.0.1:5005/contact"
```

## Testing

Milestone 1 was tested in a Discord testing server, including dice notation validation, character creation and retrieval, persistence, and character ownership using two accounts.

### Automated Microservice Tests

| Microservice | Tests passed |
| --- | ---: |
| Character Management | 8 |
| Quest Tracker | 61 |
| Player Journal | 40 |
| **Total** | **109** |

These are standalone microservice test results, not a single automated end-to-end test suite. See the service repositories for test execution instructions.

### Discord Integration Testing

All 25 new campaign, quest, and journal subcommands have been functionally tested from the developer's DM account. Testing included campaign creation and membership management, quest assignment and duplicate handling, valid and invalid quest transitions, journal CRUD operations, partial updates, search, and ephemeral responses.

Date/Time passed three direct API tests and ten Discord integration tests, including timezone comparison, duplicate handling, partial failure, service unavailability, and recovery. Contact retrieval, ephemeral responses, failure handling, and recovery were confirmed by the developer. The Contact health check and unrelated-command fault isolation have not been separately confirmed.

The bot exposes 32 executable commands (10 top-level commands or groups). These results are developer-reported functional tests, not automated end-to-end test results.

Multi-user Discord tests for the new quest and journal integrations remain pending, including player-side permission enforcement and cross-player journal isolation. Backend tests cover these restrictions under trusted request inputs.

## Known Limitations

- The microservices are intended for local development and trust identifiers supplied by the bot. They do not implement independent API authentication and should not be exposed publicly.
- Commands are currently synchronized to a configured testing server.
- Campaign IDs must be supplied explicitly where required.
- List and search responses are limited to a fixed number of records; pagination is not implemented.
- Journal and quest deletion are permanent. Quest progress replaces the previous text rather than retaining a history.
- Automatic quest notifications and completion reminders are not implemented.
- Date/Time compares current times only; it does not schedule sessions.
- Contact provides support information only; it does not submit messages.
- Full system regression and multi-user integration testing remain pending.

## Future Development

Planned features include:

- Multi-user integration testing and full system regression testing.
- NPC creation, lookup, editing, and deletion.
- Combat initiative tracking.
- AI-assisted NPC generation.
- Improved authentication, pagination, and deployment configuration.

## Acknowledgements

Developed as part of CS361 Software Engineering I at Oregon State University.

Dalton Rydell developed the Date/Time Service and Robert Rogers (CandlerRogers) provided the Contact Service used in this application. See their linked repositories for upstream documentation.