from src.core.file_handler import FileHandler


def test_copy_and_move_smoke():
    fh = FileHandler()
    assert hasattr(fh, 'copy')
    assert hasattr(fh, 'move')
