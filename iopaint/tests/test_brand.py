from iopaint.brand import load_brand
from iopaint.local_url import is_loopback_url


def test_brand_is_single_source():
    brand = load_brand()
    assert brand["name"] == "智图魔方"
    assert brand["nameEn"] == "Zhitu Mofang"
    assert brand["upstream"]["name"] == "IOPaint"
    assert brand["upstream"]["license"] == "Apache-2.0"
    assert brand["upstream"]["commit"]
    assert brand["version"] == "0.1.1"


def test_only_loopback_urls_may_be_opened():
    assert is_loopback_url("http://127.0.0.1:17356/")
    assert is_loopback_url("http://localhost:8080/api")
    assert not is_loopback_url("https://github.com/ftgcewfs123-pixel/zhitu-mofang")
    assert not is_loopback_url("https://github.com/Sanster/IOPaint")
    assert not is_loopback_url("http://example.com/")
    assert not is_loopback_url("")
