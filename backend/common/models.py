"""Common models and types across modules."""

from pydantic import BaseModel, Field
from typing import Optional, Any


class ErrorResponse(BaseModel):
    """Standard structured error response."""
    error_type: str
    message: str
    details: Optional[dict[str, Any]] = Field(default_factory=dict)
