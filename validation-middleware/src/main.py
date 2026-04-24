from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import ValidationError
import logging
import json
from typing import Callable, Awaitable

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ValidationMiddleware:
    def __init__(self, app: FastAPI):
        self.app = app
        self.app.middleware("http")(self.validate_request)
    
    async def validate_request(self, request: Request, call_next: Callable[[Request], Awaitable]) -> JSONResponse:
        try:
            # Process the request
            response = await call_next(request)
            return response
        except ValidationError as e:
            logger.error(f"Validation error for {request.url}: {e}")
            return JSONResponse(
                status_code=422,
                content={
                    "error": "Validation Error",
                    "details": e.errors()
                }
            )
        except Exception as e:
            logger.error(f"Unexpected error for {request.url}: {e}")
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal Server Error",
                    "message": "An unexpected error occurred"
                }
            )


def create_validation_middleware(app: FastAPI) -> ValidationMiddleware:
    return ValidationMiddleware(app)
