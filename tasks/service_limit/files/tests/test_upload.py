from service.upload import accepts


def test_small_file():
    assert accepts(5)


def test_scanner_file_of_45_mb():
    assert accepts(45)


def test_huge_file_is_refused():
    assert not accepts(500)
