"""Make the fixed train, validation and test split. Run once, by Anat only."""

import argparse
from collections.abc import Mapping, Sequence
import json
from pathlib import Path
import random

from annotations import AnnotatedImage, load_dataset

DEFAULT_SPLIT_FILE = Path(__file__).parent / "split.json"
VAL_FRACTION = 0.15
TEST_FRACTION = 0.15


def split_images(
    images: Mapping[str, AnnotatedImage], seed: int
) -> dict[str, list[str]]:
    """Split image names 70/15/15 within each class. Train gets the remainder."""
    names_by_class: dict[str, list[str]] = {}
    for name in sorted(images):
        names_by_class.setdefault(images[name].class_name, []).append(name)
    generator = random.Random(seed)
    split: dict[str, list[str]] = {"train": [], "val": [], "test": []}
    for class_name in sorted(names_by_class):
        names = names_by_class[class_name]
        generator.shuffle(names)
        val_end = round(len(names) * VAL_FRACTION)
        test_end = val_end + round(len(names) * TEST_FRACTION)
        split["val"] += names[:val_end]
        split["test"] += names[val_end:test_end]
        split["train"] += names[test_end:]
    return {part: sorted(names) for part, names in split.items()}


def main(arguments: Sequence[str] | None = None) -> None:
    """Write the split file, and refuse to replace an existing one."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_dir", type=Path)
    parser.add_argument("--split-file", type=Path, default=DEFAULT_SPLIT_FILE)
    parser.add_argument("--seed", type=int, default=0)
    options = parser.parse_args(arguments)
    split = split_images(load_dataset(options.dataset_dir), options.seed)
    with options.split_file.open("x", encoding="utf-8") as file:
        json.dump({"seed": options.seed, **split}, file, indent=2)
        file.write("\n")
    for part, names in split.items():
        print(f"{part}: {len(names)} images")


if __name__ == "__main__":
    main()
