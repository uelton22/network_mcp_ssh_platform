from __future__ import annotations

from pydantic import BaseModel, Field


class CommandResult(BaseModel):
    command: str
    output: str
    success: bool = True
    error: str | None = None


class ConfigResult(BaseModel):
    success: bool
    commands_sent: list[str] = Field(default_factory=list)
    output: str = ""
    error: str | None = None
    rollback_available: bool = False
