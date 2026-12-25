"""
Copy the data that agents may read out of the protected dataset folder.
Run by Anat only. Exports all annotated images, full labels for train and validation,
and only the center points for test.
"""

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import shutil
from typing import Any

from annotations import AnnotatedImage, box_center, load_dataset, polygon_to_box
from make_split import DEFAULT_SPLIT_FILE

LABEL_FILES = {
    "train": "train.json",
    "val": "val.json",
    "test": "test_centers.json",
}


def image_labels(image: AnnotatedImage, centers_only: bool) -> dict[str, Any]:
    """Return the labels of one image in a form that JSON can store."""
    cells = []
    for polygon in image.polygons:
        box = polygon_to_box(polygon)
        cell: dict[str, Any] = {"center": box_center(box)}
        if not centers_only:
            cell.update(box=box, polygon=polygon)
        cells.append(cell)
    return {"width": image.width, "height": image.height, "cells": cells}


def main(arguments: Sequence[str] | None = None) -> None:
    """Export images and labels to a new folder."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--split-file", type=Path, default=DEFAULT_SPLIT_FILE)
    options = parser.parse_args(arguments)

    images = load_dataset(options.dataset_dir)
    split = json.loads(options.split_file.read_text(encoding="utf-8"))
    split_names = [name for part in LABEL_FILES for name in split[part]]
    if sorted(split_names) != sorted(images):
        raise ValueError("The split file does not match the annotated images")

    options.output_dir.mkdir(parents=True)
    for name in split_names:
        target = options.output_dir / "images" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(options.dataset_dir / name, target)
    for part, file_name in LABEL_FILES.items():
        labels = {
            name: image_labels(images[name], centers_only=part == "test")
            for name in split[part]
        }
        (options.output_dir / file_name).write_text(
            json.dumps(labels), encoding="utf-8"
        )
        print(f"{part}: {len(labels)} images")


if __name__ == "__main__":
    main()
