import pytest

from nrdphish.common import host_from_url, registered_domain


@pytest.mark.parametrize("url,expected", [
    ("https://Login.PayPal-Secure.com/x?y=1", "paypal-secure.com"),
    ("http://user:pass@evil.co.uk:8080/a", "evil.co.uk"),
    ("evil.top.", "evil.top"),
    ("https://a.b.weebly.com/x", "weebly.com"),          # private suffix bị bỏ -> gom về nền tảng
    ("https://user.github.io/", "github.io"),
    ("https://xn--pypal-4ve.com/", "xn--pypal-4ve.com"),
    ("https://pаypal.com/", "xn--pypal-4ve.com"),     # chữ 'а' Cyrillic -> punycode
])
def test_registered_domain(url, expected):
    assert registered_domain(url) == expected


@pytest.mark.parametrize("bad", ["", None, "http://192.168.1.1/login", "http://[::1]/", "http://-bad-.com",
                                 "http://localhost/", "http://" + "a" * 64 + ".com", "not a url at all"])
def test_registered_domain_rejects_invalid(bad):
    assert registered_domain(bad) is None


def test_host_from_url_strips_backslash_and_fragment():
    assert host_from_url("http://evil.com\\@good.com/") == "evil.com"
    assert host_from_url("http://evil.com#@good.com") == "evil.com"
