import pytest

from palette import (
    DEFAULT_BASE,
    MODES,
    create_palette,
    normalize_hex,
    readable_text_color,
)


def test_normalize_hex_accepts_lowercase_without_hash():
    assert normalize_hex("e76f51") == DEFAULT_BASE


@pytest.mark.parametrize("value", ["", "#123", "red", "#GG0000", "#123456; color: red"])
def test_normalize_hex_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        normalize_hex(value)


@pytest.mark.parametrize("mode", MODES)
def test_each_mode_returns_five_readable_swatches(mode):
    palette = create_palette(DEFAULT_BASE, mode)

    assert len(palette.swatches) == 5
    assert any(swatch.hex == DEFAULT_BASE for swatch in palette.swatches)
    assert all(swatch.hex.startswith("#") for swatch in palette.swatches)
    assert all(swatch.text_color in {"#17242D", "#F4F8FA"} for swatch in palette.swatches)


def test_complementary_palette_contains_opposite_color():
    palette = create_palette("#FF0000", "complementary")

    assert any(swatch.hex == "#00FFFF" for swatch in palette.swatches)


def test_text_color_remains_readable_on_extreme_backgrounds():
    assert readable_text_color("#FFFFFF") == "#17242D"
    assert readable_text_color("#000000") == "#F4F8FA"


def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError, match="Неизвестная схема"):
        create_palette(DEFAULT_BASE, "random")
