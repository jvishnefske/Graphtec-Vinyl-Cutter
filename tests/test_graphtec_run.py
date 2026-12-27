"""graphtec-run.py: send the queued cut job to the cutter's serial port."""
import runpy
import sys
import types
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "graphtec-run.py"


class FakeSerial:
    opened = []

    def __init__(self, port, baudrate, stopbits):
        self.settings = (port, baudrate, stopbits)
        self.written = []
        self.closed = False
        FakeSerial.opened.append(self)

    def write(self, data):
        self.written.append(data)

    def close(self):
        self.closed = True


@pytest.fixture
def serial_port(monkeypatch):
    module = types.ModuleType("serial")
    module.Serial = FakeSerial
    module.STOPBITS_TWO = 2
    monkeypatch.setitem(sys.modules, "serial", module)
    monkeypatch.setattr(FakeSerial, "opened", [])
    return FakeSerial.opened


def test_the_queued_job_is_sent_and_moved_to_done(tmp_path, monkeypatch, serial_port):
    (tmp_path / "CUT_NOW").mkdir()
    (tmp_path / "CUT_DONE").mkdir()
    (tmp_path / "CUT_NOW" / "logo.hpgl").write_bytes(b"IN;PD1,1;")
    monkeypatch.chdir(tmp_path)
    runpy.run_path(str(SCRIPT), run_name="__main__")
    (port,) = serial_port
    assert port.settings == ("/dev/ttyS0", 9600, 2)
    assert port.written == [b"IN;PD1,1;"]
    assert port.closed
    assert not (tmp_path / "CUT_NOW" / "logo.hpgl").exists()
    assert (tmp_path / "CUT_DONE" / "logo.hpgl").read_bytes() == b"IN;PD1,1;"


def test_an_empty_queue_sends_nothing(tmp_path, monkeypatch, serial_port):
    (tmp_path / "CUT_NOW").mkdir()
    monkeypatch.chdir(tmp_path)
    with pytest.raises(IndexError):
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert serial_port == []
