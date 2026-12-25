"""Read RV-PBS polygon annotations and convert them to boxes and center points."""

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ElementTree

Point = tuple[float, float]
Polygon = list[Point]
Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class AnnotatedImage:
    """One image with the polygon of each labeled cell, in pixels."""

    class_name: str
    width: int
    height: int
    polygons: list[Polygon]


def polygon_to_box(polygon: Polygon) -> Box:
    """Return the tight box of a polygon as (x_min, y_min, x_max, y_max)."""
    x_values = [x for x, _ in polygon]
    y_values = [y for _, y in polygon]
    return min(x_values), min(y_values), max(x_values), max(y_values)


def box_center(box: Box) -> Point:
    """Return the center point of a box."""
    x_min, y_min, x_max, y_max = box
    return (x_min + x_max) / 2, (y_min + y_max) / 2


def parse_points(text: str) -> Polygon:
    """Parse CVAT points, for example "1.0,2.0;3.0,4.0"."""
    polygon = []
    for pair in text.split(";"):
        x, y = pair.split(",")
        polygon.append((float(x), float(y)))
    return polygon


def load_dataset(dataset_dir: Path) -> dict[str, AnnotatedImage]:
    """
    Load every annotated image, keyed by "<class folder>/<file name>".
    Images without an annotation entry are left out.
    """
    images = {}
    for annotation_file in sorted(dataset_dir.glob("*/annotations.xml")):
        class_name = annotation_file.parent.name
        for element in ElementTree.parse(annotation_file).getroot().iter("image"):
            file_name = PurePosixPath(element.attrib["name"]).name
            images[f"{class_name}/{file_name}"] = AnnotatedImage(
                class_name=class_name,
                width=int(element.attrib["width"]),
                height=int(element.attrib["height"]),
                polygons=[
                    parse_points(polygon.attrib["points"])
                    for polygon in element.iter("polygon")
                ],
            )
    if not images:
        raise ValueError(f"No annotated images found in {dataset_dir}")
    return images
