"""Local color themes and theme preferences for DISC."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QSettings
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QComboBox,
    QColorDialog,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


@dataclass(frozen=True)
class Theme:
    name: str
    window: str
    panel: str
    text: str
    accent: str


PRESETS = {
    "Warm": Theme("Warm", "#f4f1ea", "#ffffff", "#28241f", "#a44f32"),
    "Midnight": Theme("Midnight", "#171a20", "#232832", "#f1f0ed", "#86bdd0"),
    "Forest": Theme("Forest", "#18241d", "#24342a", "#e8efe6", "#a6c98e"),
}
DEFAULT_THEME = PRESETS["Warm"]
COLOR_FIELDS = (
    ("window", "Window background"),
    ("panel", "Panels and library"),
    ("text", "Words and labels"),
    ("accent", "Buttons and highlights"),
)


def load_theme(settings: QSettings) -> Theme:
    name = settings.value("theme/name", DEFAULT_THEME.name, type=str)
    base = PRESETS.get(name, DEFAULT_THEME)
    colors = {
        field: settings.value(f"theme/{field}", getattr(base, field), type=str)
        for field, _label in COLOR_FIELDS
    }
    return Theme(name=name, **colors)


def save_theme(settings: QSettings, theme: Theme) -> None:
    settings.setValue("theme/name", theme.name)
    for field, _label in COLOR_FIELDS:
        settings.setValue(f"theme/{field}", getattr(theme, field))
    settings.sync()


class ThemeSettingsDialog(QDialog):
    """Let people pick a preset or set their own four interface colors."""

    def __init__(self, theme: Theme, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("DISC settings")
        self.setMinimumWidth(390)
        self.theme = theme

        layout = QVBoxLayout(self)
        intro = QLabel("Choose a starting theme, then adjust any color.")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        form = QFormLayout()
        self.preset = QComboBox()
        self.preset.addItems([*PRESETS, "Custom"])
        self.preset.setCurrentText(theme.name if theme.name in PRESETS else "Custom")
        self.preset.currentTextChanged.connect(self._preset_changed)
        form.addRow("Theme", self.preset)

        self.color_buttons: dict[str, QPushButton] = {}
        for field, label in COLOR_FIELDS:
            button = QPushButton()
            button.clicked.connect(
                lambda _checked=False, key=field: self._choose_color(key)
            )
            self.color_buttons[field] = button
            form.addRow(label, button)
        layout.addLayout(form)

        note = QLabel("Your theme is saved on this computer.")
        note.setStyleSheet("font-size: 12px;")
        layout.addWidget(note)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Save
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._refresh_color_buttons()

    def _preset_changed(self, name: str) -> None:
        preset_theme = PRESETS.get(name)
        if preset_theme is not None:
            self.theme = preset_theme
        elif name == "Custom" and self.theme.name != "Custom":
            self.theme = Theme(
                name="Custom",
                **{
                    key: getattr(self.theme, key)
                    for key, _label in COLOR_FIELDS
                },
            )
        self._refresh_color_buttons()

    def _choose_color(self, field: str) -> None:
        color = QColorDialog.getColor(
            QColor(getattr(self.theme, field)),
            self,
            f"Choose {dict(COLOR_FIELDS)[field].lower()}",
        )
        if not color.isValid():
            return
        self.theme = Theme(
            name="Custom",
            **{
                key: color.name() if key == field else getattr(self.theme, key)
                for key, _label in COLOR_FIELDS
            },
        )
        self.preset.blockSignals(True)
        self.preset.setCurrentText("Custom")
        self.preset.blockSignals(False)
        self._refresh_color_buttons()

    def _refresh_color_buttons(self) -> None:
        for field, label in COLOR_FIELDS:
            color = getattr(self.theme, field)
            self.color_buttons[field].setText(f"{label}  {color}")
            self.color_buttons[field].setStyleSheet(
                f"background-color: {color}; color: {self.theme.text}; "
                "padding: 7px; text-align: left;"
            )
