import hmac

from fastapi import FastAPI, Header, HTTPException, Depends
from .database_config import init_db, get_session
from .models import InitPayment
from fastapi.requests import Request
from .service import PaymentService
from whatsapp_bridge import router as whatsapp_router
from sqlalchemy.ext.asyncio import AsyncSession
from config import settings
from scraper_file import warm_browser, shutdown_browser
from contextlib import asynccontextmanager

service = PaymentService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server starting..")
    await init_db()
    await warm_browser()
    yield
    await shutdown_browser()
    print("Server ending..")


app = FastAPI(lifespan=lifespan)
app.include_router(whatsapp_router)


@app.get("/test")
async def check_health():
    return {"status": "ok"}


def _require_internal_token(authorization: str | None):
    """/init-payment is an internal endpoint: disabled unless INTERNAL_API_TOKEN is set."""
    token = settings.INTERNAL_API_TOKEN
    if not token or not hmac.compare_digest(
        (authorization or "").encode(), f"Bearer {token}".encode()
    ):
        raise HTTPException(status_code=403, detail="Forbidden")


@app.post("/init-payment")
async def initialize_payment(
    payload: InitPayment,
    authorization: str | None = Header(default=None),
    session: AsyncSession = Depends(get_session),
):
    _require_internal_token(authorization)
    user = None
    if payload.telegram_id:
        user = await service.get_user_by_telegram_id(
            telegram_id=payload.telegram_id, session=session
        )
    if user is None:
        user = await service.get_user(user_id=payload.user_id, session=session)
    if user is None:
        user = await service.create_user(user_info=payload)
    else:
        await service.update_info(
            telegram_id=user.telegram_id,
            username=user.user_id,
            info={"level": payload.level},
            session=session,
        )
    if await service.payment_expired(
        user_id=user.user_id,
        telegram_id=payload.telegram_id or user.telegram_id,
        session=session,
    ):
        plan_type = payload.type if payload.type in {"semester", "session"} else "session"
        metadata = {
            "type": plan_type,
            "telegram_id": payload.telegram_id or user.telegram_id,
            "level": user.level,
            "user_id": user.user_id,
        }
        payment_link_data = await service.generate_subscription_link(metadata)
        return payment_link_data
    return {"payment_link": None}


@app.post("/webhooks/paystack")
async def paystack_hook(
    request: Request,
    x_paystack_signature: str = Header(None),
    session: AsyncSession = Depends(get_session),
):
    body = await request.body()
    if not await service.verify_signature(body, x_paystack_signature):
        raise HTTPException(status_code=400, detail="Invalid signature")
    status = await service.verify_payment(body, session)
    return status
