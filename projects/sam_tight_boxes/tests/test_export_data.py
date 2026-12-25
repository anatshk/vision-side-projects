"""Tests for the export to the folder that agents can read."""

import json
from pathlib import Path

import export_data
import make_split
import pytest


@pytest.fixture
def split_file(dataset_dir: Path, tmp_path: Path) -> Path:
    """Return a split file made from the fake dataset."""
    path = tmp_path / "split.json"
    make_split.main([str(dataset_dir), "--split-file", str(path)])
    return path


@pytest.fixture
def output_dir(dataset_dir: Path, split_file: Path, tmp_path: Path) -> Path:
    """Return the folder written by a full export."""
    path = tmp_path / "exported"
    export_data.main([str(dataset_dir), str(path), "--split-file", str(split_file)])
    return path


def test_train_and_val_have_centers_boxes_and_polygons(
    output_dir: Path, split_file: Path
) -> None:
    split = json.loads(split_file.read_text())
    for part in ("train", "val"):
        labels = json.loads((output_dir / f"{part}.json").read_text())
        assert sorted(labels) == split[part]
        image = labels[split[part][0]]
        assert (image["width"], image["height"]) == (400, 300)
        assert image["cells"][0] == {
            "center": [30.25, 50.0],
            "box": [10.0, 20.0, 50.5, 80.0],
            "polygon": [[10.0, 20.0], [50.5, 25.0], [30.0, 80.0]],
        }


def test_test_part_has_only_center_points(output_dir: Path, split_file: Path) -> None:
    split = json.loads(split_file.read_text())
    labels = json.loads((output_dir / "test_centers.json").read_text())
    assert sorted(labels) == split["test"]
    for image in labels.values():
        assert image["cells"] == [{"center": [30.25, 50.0]}, {"center": [150.0, 130.0]}]


def test_export_contains_only_expected_files(output_dir: Path) -> None:
    files = {path for path in output_dir.rglob("*") if path.is_file()}
    images = {path for path in files if path.suffix == ".jpg"}
    assert len(images) == 30
    assert {path.name for path in files - images} == {
        "train.json",
        "val.json",
        "test_centers.json",
    }
    assert not list(output_dir.rglob(".git"))


def test_images_are_copied_unchanged(output_dir: Path) -> None:
    copied = output_dir / "images" / "BASOPHILS" / "IMG_0003.jpg"
    assert copied.read_bytes() == b"BASOPHILS IMG_0003.jpg"


def test_export_refuses_an_existing_output_folder(
    dataset_dir: Path, split_file: Path, tmp_path: Path
) -> None:
    existing = tmp_path / "existing"
    existing.mkdir()
    with pytest.raises(FileExistsError):
        export_data.main(
            [str(dataset_dir), str(existing), "--split-file", str(split_file)]
        )


def test_export_refuses_a_split_that_does_not_match(
    dataset_dir: Path, split_file: Path, tmp_path: Path
) -> None:
    split = json.loads(split_file.read_text())
    split["test"].pop()
    split_file.write_text(json.dumps(split))
    output = tmp_path / "exported"
    with pytest.raises(ValueError, match="does not match"):
        export_data.main(
            [str(dataset_dir), str(output), "--split-file", str(split_file)]
        )
    assert not output.exists()
