import uuid

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import UserOut
from app.utils.security import create_access_token, hash_password, verify_password


async def register_user(
    db: AsyncSession, email: str, password: str, full_name: str, org_name: str
) -> tuple[str, UserOut]:
    # Check existing
    existing = await db.execute(select(User).where(User.email == email))
    if existing.scalar_one_or_none():
        raise ValueError("Email already registered")

    org = Organization(name=org_name)
    db.add(org)
    await db.flush()

    user = User(
        org_id=org.org_id,
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        role="Admin",
    )
    db.add(user)
    await db.flush()

    token = create_access_token({"sub": str(user.user_id), "org": str(org.org_id)})
    user_out = UserOut(
        user_id=str(user.user_id),
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        org_id=str(user.org_id),
        avatar_url=user.avatar_url,
    )
    return token, user_out


async def login_user(db: AsyncSession, email: str, password: str) -> tuple[str, UserOut]:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user or not user.password_hash or not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")
    if not user.is_active:
        raise ValueError("Account is inactive")

    token = create_access_token({"sub": str(user.user_id), "org": str(user.org_id)})
    user_out = UserOut(
        user_id=str(user.user_id),
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        org_id=str(user.org_id),
        avatar_url=user.avatar_url,
    )
    return token, user_out


async def google_oauth_login(db: AsyncSession, code: str, redirect_uri: str | None = None) -> tuple[str, UserOut]:
    """Exchange Google OAuth code for user info and create/login user."""
    token_url = "https://oauth2.googleapis.com/token"
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            token_url,
            data={
                "code": code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": redirect_uri or settings.GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
        )
        token_data = token_resp.json()

        if "error" in token_data:
            raise ValueError(f"Google OAuth error: {token_data.get('error_description', token_data['error'])}")

        userinfo_resp = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {token_data['access_token']}"},
        )
        userinfo = userinfo_resp.json()

    google_id = userinfo["id"]
    email = userinfo["email"]
    full_name = userinfo.get("name", email.split("@")[0])
    avatar_url = userinfo.get("picture")

    # Check for existing user by google_id or email
    result = await db.execute(
        select(User).where((User.google_id == google_id) | (User.email == email))
    )
    user = result.scalar_one_or_none()

    if user:
        if not user.google_id:
            user.google_id = google_id
            user.avatar_url = avatar_url
        await db.flush()
    else:
        org = Organization(name=f"{full_name}'s Organization")
        db.add(org)
        await db.flush()

        user = User(
            org_id=org.org_id,
            email=email,
            full_name=full_name,
            role="Admin",
            google_id=google_id,
            avatar_url=avatar_url,
        )
        db.add(user)
        await db.flush()

    token = create_access_token({"sub": str(user.user_id), "org": str(user.org_id)})
    user_out = UserOut(
        user_id=str(user.user_id),
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        org_id=str(user.org_id),
        avatar_url=user.avatar_url,
    )
    return token, user_out
