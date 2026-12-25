"""Tests for reading annotations and converting polygons."""

from pathlib import Path

from annotations import box_center, load_dataset, polygon_to_box


def test_polygon_to_box_uses_the_extreme_coordinates() -> None:
    polygon = [(10.0, 20.0), (50.5, 25.0), (30.0, 80.0)]
    assert polygon_to_box(polygon) == (10.0, 20.0, 50.5, 80.0)


def test_box_center_is_the_middle_of_the_box() -> None:
    assert box_center((10.0, 20.0, 50.0, 80.0)) == (30.0, 50.0)


def test_load_dataset_keeps_only_annotated_images(dataset_dir: Path) -> None:
    images = load_dataset(dataset_dir)
    assert len(images) == 30
    assert "BASOPHILS/unlabeled.jpg" not in images
    assert not any(name.startswith("TEST_MIXED/") for name in images)


def test_load_dataset_reads_size_and_all_cells(dataset_dir: Path) -> None:
    image = load_dataset(dataset_dir)["BAND CELLS/IMG_0000.jpg"]
    assert (image.class_name, image.width, image.height) == ("BAND CELLS", 400, 300)
    assert image.polygons == [
        [(10.0, 20.0), (50.5, 25.0), (30.0, 80.0)],
        [(100.0, 100.0), (200.0, 100.0), (200.0, 160.0), (100.0, 160.0)],
    ]
