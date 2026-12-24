"""Uniformly scale a fixed editor coordinate space to the resizable window."""

from math import ceil, floor

import arcade


class ScaledCoordinateView:
    def _initialize_scaled_coordinates(self, width, height):
        self._logical_width = width
        self._logical_height = height
        self._background_camera = None
        self._background_size = None
        self._scaled_camera = None
        self._scaled_window_size = None
        self._coordinate_transform = (1.0, 1.0, 0.0, 0.0)

    def _draw_window_background(self, color):
        screen_width, screen_height = self.window.ctx.screen.size
        screen_size = (screen_width, screen_height)
        if screen_size != self._background_size:
            self._background_camera = arcade.Camera2D(
                viewport=arcade.LBWH(0, 0, screen_width, screen_height),
                position=(screen_width / 2, screen_height / 2),
                projection=arcade.LBWH(
                    -screen_width / 2,
                    -screen_height / 2,
                    screen_width,
                    screen_height,
                ),
                window=self.window,
            )
            self._background_size = screen_size

        self.clear(color)
        self._background_camera.use()
        arcade.draw_lbwh_rectangle_filled(
            0,
            0,
            screen_width,
            screen_height,
            color,
        )

    def _use_scaled_coordinates(self):
        self._update_scaled_camera()
        self._scaled_camera.use()

    def _to_logical_coordinates(self, x, y):
        self._update_scaled_camera()
        scale_x, scale_y, offset_x, offset_y = self._coordinate_transform
        return (x - offset_x) / scale_x, (y - offset_y) / scale_y

    def _update_scaled_camera(self):
        window_width = self.window.width
        window_height = self.window.height
        window_size = (window_width, window_height)
        if window_size == self._scaled_window_size:
            return

        fit_scale = min(
            window_width / self._logical_width,
            window_height / self._logical_height,
        )
        if fit_scale >= 1:
            scale = float(floor(fit_scale))
            viewport_width = self._logical_width * int(scale)
            viewport_height = self._logical_height * int(scale)
            projection_width = self._logical_width
            projection_height = self._logical_height
        else:
            scale = fit_scale
            viewport_width = min(window_width, ceil(self._logical_width * scale))
            viewport_height = min(window_height, ceil(self._logical_height * scale))
            projection_width = viewport_width / scale
            projection_height = viewport_height / scale

        offset_x = (window_width - viewport_width) // 2
        offset_y = (window_height - viewport_height) // 2
        scale_x = viewport_width / projection_width
        scale_y = viewport_height / projection_height
        self._coordinate_transform = (
            scale_x,
            scale_y,
            offset_x + (projection_width - self._logical_width) * scale_x / 2,
            offset_y + (projection_height - self._logical_height) * scale_y / 2,
        )
        self._scaled_camera = arcade.Camera2D(
            viewport=arcade.LBWH(
                offset_x,
                offset_y,
                viewport_width,
                viewport_height,
            ),
            position=(self._logical_width / 2, self._logical_height / 2),
            projection=arcade.LBWH(
                -projection_width / 2,
                -projection_height / 2,
                projection_width,
                projection_height,
            ),
            window=self.window,
        )
        self._scaled_window_size = window_size
