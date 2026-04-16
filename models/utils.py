def render_bar(
    current: int,
    maximum: int,
    *,
    width: int = 20,
    label: str | None = None,
    icon: str | None = None,
) -> str:
    ratio = current / maximum if maximum else 0
    filled = int(width * ratio)
    empty = width - filled

    bar = f"[{'█' * filled}{'░' * empty}] {current}/{maximum}"

    prefix = ""
    if icon:
        prefix += f"{icon} "
    if label:
        prefix += f"{label}: "

    return f"{prefix}{bar}"
