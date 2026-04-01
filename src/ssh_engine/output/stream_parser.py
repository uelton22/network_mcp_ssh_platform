from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from src.ssh_engine.cli.prompt_handler import PromptHandler
from src.ssh_engine.output.processor import OutputProcessor

DEFAULT_CHUNK_SIZE = 4096


class StreamParser:
    """Handle streaming/chunked CLI output for large command results."""

    def __init__(
        self,
        prompt_handler: PromptHandler | None = None,
        output_processor: OutputProcessor | None = None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ) -> None:
        self._prompt_handler = prompt_handler or PromptHandler()
        self._output_processor = output_processor or OutputProcessor()
        self._chunk_size = chunk_size

    async def read_stream(
        self,
        reader: asyncio.StreamReader,
        vendor: str,
        timeout: float = 60.0,
    ) -> str:
        """Read from an async stream until the vendor prompt is detected or timeout."""
        buffer = ""
        try:
            while True:
                chunk = await asyncio.wait_for(
                    reader.read(self._chunk_size),
                    timeout=timeout,
                )
                if not chunk:
                    break
                buffer += chunk.decode("utf-8", errors="replace")
                if self._prompt_handler.matches_prompt(buffer, vendor):
                    break
        except TimeoutError:
            pass
        return buffer

    async def iter_chunks(
        self,
        reader: asyncio.StreamReader,
        vendor: str,
        timeout: float = 60.0,
    ) -> AsyncIterator[str]:
        """Yield cleaned chunks as they arrive from the stream."""
        try:
            while True:
                chunk = await asyncio.wait_for(
                    reader.read(self._chunk_size),
                    timeout=timeout,
                )
                if not chunk:
                    break
                decoded = chunk.decode("utf-8", errors="replace")
                cleaned = self._output_processor.remove_ansi_codes(decoded)
                yield cleaned
                if self._prompt_handler.matches_prompt(decoded, vendor):
                    break
        except TimeoutError:
            return
