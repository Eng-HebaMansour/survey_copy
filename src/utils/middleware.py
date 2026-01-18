from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException, Request, APIRouter, status
from starlette.middleware.base import BaseHTTPMiddleware
from src.utils.auth_api import is_ip_whitelisted
from src.config.config import url
from dotenv import load_dotenv
import os
import logging


load_dotenv()
logger = logging.getLogger("Survey Generator API")

AUTH_PASSWORD = os.environ.get("API_AUTH_PASSWORD", "your-secure-password-here")
if not AUTH_PASSWORD:
    raise EnvironmentError("Missing required environment variable: API_AUTH_PASSWORD")

class PasswordAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        logger.info("api.py | PasswordAuthMiddleware | Checking password...")

        open_paths = ["/docs", "/redoc", "/openapi.json"]
        if request.url.path in open_paths:
            logger.info("middleware | PasswordAuthMiddleware | Open path bypassed.")
            return await call_next(request)

        auth_password = request.headers.get("X-API-Password")
        if not auth_password:
            logger.warning("middleware | PasswordAuthMiddleware | Missing password header.")
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid or missing API password in X-API-Password header"}
            )

        if auth_password != AUTH_PASSWORD:
            logger.warning("middleware | PasswordAuthMiddleware | Wrong password received.")
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid or missing API password in X-API-Password header"}
            )

        logger.info("middleware| PasswordAuthMiddleware | Password valid.")
        return await call_next(request)

class IPBlockMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        logger.info("middleware | IPBlockMiddleware | Received request.")

        client_ip = request.client.host
        logger.info(f"middleware | IPBlockMiddleware | Initial client IP: {client_ip}")

        remote_addr = request.headers.get("remote_addr", None)
        x_forwarded_for = request.headers.get("X-Forwarded-For")

        if remote_addr:
            client_ip = remote_addr
            logger.info(f"middleware | IPBlockMiddleware | Using remote_addr: {client_ip}")
        elif x_forwarded_for:
            client_ip = x_forwarded_for.split(",")[0].strip()
            logger.info(f"api.py | IPBlockMiddleware | Using X-Forwarded-For: {client_ip}")

        is_whitelisted = is_ip_whitelisted(url["BASE_URL"], client_ip)
        logger.info(f"api.py | IPBlockMiddleware | Whitelist result for {client_ip}: {is_whitelisted}")

        if not is_whitelisted:
            logger.warning(f"middleware | IPBlockMiddleware | BLOCKED IP: {client_ip}")
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": f"Access denied for IP: {client_ip}"}
            )
        return await call_next(request)