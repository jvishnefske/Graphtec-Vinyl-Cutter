from pathlib import Path
import sys


def split_pen_down(command):
    """Split a pen-down command with several points into one PD per x,y pair.

    "PD1,2,3,4" becomes ["PD1,2", "PD3,4"]; a PD with at most one point is
    kept as it is. Spaces around coordinates are dropped. An odd number of
    coordinates is not valid HPGL.
    """
    coordinates = [c.strip() for c in command[2:].split(',')]
    if len(coordinates) <= 2:
        return [command]
    if len(coordinates) % 2:
        raise ValueError(f"PD needs x,y pairs: {command!r}")
    return [
        f"PD{coordinates[i]},{coordinates[i + 1]}"
        for i in range(0, len(coordinates), 2)
    ]


def convert_hpgl(content):
    """HPGL text with every multi-point PD split into single-point PDs.

    Commands are separated by ";"; surrounding whitespace and empty commands
    are dropped, and every command in the result ends with ";".
    """
    new_content = ""
    for command in content.split(';'):
        command = command.strip()
        if command:
            parts = split_pen_down(command) if command[0:2] == 'PD' else [command]
            new_content += ';'.join(parts) + ';'
    return new_content


def convert(file):
    """Write <name>_converted<suffix> next to file, which must be in the working directory."""
    base_dir = Path.cwd().resolve()
    input_path = (base_dir / file).resolve()
    if not input_path.is_relative_to(base_dir):
        raise ValueError(f"Input path must be within {base_dir}")

    with open(input_path, 'r', encoding='utf-8') as in_file:
        content = in_file.read()
    print(content)
    new_content = convert_hpgl(content)
    print(new_content)

    output_path = input_path.with_name(
        f"{input_path.stem}_converted{input_path.suffix}"
    ).resolve()
    if not output_path.is_relative_to(base_dir):
        raise ValueError(f"Output path must be within {base_dir}")

    with open(output_path, 'w', encoding='utf-8') as modified_file:
        modified_file.write(new_content)
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: convert.py <file>")
    convert(sys.argv[1])
