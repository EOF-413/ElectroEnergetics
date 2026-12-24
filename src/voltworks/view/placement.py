"""Grid placement helpers shared by the editor views."""

MOUSE_BELOW_COMPONENT_CENTER_CELLS = 0.25


def centered_placement_origin(mouse_x, mouse_y, grid_origin, cell_size, footprint):
    """Snap the footprint center to the cursor, with the cursor slightly below it."""
    grid_x = (mouse_x - grid_origin[0]) / cell_size
    grid_y = (mouse_y - grid_origin[1]) / cell_size + MOUSE_BELOW_COMPONENT_CENTER_CELLS
    return round(grid_x - footprint[0] / 2), round(grid_y - footprint[1] / 2)
