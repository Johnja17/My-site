from pathlib import Path

import pytest

from file_organizer.core import SizeThresholds, category_for_extension, organize_folder


def test_category_for_extension_known_and_unknown():
    assert category_for_extension(".jpg") == "Imágenes"
    assert category_for_extension(".PDF") == "Documentos"
    assert category_for_extension(".xyz") == "Otros"


def test_category_for_size():
    thresholds = SizeThresholds(small_max_mb=1, medium_max_mb=10)
    assert thresholds.category_for_size(500_000) == "Pequeños"
    assert thresholds.category_for_size(5 * 1024 * 1024) == "Medianos"
    assert thresholds.category_for_size(20 * 1024 * 1024) == "Grandes"


def _make_file(folder: Path, name: str, size_bytes: int = 10) -> Path:
    p = folder / name
    p.write_bytes(b"0" * size_bytes)
    return p


def test_organize_by_type(tmp_path: Path):
    _make_file(tmp_path, "photo.jpg")
    _make_file(tmp_path, "notes.txt")

    result = organize_folder(tmp_path, by_type=True, by_size=False)

    assert (tmp_path / "Imágenes" / "photo.jpg").exists()
    assert (tmp_path / "Documentos" / "notes.txt").exists()
    assert len(result.moved) == 2
    assert not result.errors


def test_organize_by_type_and_size(tmp_path: Path):
    _make_file(tmp_path, "big.mp4", size_bytes=2 * 1024 * 1024)

    thresholds = SizeThresholds(small_max_mb=1, medium_max_mb=5)
    organize_folder(tmp_path, by_type=True, by_size=True, thresholds=thresholds)

    assert (tmp_path / "Videos" / "Medianos" / "big.mp4").exists()


def test_dry_run_does_not_move_files(tmp_path: Path):
    _make_file(tmp_path, "photo.png")

    result = organize_folder(tmp_path, by_type=True, by_size=False, dry_run=True)

    assert (tmp_path / "photo.png").exists()
    assert not (tmp_path / "Imágenes").exists()
    assert len(result.moved) == 1


def test_name_collision_gets_unique_name(tmp_path: Path):
    (tmp_path / "Imágenes").mkdir()
    _make_file(tmp_path / "Imágenes", "photo.jpg")
    _make_file(tmp_path, "photo.jpg")

    organize_folder(tmp_path, by_type=True, by_size=False)

    assert (tmp_path / "Imágenes" / "photo.jpg").exists()
    assert (tmp_path / "Imágenes" / "photo (1).jpg").exists()


def test_hidden_files_are_ignored(tmp_path: Path):
    _make_file(tmp_path, ".hidden")

    result = organize_folder(tmp_path, by_type=True, by_size=False)

    assert (tmp_path / ".hidden").exists()
    assert not result.moved
