"""Построение цветовых палитр без сторонних графических библиотек."""

import colorsys
import re
from dataclasses import dataclass

HEX_PATTERN = re.compile(r"^#[0-9A-F]{6}$")
DEFAULT_BASE = "#E76F51"
DEFAULT_MODE = "analogous"

MODES = {
    "analogous": {
        "label": "Аналоговая",
        "description": "Соседние оттенки создают спокойное и связное сочетание.",
    },
    "complementary": {
        "label": "Комплементарная",
        "description": "Противоположный цвет добавляет контраст и помогает выделить акцент.",
    },
    "triadic": {
        "label": "Триада",
        "description": "Три равноудалённых оттенка дают живую, но уравновешенную палитру.",
    },
    "monochrome": {
        "label": "Монохромная",
        "description": "Один оттенок раскрывается через светлые и тёмные вариации.",
    },
}


@dataclass(frozen=True)
class Swatch:
    name: str
    hex: str
    text_color: str


@dataclass(frozen=True)
class Palette:
    base: str
    mode: str
    mode_label: str
    description: str
    swatches: list[Swatch]


def normalize_hex(value: str) -> str:
    """Приводит HEX к виду #A1B2C3 и отклоняет небезопасные значения."""
    normalized = value.strip().upper()
    if not normalized.startswith("#"):
        normalized = f"#{normalized}"
    if not HEX_PATTERN.fullmatch(normalized):
        raise ValueError("Введите цвет в формате HEX: например, #E76F51.")
    return normalized


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    normalized = normalize_hex(value)
    return tuple(int(normalized[index : index + 2], 16) for index in (1, 3, 5))


def rgb_to_hex(red: int, green: int, blue: int) -> str:
    return f"#{red:02X}{green:02X}{blue:02X}"


def hex_to_hls(value: str) -> tuple[float, float, float]:
    red, green, blue = (channel / 255 for channel in hex_to_rgb(value))
    return colorsys.rgb_to_hls(red, green, blue)


def hls_to_hex(hue: float, lightness: float, saturation: float) -> str:
    red, green, blue = colorsys.hls_to_rgb(
        hue % 1,
        min(0.92, max(0.08, lightness)),
        min(1, max(0, saturation)),
    )
    return rgb_to_hex(*(round(channel * 255) for channel in (red, green, blue)))


def relative_luminance(value: str) -> float:
    """Рассчитывает относительную яркость для выбора читаемого цвета текста."""
    channels = []
    for channel in hex_to_rgb(value):
        normalized = channel / 255
        channels.append(
            normalized / 12.92
            if normalized <= 0.04045
            else ((normalized + 0.055) / 1.055) ** 2.4
        )
    red, green, blue = channels
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def readable_text_color(background: str) -> str:
    dark = "#17242D"
    light = "#F4F8FA"
    background_luminance = relative_luminance(background)
    dark_contrast = (background_luminance + 0.05) / (relative_luminance(dark) + 0.05)
    light_contrast = (relative_luminance(light) + 0.05) / (background_luminance + 0.05)
    return dark if dark_contrast >= light_contrast else light


def create_palette(base: str, mode: str) -> Palette:
    """Возвращает пять согласованных цветов для выбранной схемы."""
    normalized_base = normalize_hex(base)
    if mode not in MODES:
        allowed = ", ".join(MODES)
        raise ValueError(f"Неизвестная схема. Доступны: {allowed}.")

    hue, lightness, saturation = hex_to_hls(normalized_base)
    specifications = {
        "analogous": [
            (-40 / 360, 0.10, "Соседний свет"),
            (-20 / 360, 0.04, "Соседний тон"),
            (0, 0, "Базовый"),
            (20 / 360, -0.03, "Соседний акцент"),
            (40 / 360, -0.10, "Соседняя глубина"),
        ],
        "complementary": [
            (0, 0.16, "Свет базового"),
            (0, 0, "Базовый"),
            (180 / 360, 0, "Противоположный"),
            (180 / 360, 0.14, "Свет противоположного"),
            (0, -0.18, "Глубина базового"),
        ],
        "triadic": [
            (0, 0, "Базовый"),
            (120 / 360, 0, "Второй луч"),
            (240 / 360, 0, "Третий луч"),
            (0, 0.18, "Свет базового"),
            (240 / 360, -0.14, "Тень третьего"),
        ],
        "monochrome": [
            (0, 0.30, "Дымка"),
            (0, 0.15, "Светлый"),
            (0, 0, "Базовый"),
            (0, -0.14, "Глубокий"),
            (0, -0.28, "Тёмный"),
        ],
    }

    swatches = []
    for hue_offset, lightness_offset, name in specifications[mode]:
        color = hls_to_hex(hue + hue_offset, lightness + lightness_offset, saturation)
        swatches.append(Swatch(name=name, hex=color, text_color=readable_text_color(color)))

    return Palette(
        base=normalized_base,
        mode=mode,
        mode_label=MODES[mode]["label"],
        description=MODES[mode]["description"],
        swatches=swatches,
    )
