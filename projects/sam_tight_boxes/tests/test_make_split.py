"""Tests for the fixed train, validation and test split."""

import json
from pathlib import Path

from annotations import load_dataset
from make_split import main, split_images
import pytest


def test_split_is_70_15_15_within_each_class(dataset_dir: Path) -> None:
    split = split_images(load_dataset(dataset_dir), seed=0)
    counts = {
        part: sum(name.startswith("BAND CELLS/") for name in names)
        for part, names in split.items()
    }
    assert counts == {"train": 14, "val": 3, "test": 3}


def test_every_image_is_in_exactly_one_part(dataset_dir: Path) -> None:
    images = load_dataset(dataset_dir)
    split = split_images(images, seed=0)
    assert sorted(sum(split.values(), [])) == sorted(images)


def test_split_depends_only_on_the_seed(dataset_dir: Path) -> None:
    images = load_dataset(dataset_dir)
    reordered = dict(reversed(list(images.items())))
    assert split_images(images, seed=0) == split_images(reordered, seed=0)
    assert split_images(images, seed=0) != split_images(images, seed=1)


def test_main_writes_only_the_seed_and_image_names(
    dataset_dir: Path, tmp_path: Path
) -> None:
    split_file = tmp_path / "split.json"
    main([str(dataset_dir), "--split-file", str(split_file)])
    content = json.loads(split_file.read_text())
    assert set(content) == {"seed", "train", "val", "test"}
    assert all(isinstance(name, str) for name in content["test"])


def test_main_does_not_replace_an_existing_split(
    dataset_dir: Path, tmp_path: Path
) -> None:
    split_file = tmp_path / "split.json"
    split_file.write_text("keep")
    with pytest.raises(FileExistsError):
        main([str(dataset_dir), "--split-file", str(split_file)])
    assert split_file.read_text() == "keep"
