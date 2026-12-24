"""Composition root and command-line entrypoint."""

import argparse
from pathlib import Path

import arcade

from voltworks.controller.classic import ClassicController
from voltworks.controller.modern import ModernController
from voltworks.model.catalog import load_catalog
from voltworks.model.project import Project
from voltworks.view.classic.editor_view import ClassicEditorView
from voltworks.view.modern.editor_view import EditorView

WINDOWS = {
    "classic": (1280, 820, "Voltworks Classic"),
    "modern": (1440, 900, "Voltworks Modern"),
}


def run(edition):
    """Run one independent UI over the shared project model."""
    try:
        width, height, title = WINDOWS[edition]
    except KeyError as error:
        raise ValueError(f"Неизвестная версия приложения: {edition}.") from error

    application_root = Path(__file__).resolve().parent
    catalog_path = application_root / "assets" / "component_catalog.json"
    catalog = load_catalog(catalog_path)
    controller_type = ClassicController if edition == "classic" else ModernController
    controller = controller_type(Project(), catalog)

    def save_project():
        path = controller.project_path
        if path is None:
            path = _choose_project_path(save=True)
        if path is not None:
            controller.save_project(path)

    def open_project():
        path = _choose_project_path(save=False)
        if path is None:
            return
        if _confirm_discard_changes(controller):
            controller.load_project(path)

    def new_project():
        if _confirm_discard_changes(controller):
            controller.new_project()

    view_type = ClassicEditorView if edition == "classic" else EditorView
    window = arcade.Window(
        width,
        height,
        title,
        resizable=True,
        vsync=True,
        update_rate=1 / 60,
        antialiasing=True,
        samples=4,
    )
    window.show_view(
        view_type(
            controller,
            on_save_requested=save_project,
            on_open_requested=open_project,
            on_new_requested=new_project,
        )
    )
    arcade.run()


def main():
    """Parse arguments for the Classic and Modern launchers."""
    parser = argparse.ArgumentParser(
        prog="voltworks",
        description="Standalone circuit-board editor.",
    )
    parser.add_argument(
        "edition",
        nargs="?",
        choices=tuple(WINDOWS),
        default="modern",
        help="application interface to launch",
    )
    arguments = parser.parse_args()
    run(arguments.edition)


def _choose_project_path(*, save):
    from tkinter import Tk, filedialog

    root = Tk()
    root.withdraw()
    try:
        if save:
            selected = filedialog.asksaveasfilename(
                parent=root,
                title="Сохранить проект",
                defaultextension=".vwp",
                filetypes=(
                    ("Проекты Voltworks", "*.vwp"),
                    ("JSON", "*.json"),
                ),
            )
        else:
            selected = filedialog.askopenfilename(
                parent=root,
                title="Открыть проект",
                filetypes=(
                    ("Проекты Voltworks", "*.vwp"),
                    ("JSON", "*.json"),
                ),
            )
    finally:
        root.destroy()
    return Path(selected) if selected else None


def _confirm_discard_changes(controller):
    if not controller.is_dirty:
        return True

    from tkinter import Tk, messagebox

    root = Tk()
    root.withdraw()
    try:
        return messagebox.askyesno(
            "Несохранённые изменения",
            "Изменения будут потеряны. Продолжить?",
            parent=root,
        )
    finally:
        root.destroy()
