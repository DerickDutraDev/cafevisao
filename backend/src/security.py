import os
from uuid import UUID

import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


def current_user(token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        response = httpx.get(
            os.environ["SUPABASE_URL"].rstrip("/") + "/auth/v1/user",
            headers={"apikey": os.environ["SUPABASE_ANON_KEY"],
                     "Authorization": f"Bearer {token.credentials}"},
            timeout=5,
        )
        if response.status_code in (401, 403):
            raise HTTPException(401, "Sessão inválida ou expirada.")
        response.raise_for_status()
        return UUID(response.json()["id"])
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise HTTPException(503, "Autenticação indisponível.") from exc
