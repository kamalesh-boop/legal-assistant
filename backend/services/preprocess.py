"""
Algorithm 1 – Query Processing

Steps:
1. Strip leading/trailing whitespace
2. Lowercase the input
3. Collapse multiple consecutive spaces into one
4. Validate: reject empty string after cleanup
5. Optionally check against prompt-injection blocklist
6. Return cleaned string or raise descriptive error for invalid input
"""
import re
from typing import List

from config import MAX_QUERY_LENGTH, PROMPT_INJECTION_BLOCKLIST

# Pairs (word in query, extra terms to append for retrieval only)
_LEGAL_EXPANSIONS = [
    (" act ", " law legislation statute "),
    (" contract ", " agreement enforceable law "),
    (" bail ", " arrest custody criminal procedure "),
    (" divorce ", " marriage dissolution "),
    (" consumer ", " goods consideration "),
    (" cheque ", " negotiable instrument bank "),
]


def _expand_legal_terms(query: str) -> str:
    """Append legal synonyms for retrieval; keeps query short and focused."""
    expanded = query
    for word, extra in _LEGAL_EXPANSIONS:
        if word in expanded and len(expanded) < 80:
            expanded = expanded + extra
            break
    return expanded.strip()


def preprocess_query(raw_query: str, blocklist: List[str] | None = None) -> str:
    """
    Preprocess and validate user query.

    Args:
        raw_query: Raw user input.
        blocklist: Optional list of forbidden phrases (default: config blocklist).

    Returns:
        Cleaned query string.

    Raises:
        ValueError: If query is empty after cleanup or fails validation.
    """
    if not raw_query or not isinstance(raw_query, str):
        raise ValueError("Query cannot be empty.")

    # Step 1: Strip leading/trailing whitespace
    cleaned = raw_query.strip()

    # Step 2: Lowercase
    cleaned = cleaned.lower()

    # Step 3: Collapse multiple spaces
    cleaned = re.sub(r"\s+", " ", cleaned)

    # Step 4: Reject empty after cleanup
    if not cleaned:
        raise ValueError("Query cannot be empty.")

    # Length check (backend enforcement)
    if len(cleaned) > MAX_QUERY_LENGTH:
        raise ValueError(f"Query must not exceed {MAX_QUERY_LENGTH} characters.")

    # Step 5: Prompt injection check
    blocklist = blocklist if blocklist is not None else PROMPT_INJECTION_BLOCKLIST
    for phrase in blocklist:
        if phrase.lower() in cleaned:
            raise ValueError("Query contains disallowed content.")

    # Step 6: Light query expansion for retrieval (legal terms)
    # Helps short queries like "what is act mean?" match docs that use "Act" (legislation)
    cleaned = _expand_legal_terms(cleaned)

    return cleaned
