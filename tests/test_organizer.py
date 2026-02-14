from src.core.organizer import Organizer


def test_scan_returns_list():
    org = Organizer()
    assert isinstance(org.scan(), list)
