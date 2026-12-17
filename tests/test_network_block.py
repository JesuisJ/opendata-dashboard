import urllib.request

import pytest


def test_urlopen_is_blocked():
    with pytest.raises(RuntimeError, match="Network access is blocked"):
        urllib.request.urlopen("https://example.com")
