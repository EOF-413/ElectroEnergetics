"""Width-aware text helpers for fixed-size editor panels."""

from functools import lru_cache

import arcade

from voltworks.view.font_style import UI_FONT_NAME


@lru_cache(maxsize=2048)
def _text_width(text, font_size, bold):
    return arcade.Text(
        text,
        0,
        0,
        font_size=font_size,
        font_name=UI_FONT_NAME,
        bold=bold,
    ).content_width


def fit_text(
    text,
    max_width,
    font_size,
    *,
    bold=False,
):
    """Truncate a single line to the actual rendered width of the UI font."""
    if max_width <= 0:
        return ""
    if _text_width(text, font_size, bold) <= max_width:
        return text
    ellipsis = "…"
    low = 0
    high = len(text)
    while low < high:
        middle = (low + high + 1) // 2
        candidate = f"{text[:middle].rstrip()}{ellipsis}"
        if _text_width(candidate, font_size, bold) <= max_width:
            low = middle
        else:
            high = middle - 1
    return f"{text[:low].rstrip()}{ellipsis}"


def wrap_text(
    text,
    max_width,
    font_size,
    max_lines,
    *,
    bold=False,
):
    """Wrap words within a width and cap the result to a fixed line count."""
    if max_width <= 0 or max_lines <= 0:
        return ""
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if _text_width(candidate, font_size, bold) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = fit_text(word, max_width, font_size, bold=bold)
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        ellipsis_width = _text_width("…", font_size, bold)
        line_width = max(0.0, max_width - ellipsis_width)
        last_line = lines[-1]
        if _text_width(last_line, font_size, bold) > line_width:
            last_line = fit_text(last_line, line_width, font_size, bold=bold)
        lines[-1] = f"{last_line.rstrip('…')}…"
    return "\n".join(lines)


def draw_fitted_text(
    text,
    x,
    y,
    color,
    font_size,
    max_width,
    *,
    bold=False,
    **kwargs,
):
    """Draw a single line without allowing it to cross its panel boundary."""
    if max_width <= 0:
        return
    fitted = fit_text(text, max_width, font_size, bold=bold)
    arcade.draw_text(
        fitted,
        x,
        y,
        color,
        font_size,
        width=max_width,
        multiline=False,
        bold=bold,
        font_name=UI_FONT_NAME,
        **kwargs,
    )
