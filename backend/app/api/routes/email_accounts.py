import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.email_account import EmailAccount
from app.models.user import User
from app.utils.deps import get_current_user

router = APIRouter(prefix="/email-accounts", tags=["Email Accounts"])


class ConnectGmailRequest(BaseModel):
    code: str
    redirect_uri: str


class ConnectSMTPRequest(BaseModel):
    email_address: str
    smtp_host: str
    smtp_port: int = 587
    smtp_username: str
    smtp_password: str
    daily_send_limit: int = 200


class EmailAccountOut(BaseModel):
    email_account_id: uuid.UUID
    provider: str
    email_address: str
    is_active: bool
    daily_send_limit: int
    sends_today: int

    model_config = {"from_attributes": True}


@router.get("", response_model=list[EmailAccountOut])
async def list_email_accounts(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List user's connected email accounts."""
    result = await db.execute(
        select(EmailAccount).where(EmailAccount.user_id == user.user_id)
    )
    return [EmailAccountOut.model_validate(a) for a in result.scalars().all()]


@router.post("/gmail", response_model=EmailAccountOut)
async def connect_gmail(
    request: ConnectGmailRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Connect Gmail via OAuth."""
    import httpx
    from app.config.settings import settings

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": request.code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": request.redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Google OAuth failed")
        tokens = resp.json()

    # Get user email
    async with httpx.AsyncClient() as client:
        profile = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        email = profile.json().get("email", "")

    account = EmailAccount(
        user_id=user.user_id,
        provider="gmail",
        email_address=email,
        oauth_tokens=tokens,
        is_active=True,
        daily_send_limit=200,
    )
    db.add(account)
    await db.flush()
    return EmailAccountOut.model_validate(account)


@router.post("/smtp", response_model=EmailAccountOut)
async def connect_smtp(
    request: ConnectSMTPRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Connect an SMTP email account."""
    account = EmailAccount(
        user_id=user.user_id,
        provider="smtp",
        email_address=request.email_address,
        smtp_host=request.smtp_host,
        smtp_port=request.smtp_port,
        smtp_username=request.smtp_username,
        smtp_password=request.smtp_password,
        is_active=True,
        daily_send_limit=request.daily_send_limit,
    )
    db.add(account)
    await db.flush()
    return EmailAccountOut.model_validate(account)


@router.delete("/{account_id}")
async def remove_email_account(
    account_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Remove a connected email account."""
    result = await db.execute(
        select(EmailAccount).where(
            EmailAccount.email_account_id == account_id,
            EmailAccount.user_id == user.user_id,
        )
    )
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    await db.delete(account)
    return {"message": "Email account removed"}
