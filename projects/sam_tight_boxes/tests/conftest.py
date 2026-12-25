"""Made-up RV-PBS dataset for tests. No real labels are used."""

from pathlib import Path

import pytest

IMAGES_PER_CLASS = {"BAND CELLS": 20, "BASOPHILS": 10}


def write_class_folder(folder: Path, image_count: int) -> None:
    """Write fake images and a CVAT file with two cells per image."""
    folder.mkdir(parents=True)
    images = []
    for index in range(image_count):
        name = f"IMG_{index:04d}.jpg"
        (folder / name).write_bytes(f"{folder.name} {name}".encode())
        images.append(
            f'<image id="{index}" name="{name}" width="400" height="300">'
            '<polygon label="cell" points="10.0,20.0;50.5,25.0;30.0,80.0"/>'
            '<polygon label="cell" points="100,100;200,100;200,160;100,160"/>'
            "</image>"
        )
    (folder / "annotations.xml").write_text(
        f"<annotations><meta/>{''.join(images)}</annotations>", encoding="utf-8"
    )


@pytest.fixture
def dataset_dir(tmp_path: Path) -> Path:
    """Return a fake dataset, including content that must not be exported."""
    root = tmp_path / "dataset"
    for class_name, image_count in IMAGES_PER_CLASS.items():
        write_class_folder(root / class_name, image_count)
    (root / "BASOPHILS" / "unlabeled.jpg").write_bytes(b"no annotation")
    (root / "TEST_MIXED").mkdir()
    (root / "TEST_MIXED" / "mixed.jpg").write_bytes(b"no annotation")
    (root / ".git").mkdir()
    return root
