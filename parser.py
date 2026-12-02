KNOWN = {"FROM", "COPY", "RUN", "CMD", "WORKDIR", "ENV"}


def parse(text):
    instructions = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue  # skip blank lines and comments

        parts = line.split(maxsplit=1)
        op = parts[0].upper()
        if op not in KNOWN:
            raise ValueError(f"line {lineno}: unknown instruction {parts[0]!r}")
        if len(parts) < 2:
            raise ValueError(f"line {lineno}: {op} needs an argument")

        instructions.append((op, parts[1]))

    if not instructions or instructions[0][0] != "FROM":
        raise ValueError("first instruction must be FROM")
    return instructions