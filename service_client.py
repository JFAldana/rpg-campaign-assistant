import asyncio
import aiohttp


CHARACTER_SERVICE_URL = "http://127.0.0.1:5001"
QUEST_SERVICE_URL = "http://127.0.0.1:5002"
JOURNAL_SERVICE_URL = "http://127.0.0.1:5003"
DATETIME_SERVICE_URL = "http://127.0.0.1:5004"
CONTACT_SERVICE_URL = "http://127.0.0.1:5005"

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=5)


async def send_request(base_url, method, endpoint,
                       payload=None, params=None):

    url = f"{base_url}{endpoint}"

    try:
        async with aiohttp.ClientSession(
            timeout=REQUEST_TIMEOUT
        ) as session:

            async with session.request(
                method,
                url,
                json=payload,
                params=params
            ) as response:

                try:
                    data = await response.json()

                except (ValueError, aiohttp.ContentTypeError):
                    return response.status, {
                        "error": "Invalid response from microservice."
                    }

                if not isinstance(data, dict):
                    return response.status, {
                        "error": "Unexpected response format."
                    }

                return response.status, data

    except asyncio.TimeoutError:
        return 504, {
            "error": "The microservice request timed out."
        }

    except aiohttp.ClientError:
        return 503, {
            "error": "The microservice is currently unavailable."
        }