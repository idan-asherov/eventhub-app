import backup


def test_backup_name_format():
    from datetime import datetime, timezone
    now = datetime(2027, 1, 5, 3, 4, 5, tzinfo=timezone.utc)
    assert backup.backup_name(now) == "eventhub-20270105-030405.archive.gz"


def names(count):
    return [f"eventhub-202701{d:02d}-000000.archive.gz" for d in range(1, count + 1)]


def test_select_old_deletes_oldest_and_keeps_newest():
    result = backup.select_old(names(10), 7)
    assert result == names(3)


def test_select_old_nothing_to_delete_when_few():
    assert backup.select_old(names(5), 7) == []


def test_select_old_ignores_unrelated_files():
    mixed = names(8) + ["notes.txt", "other-20270101.archive.gz"]
    assert backup.select_old(mixed, 7) == names(1)


def test_dump_to_file_writes_command_output(tmp_path):
    target = tmp_path / "out.bin"
    backup.dump_to_file("echo hello", str(target))
    assert target.read_bytes() == b"hello\n"
