from pathlib import Path
import sys


def convert(file):
    base_dir = Path.cwd().resolve()
    input_path = (base_dir / file).resolve()
    if not input_path.is_relative_to(base_dir):
        raise ValueError(f"Input path must be within {base_dir}")

    with open(input_path, 'r', encoding='utf-8') as in_file:
        content = in_file.read()
    print(content)
    commands = content.split(';')
    print(commands)
    new_content = ""
    for command in commands:
        command = command.strip()
        if len(command) > 0:
            if command[0:2] == 'PD':
                print(command)
                split_command = command.split(',')
                if len(split_command) > 2:
                    print(split_command)
                    new_split_command = []
                    for i, c in enumerate(split_command):
                        if i == 0:
                            c = c[2:]
                        if not i % 2:
                            new_split_command.append(command[0:2] + c + ',' + split_command[i + 1])

                    print(new_split_command)
                    new_content += ';'.join(new_split_command) + ';'
                else:
                    new_content += command + ';'
            else:
                new_content += command + ';'

    print(new_content)

    output_path = input_path.with_name(
        f"{input_path.stem}_converted{input_path.suffix}"
    ).resolve()
    if not output_path.is_relative_to(base_dir):
        raise ValueError(f"Output path must be within {base_dir}")

    with open(output_path, 'w', encoding='utf-8') as modified_file:
        modified_file.write(new_content)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: convert.py <file>")
    convert(sys.argv[1])
