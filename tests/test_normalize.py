from chrome_bookmark_rescue.normalize import canonicalize_url


def test_canonicalize_removes_tracking_params():
    url = "https://www.example.com/page?utm_source=x&b=2&a=1&fbclid=abc#section"
    assert canonicalize_url(url) == "https://example.com/page?a=1&b=2"


def test_canonicalize_removes_trailing_slash():
    assert canonicalize_url("https://www.example.com/page/") == "https://example.com/page"


def test_canonicalize_keeps_meaningful_query_params():
    assert canonicalize_url("https://example.com/search?q=test") == "https://example.com/search?q=test"