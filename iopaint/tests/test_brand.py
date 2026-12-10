from iopaint.brand import load_brand


def test_brand_is_single_source():
    brand = load_brand()
    assert brand["name"] == "智图魔方"
    assert brand["nameEn"] == "Zhitu Mofang"
    assert brand["upstream"]["name"] == "IOPaint"
    assert brand["upstream"]["license"] == "Apache-2.0"
    assert brand["upstream"]["commit"]
