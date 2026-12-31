import pytest

from decorators import clean, handle_errors


def test_handle_errors_exits_with_message(capsys):
    @handle_errors("Fallo")
    def broken() -> None:
        raise ValueError("dato [red]malo[/red]")

    with pytest.raises(SystemExit) as error:
        broken()

    assert error.value.code == 1
    assert "(ValueError) Fallo: dato [red]malo[/red]" in capsys.readouterr().out


def test_clean_removes_control_characters():
    assert clean("a\x1b[31mb") == "a[31mb"
