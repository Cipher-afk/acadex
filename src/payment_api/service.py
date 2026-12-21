from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from sqlmodel import select, asc
from .db_models import (
    User,
    Marketer,
    University,
    Faculty,
    Department,
    Student,
    Level,
    Grade,
    GradePointAverage,
    Course,
)
from .models import InitPayment, MarketerModel, UserResponseModel, MarketerResponseModel
from config import settings
import hmac, hashlib, json, os, re
from sqlalchemy import case
from redis_config import save_payment, red
from aiogram import Bot
from datetime import datetime, date, timedelta
from utils import hash_password, verify_password, ask_for_wait
from payment_api.database_config import get_session_ctx
from aiogram.types import Message
from typing import List
import httpx
from buttons import ButtonInfoDict, build_payment_buttons
from typing import TypedDict

PAYSTACK_SECRET = settings.PAYMENT_SECRET_KEY
bot = Bot(token=settings.BOT_TOKEN)


def _as_date(value):
    """Normalise a DATE column value (or a stray datetime) to a plain date."""
    if isinstance(value, datetime):
        return value.date()
    return value


class MetaDataDict(TypedDict):
    type: str
    telegram_id: str
    user_id: str
    level: int
    referrer: str


class PaymentService:
    async def initialize_payment(self, payload: InitPayment, message: Message):
        async with get_session_ctx() as session:
            user = await self.get_user(user_id=payload.user_id, session=session)
            # A portal username may be used on more than one channel. The
            # telegram_id is the channel identity, so never update another
            # channel's row merely because its portal username matches.
            if user is None:
                user = await self.create_user(user_info=payload)
            else:
                # await self.update_info(
                #     username=user.user_id,
                #     info={"user_id": payload.user_id, "level": payload.level},
                #     session=session,
                # )
                pass
            if (
                await self.payment_expired(
                    user_id=user.user_id,
                    telegram_id=payload.telegram_id or user.telegram_id,
                    session=session,
                )
                == True
            ):
                type_choice_button_info: List[ButtonInfoDict] = [
                    {
                        "button_name": "Pay per semester",
                        "button_callback": "pay:semester",
                    },
                    {
                        "button_name": "Pay per session",
                        "button_callback": "pay:session",
                    },
                ]
                type_choice_buttons = await build_payment_buttons(
                    button_infos=type_choice_button_info
                )
                type_choice = await ask_for_wait(
                    message=message,
                    text="Pick a plan you want to pay for to unlock all services for a time period 🥳🥂\n\nPer Semester for 500 naira\n\nPer Session for 1000 naira",
                    callback_buttons=type_choice_buttons,
                )
                if type_choice not in {"semester", "session"}:
                    # Timed out / no choice: do NOT treat this as "already paid".
                    return {"payment_link": None, "no_choice": True}
                metadata = {
                    # The chat that is paying (the matched row may belong to another channel
                    # or have no telegram_id at all).
                    "telegram_id": payload.telegram_id or user.telegram_id,
                    "level": user.level,
                    "user_id": user.user_id,
                    "type": type_choice,
                }
                payment_link_data = await self.generate_subscription_link(
                    metadata=metadata
                )
                return payment_link_data
            return {"payment_link": None}

    async def generate_payment_link(self, amount: int, metadata: dict):
        headers = {
            "Authorization": f"Bearer {settings.PAYMENT_SECRET_KEY}",
            "Content-type": "application/json",
        }

        data = {
            "email": settings.PAYSTACK_EMAIL or "ajaokudos34@gmail.com",
            "amount": amount * 100,
            "channels": ["bank_transfer"],
            "metadata": metadata,
        }

        async with httpx.AsyncClient() as client:
            res = await client.post(
                "https://api.paystack.co/transaction/initialize",
                headers=headers,
                json=data,
                timeout=100,
            )
            result = res.json()
            if not result["status"]:
                raise HTTPException(status_code=400, detail=result["message"])
            payment_link = result["data"]["authorization_url"]
            return {"payment_link": payment_link, "amount": amount}

    async def generate_subscription_link(self, metadata: MetaDataDict):
        # marketer = await self.get_marketer_by_telegram_id(telegram_id=telegram_id)
        # if marketer.subscribed:
        #     return {'payment_link':None}
        if metadata["type"] == "semester":
            payment_link_data = await self.generate_payment_link(
                amount=500, metadata=metadata
            )
        else:
            payment_link_data = await self.generate_payment_link(
                amount=1000, metadata=metadata
            )
        return payment_link_data

    async def verify_signature(self, body: bytes, signature: str | None) -> bool:
        if signature is None or PAYSTACK_SECRET is None:
            return False
        computed_hash = hmac.new(
            PAYSTACK_SECRET.encode(), body, hashlib.sha512
        ).hexdigest()
        return hmac.compare_digest(computed_hash, signature)

    async def create_user(self, user_info: InitPayment):
        async with get_session_ctx() as session:
            user_data = user_info.model_dump(exclude={"type"})
            new_user = User(**user_data)
            new_user.expiry = date.today() + timedelta(weeks=24)
            session.add(new_user)
            await session.commit()
            return new_user

    async def create_marketer(self, marketer_model: MarketerModel):
        async with get_session_ctx() as session:
            marketer_data = marketer_model.model_dump()
            hashed_password = hash_password(marketer_model.password)
            new_marketer = Marketer(**marketer_data)
            new_marketer.password = hashed_password
            session.add(new_marketer)
            await session.commit()
            return new_marketer

    async def get_all_marketers_by_university(self, university: str):
        async with get_session_ctx() as session:
            statement = select(Marketer).where(Marketer.university == university)
            results = await session.execute(statement)
            marketers = results.scalars().all()
            return marketers

    async def get_marketer_by_username(self, username: str):
        async with get_session_ctx() as session:
            statement = select(Marketer).where(username == Marketer.username)
            result = await session.execute(statement=statement)
            marketer = result.scalars().first()
            return marketer

    async def get_marketer_by_telegram_id(self, telegram_id: str):
        async with get_session_ctx() as session:
            statement = select(Marketer).where(telegram_id == Marketer.telegram_id)
            result = await session.execute(statement=statement)
            marketer = result.scalars().first()
            return marketer

    async def get_all_users(self):
        async with get_session_ctx() as session:
            statement = select(User)
            results = await session.execute(statement=statement)
            users = results.scalars().all()
            model_validated_users = (
                UserResponseModel.model_validate(user) for user in users
            )
            return model_validated_users

    async def get_all_subscribed_users(self):
        async with get_session_ctx() as session:
            statement = select(User).where(User.is_paid == True)
            results = await session.execute(statement=statement)
            subscribed_users = results.scalars().all()
            model_validated_users = (
                UserResponseModel.model_validate(user) for user in subscribed_users
            )
            return model_validated_users

    async def get_all_marketers(self):
        async with get_session_ctx() as session:
            statement = select(Marketer)
            results = await session.execute(statement=statement)
            marketers = results.scalars().all()
            model_validated_marketers = (
                MarketerResponseModel.model_validate(marketer) for marketer in marketers
            )
            return model_validated_marketers

    async def get_highest_referrer(self):
        marketers = await self.get_all_marketers()
        pass

    async def is_marketer_password(self, marketer: Marketer, password: str):
        hashed_password = marketer.password
        verified = verify_password(password=password, hashed_password=hashed_password)
        return True if verified else False

    async def update_marketer_info(self, marketer: Marketer, info: dict):
        # `marketer` usually came from a different (closed) session, so re-load it in THIS
        # session; otherwise the changes are never persisted.
        async with get_session_ctx() as session:
            try:
                result = await session.execute(
                    select(Marketer).where(Marketer.telegram_id == marketer.telegram_id)
                )
                db_marketer = result.scalars().first()
                if db_marketer is None:
                    return False
                for key, value in info.items():
                    setattr(db_marketer, key, value)
                await session.commit()
                return True
            except Exception as e:
                print(e, flush=True)
                await session.rollback()
                return False

    async def record_marketer_withdrawal(
        self, marketer_username: str, amount: float, paid_users: int
    ) -> bool:
        """Atomically add `amount` to amount_paid if it is still available.

        Locks the marketer row so a double tap cannot withdraw the same earnings twice.
        """
        async with get_session_ctx() as session:
            result = await session.execute(
                select(Marketer)
                .where(Marketer.username == marketer_username)
                .with_for_update()
            )
            db_marketer = result.scalars().first()
            if db_marketer is None or db_marketer.barred:
                return False
            already_paid = int(db_marketer.amount_paid or 0)
            available = (1000 * paid_users * 0.2) - already_paid
            if amount < 1000 or amount > available + 1e-6:
                return False
            db_marketer.amount_paid = already_paid + int(round(amount))
            await session.commit()
            return True

    async def adjust_marketer_paid(self, marketer_username: str, delta: float) -> bool:
        """Used to roll back a withdrawal when the admin could not be notified."""
        async with get_session_ctx() as session:
            result = await session.execute(
                select(Marketer)
                .where(Marketer.username == marketer_username)
                .with_for_update()
            )
            db_marketer = result.scalars().first()
            if db_marketer is None:
                return False
            db_marketer.amount_paid = max(
                0, int(db_marketer.amount_paid or 0) + int(round(delta))
            )
            await session.commit()
            return True

    async def get_users_referred_by_marketer(self, marketer_username: str):
        async with get_session_ctx() as session:
            statement = select(User).where(User.referrer == marketer_username)
            results = await session.execute(statement=statement)
            users = results.scalars().all()
            # Count portal accounts, not rows: a student on Telegram AND WhatsApp has two
            # rows but is one referral (otherwise the marketer is paid twice).
            return {
                "all_users": len({u.user_id for u in users}),
                "paid_users": len({u.user_id for u in users if u.is_paid}),
            }

    async def verify_payment(self, body: bytes, session: AsyncSession):
        """Apply a verified Paystack success event to the portal account that paid.

        Legacy events without a channel remain Telegram events, preserving the
        existing bot's payment metadata contract.
        """
        try:
            payload: dict = json.loads(body)
        except ValueError:
            return {"status": "ignored", "reason": "invalid_json"}
        event = payload.get("event")
        data = payload.get("data") or {}
        if event != "charge.success":
            return {"status": "ignored", "reason": "unsupported_event"}

        metadata = data.get("metadata") or {}
        if not isinstance(metadata, dict):
            metadata = {}
        telegram_id = metadata.get("telegram_id")
        user_id = metadata.get("user_id")
        plan_type = metadata.get("type")
        if not user_id or plan_type not in {"semester", "session"}:
            return {"status": "ignored", "reason": "incomplete_metadata"}

        channel = metadata.get("channel") or (
            "whatsapp" if str(telegram_id).startswith("wa:") else "telegram"
        )
        expected_amount = 50000 if plan_type == "semester" else 100000
        amount = data.get("amount")
        try:
            if amount is not None and int(amount) != expected_amount:
                return {"status": "ignored", "reason": "amount_mismatch"}
        except (TypeError, ValueError):
            return {"status": "ignored", "reason": "amount_mismatch"}
        if data.get("currency") and data.get("currency") != "NGN":
            return {"status": "ignored", "reason": "currency_mismatch"}
        if data.get("status") and data.get("status") != "success":
            return {"status": "ignored", "reason": "transaction_not_successful"}

        # Paystack retries deliveries. Claim the reference atomically so concurrent or
        # repeated deliveries of the same payment can only be applied once.
        reference = data.get("reference")
        claim_key = f"paystack:processed:{reference}" if reference else None
        if claim_key:
            claimed = await red.set(claim_key, "1", nx=True, ex=60 * 60 * 24 * 365)
            if not claimed:
                return {"status": "already_processed"}

        try:
            # The metadata is covered by the verified signature, so the portal account it
            # names is trusted. Sync every channel row of that account.
            related_result = await session.execute(
                select(User).where(User.user_id == user_id)
            )
            related_users = related_result.scalars().all()
            if not related_users:
                # Money was taken but we can't match it: keep it for manual reconciliation
                # instead of silently dropping it.
                print(
                    f"UNMATCHED PAYSTACK PAYMENT: {reference} user_id={user_id}",
                    flush=True,
                )
                await red.rpush(
                    "paystack:unmatched",
                    json.dumps({"reference": reference, "metadata": metadata}),
                )
                return {"status": "ignored", "reason": "user_not_found"}

            today = date.today()
            base_date = today
            for related_user in related_users:
                exp = _as_date(related_user.expiry)
                if related_user.is_paid and exp is not None and exp > base_date:
                    base_date = (
                        exp  # paying early extends, instead of discarding, time left
                    )
            weeks = 16 if plan_type == "semester" else 24
            expiry_date = base_date + timedelta(weeks=weeks)
            for related_user in related_users:
                related_user.is_paid = True
                related_user.expiry = expiry_date
                try:
                    related_user.level = int(
                        metadata.get("level") or related_user.level
                    )
                except (TypeError, ValueError):
                    pass
            await session.commit()
            paid_ttl = max((expiry_date - today).days, 1) * 24 * 60 * 60
            await save_payment(
                user_id=user_id, truth_value="truth", ttl_seconds=paid_ttl
            )
        except Exception:
            if claim_key:
                await red.delete(claim_key)  # let Paystack's retry try again
            raise

        if channel == "whatsapp":
            phone = metadata.get("whatsapp_id") or str(telegram_id or "").removeprefix(
                "wa:"
            )
            gateway_url = os.getenv("WHATSAPP_GATEWAY_URL", "").rstrip("/")
            gateway_token = os.getenv("WHATSAPP_GATEWAY_TOKEN", "")
            if phone and gateway_url and gateway_token:
                try:
                    async with httpx.AsyncClient(timeout=20) as client:
                        await client.post(
                            f"{gateway_url}/send",
                            json={
                                "to": phone,
                                "text": "✅ Payment verified successfully! Your Acadex subscription is now active. Send MENU to continue.",
                            },
                            headers={"Authorization": f"Bearer {gateway_token}"},
                        )
                except Exception as exc:
                    print(f"WhatsApp payment notification failed: {exc}", flush=True)
        elif telegram_id:
            try:
                await bot.send_message(
                    chat_id=str(telegram_id),
                    text="✅ Payment Verified Successfully. Your Acadex subscription is now active.",
                )
            except Exception as exc:
                print(f"Telegram payment notification failed: {exc}", flush=True)
        return {"status": "success", "channel": channel}

    async def get_user(self, user_id: str, session: AsyncSession):
        """One portal account can have a Telegram/unlinked row plus WhatsApp rows.

        Always prefer the (at most one, see uq_users_user_id_non_whatsapp) non-WhatsApp row
        so callers get a deterministic row instead of an arbitrary one.
        """
        statement = (
            select(User)
            .where(user_id == User.user_id)
            .order_by(
                case((User.telegram_id.like("wa:%"), 1), else_=0),
                User.telegram_id,
            )
        )
        result = await session.execute(statement=statement)
        user = result.scalars().first()
        return user

    async def update_info(
        self,
        info: dict,
        session: AsyncSession,
        telegram_id: str = None,
        username: str = None,
    ):
        user = (
            await self.get_user_by_telegram_id(telegram_id=telegram_id, session=session)
            if telegram_id is not None
            else await self.get_user(user_id=username, session=session)
        )
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        for k, v in info.items():
            setattr(user, k, v)
        await session.commit()
        return {"Update": "Successful"}

    async def get_user_by_telegram_id(self, telegram_id: str, session: AsyncSession):
        if telegram_id is None:
            return (
                None  # `== None` would match an arbitrary row with a NULL telegram_id
            )
        result = await session.execute(
            select(User).where(telegram_id == User.telegram_id)
        )
        return result.scalars().first()

    async def payment_expired(
        self, user_id: str, telegram_id: str, session: AsyncSession
    ):
        """Check the shared portal account subscription across channel records."""
        result = await session.execute(select(User).where(User.user_id == user_id))
        related_users = result.scalars().all()
        if not related_users:
            raise HTTPException(status_code=404, detail="User not found")
        today = date.today()
        active_users = [
            item
            for item in related_users
            if item.is_paid
            and item.expiry is not None
            and today <= _as_date(item.expiry)
        ]
        if active_users:
            latest_expiry = max(_as_date(item.expiry) for item in active_users)
            for item in related_users:
                item.is_paid = True
                item.expiry = latest_expiry
            await session.commit()
            remaining = max((latest_expiry - today).days, 1)
            await save_payment(
                user_id=user_id,
                truth_value="truth",
                ttl_seconds=remaining * 24 * 60 * 60,
            )
            return False

        for item in related_users:
            item.is_paid = False
        await session.commit()
        await save_payment(user_id=user_id, truth_value="false")
        # Telegram payment flow only: never send a WhatsApp-namespaced (or missing) ID
        # to Telegram's Bot API.
        if telegram_id and not str(telegram_id).startswith("wa:"):
            try:
                await bot.send_message(
                    chat_id=str(telegram_id),
                    text="Payment Expired or Payment hasn't been made".title(),
                )
            except Exception as exc:
                print(f"Telegram expiry notification failed: {exc}", flush=True)
        return True


class UserService:
    async def add_university(self, university_name: str, session: AsyncSession):
        edited_university_name = university_name.lower().replace(" ", "_")
        new_university = University(university_name=university_name)
        session.add(new_university)
        await session.commit()
        return new_university

    async def get_university_by_name(university_name: str, session: AsyncSession):
        statement = select(University).where(
            University.university_name == university_name
        )
        result = await session.execute(statement=statement)
        university = result.scalars().all()
        return university

    async def add_faculty(
        self, faculty_name: str, university_name: str, session: AsyncSession
    ):
        university = await self.get_university_by_name(university_name=university)
        university_id = university.university_id
        new_faculty = Faculty(faculty_name=faculty_name,university_id=university_id)
        session.add(new_faculty)
        await session.commit()
        return new_faculty

    async def create_grades(self):
        pass

    async def create_semester(self):
        pass

    async def add_department(self):
        pass

    async def store_user_data(self):
        pass

    async def store_course_data(self):
        pass

    async def update_user_data(self):
        pass

    async def update_course_data(self):
        pass

    async def store_grade_point(self):
        pass

    async def filter_users_by_university(self):
        pass

    async def filter_users_by_faculty(self):
        pass

    async def filter_user_by_department(self):
        pass

    async def filter_user_by_university_faculty(self):
        pass

    async def filter_user_by_university_department(self):
        pass

    async def filter_users_by_highest_cgpa(self):
        pass

    async def filter_users_by_lowest_gpa(self):
        pass

    async def get_user_courses(self):
        pass

    async def filter_courses_by_grade(self):
        pass

    async def filter_courses_by_highest_gpa(self):
        pass

    async def get_university_with_top_students(self):
        pass

    async def get_univeristy_department_with_top_students(self):
        pass
