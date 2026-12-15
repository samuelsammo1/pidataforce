
"""Server-side Pi Network access-token verification."""

import httpx
from fastapi import HTTPException, status

PI_ME_URL = "https://api.minepi.com/v2/me"


async def verify_pi_access_token(access_token: str) -> dict:
    """Verify a Pi access token and return Pi's trusted user identity."""

    if not access_token or not access_token.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Pi access token",
        )

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                PI_ME_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Pi verification service timed out",
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not reach Pi verification service",
        )

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Pi access token",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Pi verification service returned an unexpected response",
        )

    try:
        user_data = response.json()
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Invalid response from Pi verification service",
        )

    uid = user_data.get("uid")
    username = user_data.get("username")

    if not isinstance(uid, str) or not uid.strip():
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Pi verification response did not contain a valid UID",
        )

    return {
        "pi_uid": uid,
        "username": username if isinstance(username, str) else None,
    }
