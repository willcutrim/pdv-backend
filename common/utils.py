def compact_dict(data: dict) -> dict:
    return {key: value for key, value in data.items() if value is not None}


def parse_bool(value):
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return value

    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "t", "sim", "yes", "y"}:
        return True
    if normalized in {"0", "false", "f", "nao", "no", "n"}:
        return False

    raise ValueError("Use um valor booleano valido.")
