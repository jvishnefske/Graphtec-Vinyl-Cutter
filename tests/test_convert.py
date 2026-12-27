"""convert.py: splitting multi-point PD commands for the Graphtec cutter."""
import runpy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import convert  # noqa: E402

SAMPLES = ROOT / "Test Files"


def commands(hpgl):
    return [c.strip() for c in hpgl.split(";") if c.strip()]


def test_multi_point_pen_down_is_split_into_pairs():
    assert convert.split_pen_down("PD1,2,3,4,5,6") == ["PD1,2", "PD3,4", "PD5,6"]
    assert convert.split_pen_down("PD 1, 2,\t3 ,4") == ["PD1,2", "PD3,4"]


@pytest.mark.parametrize("command", ["PD", "PD1,2", "PD7"])
def test_single_point_pen_down_is_kept(command):
    assert convert.split_pen_down(command) == [command]


def test_odd_number_of_coordinates_is_rejected():
    with pytest.raises(ValueError, match="x,y pairs"):
        convert.split_pen_down("PD1,2,3")


def test_convert_hpgl_keeps_other_commands_and_drops_empty_ones():
    assert convert.convert_hpgl(" IN; ;SP1;PD1,2,3,4;PU0,0;\n") == "IN;SP1;PD1,2;PD3,4;PU0,0;"
    assert convert.convert_hpgl("") == ""


def test_sample_square_matches_the_converted_sample():
    source = (SAMPLES / "square_10mm.hpgl").read_text(encoding="utf-8")
    expected = (SAMPLES / "square_10mm_converted.hpgl").read_text(encoding="utf-8")
    converted = convert.convert_hpgl(source)
    assert converted == "IN;SP1;PU2,398;PD398,398;PD398,2;PD2,2;PD2,398;SP0;PU0,0;IN;"
    assert commands(converted) == commands(expected)


def test_convert_writes_the_converted_file_next_to_the_input(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "job.hpgl").write_text("IN;PD1,1,2,2;", encoding="utf-8")
    output = convert.convert("job.hpgl")
    assert output == tmp_path.resolve() / "job_converted.hpgl"
    assert output.read_text(encoding="utf-8") == "IN;PD1,1;PD2,2;"
    printed = capsys.readouterr().out
    assert printed == "IN;PD1,1,2,2;\nIN;PD1,1;PD2,2;\n"


def test_convert_refuses_files_outside_the_working_directory(tmp_path, monkeypatch):
    inside = tmp_path / "inside"
    inside.mkdir()
    (tmp_path / "outside.hpgl").write_text("IN;", encoding="utf-8")
    monkeypatch.chdir(inside)
    with pytest.raises(ValueError, match="Input path must be within"):
        convert.convert("../outside.hpgl")


def test_convert_refuses_an_output_path_outside_the_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "job.hpgl").write_text("IN;", encoding="utf-8")
    real_with_name = Path.with_name

    def escaping_with_name(self, name):
        return real_with_name(self, name).parent.parent / name

    monkeypatch.setattr(Path, "with_name", escaping_with_name)
    with pytest.raises(ValueError, match="Output path must be within"):
        convert.convert("job.hpgl")


def test_command_line(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "a.hpgl").write_text("PD0,0,1,1;", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["convert.py", "a.hpgl"])
    runpy.run_path(str(ROOT / "convert.py"), run_name="__main__")
    assert (tmp_path / "a_converted.hpgl").read_text(encoding="utf-8") == "PD0,0;PD1,1;"


def test_command_line_without_a_file_prints_usage(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["convert.py"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(ROOT / "convert.py"), run_name="__main__")
    assert exc.value.code == "Usage: convert.py <file>"
