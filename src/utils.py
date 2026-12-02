from passlib.context import CryptContext
from datetime import datetime, timedelta
from aiogram.types import Message
from tasks import future_sessions
import asyncio
from cryptography.fernet import Fernet
from config import settings

context = CryptContext(["argon2"])
fernet = Fernet(settings.FERNET_KEY.encode())


async def encrypt_portal_password(password: str):
    return fernet.encrypt(password.encode()).decode()


async def decrypt_portal_password(encrypted_password: str):
    return fernet.decrypt(encrypted_password.encode()).decode()


def hash_password(password):
    hashed_password = context.hash(password)
    return hashed_password


def verify_password(password, hashed_password):
    return True if context.verify(password, hashed_password) else False


# `timeout` is in SECONDS (asyncio.wait_for). Callers such as scraper_file pass 30000
# (apparently meaning milliseconds), which would hold a scrape slot for ~8 hours, so cap it.
PROMPT_TIMEOUT_CAP = 300


async def ask_for_wait(message: Message, text, callback_buttons, timeout=PROMPT_TIMEOUT_CAP):
    timeout = min(max(float(timeout), 1.0), float(PROMPT_TIMEOUT_CAP))
    user_id = message.chat.id
    future = asyncio.get_running_loop().create_future()
    future_sessions[user_id] = future
    await message.answer(text, reply_markup=callback_buttons)
    try:
        return await asyncio.wait_for(future, timeout=timeout)
    except asyncio.TimeoutError:
        await message.answer("You took too long to respond. Please try again.")
        return None
    finally:
        # Only remove OUR future (a newer prompt may have replaced it).
        if future_sessions.get(user_id) is future:
            future_sessions.pop(user_id, None)


async def resolve_portal_password(value):
    """Stored passwords are Fernet tokens (save_userinfo wraps an already-encrypted value a
    second time), so unwrap until plain text is left. Shared by Telegram and WhatsApp."""
    value = value or ""
    for _ in range(3):
        if not value.startswith("gAAAA"):
            break
        try:
            value = await decrypt_portal_password(value)
        except Exception:
            break
    return value
