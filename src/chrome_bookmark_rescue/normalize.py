from __future__ import annotations

from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode


TRACKING_PARAMS_PREFIXES = (
    "utm_",
)

TRACKING_PARAMS_EXACT = {
    "fbclid",
    "gclid",
    "dclid",
    "msclkid",
    "igshid",
    "mc_cid",
    "mc_eid",
    "ref",
    "ref_src",
}


def chrome_time_to_iso(raw: str | int | None) -> str | None:
    """
    Chrome stores timestamps as microseconds since 1601-01-01 UTC.
    """
    if raw is None:
        return None

    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None

    if value <= 0:
        return None

    epoch = datetime(1601, 1, 1, tzinfo=timezone.utc)
    dt = epoch + timedelta(microseconds=value)
    return dt.isoformat()


def canonicalize_url(url: str) -> str:
    """
    Canonicalize URLs enough for practical bookmark deduplication.

    Important:
    - Google search URLs are reduced to google search?q=<query>
    - Tracking params are removed
    - fragments are dropped
    """
    url = url.strip()
    if not url:
        return url

    try:
        parts = urlsplit(url)
    except Exception:
        return url

    scheme = parts.scheme.lower()
    netloc = parts.netloc.lower()

    if netloc.startswith("www."):
        netloc = netloc[4:]

    path = parts.path or "/"

    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")

    query_pairs = []

    raw_pairs = parse_qsl(parts.query, keep_blank_values=True)

    # Special handling for Google searches.
    # This prevents the same search from being treated as different just
    # because Google added ei, ved, sourceid, sclient, etc.
    if "google." in netloc and path == "/search":
        q_values = [value for key, value in raw_pairs if key == "q"]
        if q_values:
            return urlunsplit((scheme, netloc, "/search", urlencode({"q": q_values[0]}), ""))

    for key, value in raw_pairs:
        key_lower = key.lower()

        if key_lower in TRACKING_PARAMS_EXACT:
            continue

        if any(key_lower.startswith(prefix) for prefix in TRACKING_PARAMS_PREFIXES):
            continue

        # Remove common noisy Google/search params.
        if key_lower in {
            "sca_esv",
            "sca_upv",
            "ei",
            "ved",
            "uact",
            "oq",
            "gs_lp",
            "sclient",
            "sourceid",
            "ie",
            "rlz",
            "aqs",
            "biw",
            "bih",
            "dpr",
            "udm",
            "prmd",
            "sa",
            "sxsrf",
            "iflsig",
            "sqi",
            "ictx",
            "vhid",
            "vssid",
        }:
            continue

        query_pairs.append((key, value))

    query_pairs.sort()
    query = urlencode(query_pairs, doseq=True)

    fragment = ""

    return urlunsplit((scheme, netloc, path, query, fragment))