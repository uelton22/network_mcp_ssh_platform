from __future__ import annotations

import os

DEFAULT_MAX_ITEMS = int(os.getenv("MCP_MAX_ITEMS", "200"))

TRUNCATION_MESSAGE = (
    "Output truncado: exibindo {returned} de {total} registros. "
    "Use o parâmetro 'limit' para ajustar a quantidade retornada. "
    "Considere filtrar por parâmetros específicos (VLAN, VRF, prefix) "
    "para reduzir o volume de dados."
)


def truncate_output(
    items: list,
    *,
    limit: int | None = None,
    data_key: str = "items",
    extra: dict | None = None,
) -> dict:
    """Apply truncation to large result sets to protect LLM token limits.

    Returns a dict with the data, total_count, and truncation metadata.
    When truncated, includes a human-readable message that LLMs can relay
    to end users explaining that data was limited.
    """
    max_items = limit if limit is not None else DEFAULT_MAX_ITEMS
    total = len(items)

    result: dict = extra.copy() if extra else {}

    if total <= max_items:
        result[data_key] = items
        result["total_count"] = total
        result["truncated"] = False
        return result

    result[data_key] = items[:max_items]
    result["total_count"] = total
    result["returned_count"] = max_items
    result["truncated"] = True
    result["message"] = TRUNCATION_MESSAGE.format(returned=max_items, total=total)
    return result
