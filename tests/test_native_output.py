import pickle
from pathlib import Path

import numpy as np
from PIL import Image

from findingchart_guiplotter.image_fetchers import centered_tan_wcs
from findingchart_guiplotter.models import ChartSettings, ImageData, Target
from findingchart_guiplotter.renderer import export_chart
from findingchart_macapp.bridge.findingchart_bridge import _render, _save_chart_with_marker_payload


def test_native_preview_png_has_minimum_300_dpi(tmp_path):
    target = Target("SN", 210.0, 54.0)
    image = ImageData(
        np.ones((51, 51)), centered_tan_wcs(target, 51, 51, 0.25),
        "Observed image", "acquisition", "Single band",
    )
    cache_path = tmp_path / "image.pkl"
    with cache_path.open("wb") as handle:
        pickle.dump({"target": target, "image": image}, handle)

    result = _render({"imageCachePath": str(cache_path)}, tmp_path, tmp_path)

    with Image.open(Path(result["imagePath"])) as output:
        assert output.info["dpi"][0] >= 299.9
        assert output.info["dpi"][1] >= 299.9
        assert output.size == (2100, 2100)
    assert (result["imageWidth"], result["imageHeight"]) == (2100, 2100)


def test_native_and_standard_exports_render_identical_chart_pixels(tmp_path):
    target = Target("SN", 210.0, 54.0)
    image = ImageData(
        np.ones((51, 51)), centered_tan_wcs(target, 51, 51, 0.25),
        "Observed image", "acquisition", "Single band",
    )
    settings = ChartSettings()
    standard_path = tmp_path / "standard.png"
    native_path = tmp_path / "native.png"

    export_chart(standard_path, image, target, settings, dpi=300)
    _save_chart_with_marker_payload(native_path, image, target, settings, [], dpi=300)

    with Image.open(standard_path) as standard, Image.open(native_path) as native:
        assert np.array_equal(np.asarray(standard), np.asarray(native))
