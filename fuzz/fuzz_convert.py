"""Fuzz convert.convert_hpgl with arbitrary text (atheris).

Run: python fuzz/fuzz_convert.py -max_total_time=60 fuzz/work/convert fuzz/corpus/convert
"""
import sys
from pathlib import Path

import atheris

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

with atheris.instrument_imports():
    import convert


def test_one_input(data):
    text = atheris.FuzzedDataProvider(data).ConsumeUnicodeNoSurrogates(len(data))
    try:
        result = convert.convert_hpgl(text)
    except ValueError:
        # Only an odd number of PD coordinates is rejected.
        return
    pieces = result.split(";")
    if pieces[-1] != "":
        raise AssertionError(f"output does not end with ';': {result!r}")
    for command in pieces[:-1]:
        if not command or command != command.strip():
            raise AssertionError(f"empty or padded command in {result!r}")
        if command.startswith("PD") and command.count(",") > 1:
            raise AssertionError(f"multi-point PD left in {result!r}")
    if convert.convert_hpgl(result) != result:
        raise AssertionError(f"converting twice changed {result!r}")


def main():
    atheris.Setup(sys.argv, test_one_input)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
