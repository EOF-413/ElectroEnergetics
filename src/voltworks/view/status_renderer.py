"""Draw status messages within the available bottom-bar width."""

from voltworks.view.text_layout import draw_fitted_text


def draw_status_message(
    message,
    x,
    y,
    max_width,
    font_size,
    color,
):
    draw_fitted_text(
        message,
        x,
        y,
        color,
        font_size,
        max_width,
    )
