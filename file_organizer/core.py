from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

EXTENSION_CATEGORIES: dict[str, list[str]] = {
    "Imágenes": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".heic", ".tiff", ".ico"],
    "Documentos": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".odt", ".ods", ".csv", ".rtf"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "Comprimidos": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Código": [".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".json", ".xml", ".sh", ".go", ".rb", ".php"],
    "Ejecutables": [".exe", ".msi", ".dmg", ".apk", ".deb", ".app"],
}
OTHER_CATEGORY = "Otros"

_EXT_TO_CATEGORY = {ext: cat for cat, exts in EXTENSION_CATEGORIES.items() for ext in exts}


def category_for_extension(suffix: str) -> str:
    return _EXT_TO_CATEGORY.get(suffix.lower(), OTHER_CATEGORY)


@dataclass
class SizeThresholds:
    small_max_mb: float = 10
    medium_max_mb: float = 100

    def category_for_size(self, size_bytes: int) -> str:
        mb = size_bytes / (1024 * 1024)
        if mb <= self.small_max_mb:
            return "Pequeños"
        if mb <= self.medium_max_mb:
            return "Medianos"
        return "Grandes"


@dataclass
class OrganizeResult:
    moved: list[tuple[Path, Path]] = field(default_factory=list)
    skipped: list[tuple[Path, str]] = field(default_factory=list)
    errors: list[tuple[Path, str]] = field(default_factory=list)


def plan_destination(path: Path, by_type: bool, by_size: bool, thresholds: SizeThresholds) -> Path | None:
    parts = []
    if by_type:
        parts.append(category_for_extension(path.suffix))
    if by_size:
        try:
            size = path.stat().st_size
        except OSError:
            return None
        parts.append(thresholds.category_for_size(size))
    if not parts:
        return None
    return Path(*parts)


def _unique_destination(dest_dir: Path, name: str) -> Path:
    candidate = dest_dir / name
    if not candidate.exists():
        return candidate
    stem, suffix = Path(name).stem, Path(name).suffix
    i = 1
    while True:
        candidate = dest_dir / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def organize_folder(
    folder: Path,
    by_type: bool = True,
    by_size: bool = True,
    thresholds: SizeThresholds | None = None,
    dry_run: bool = False,
    log: Callable[[str], None] = lambda msg: None,
) -> OrganizeResult:
    thresholds = thresholds or SizeThresholds()
    result = OrganizeResult()

    entries = [p for p in sorted(folder.iterdir()) if p.is_file() and not p.name.startswith(".")]

    for path in entries:
        rel = plan_destination(path, by_type, by_size, thresholds)
        if rel is None:
            result.skipped.append((path, "sin categoría"))
            continue

        dest_dir = folder / rel
        dest_path = _unique_destination(dest_dir, path.name)

        if dry_run:
            result.moved.append((path, dest_path))
            log(f"[simulación] {path.name} -> {rel}/{dest_path.name}")
            continue

        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(dest_path))
            result.moved.append((path, dest_path))
            log(f"{path.name} -> {rel}/{dest_path.name}")
        except OSError as exc:
            result.errors.append((path, str(exc)))
            log(f"ERROR moviendo {path.name}: {exc}")

    return result
