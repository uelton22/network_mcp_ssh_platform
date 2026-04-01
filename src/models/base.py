from __future__ import annotations

from datetime import datetime  # noqa: F401
from typing import Literal  # noqa: F401

from pydantic import BaseModel, Field  # noqa: F401


class NetworkModel(BaseModel):
    """Base for all network models with common config."""

    model_config = {"populate_by_name": True, "str_strip_whitespace": True}
