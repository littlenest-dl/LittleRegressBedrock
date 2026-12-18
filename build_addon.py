#!/usr/bin/env python3
"""Herramienta CLI para desplegar y empaquetar add-ons de Minecraft Bedrock en Linux."""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AddonConfig:
    """Configuración estática de rutas y nombres del add-on."""

    addon_name: str = "LittleRegress"
    bp_folder_name: str = "LR_behavior_pack"
    rp_folder_name: str = "LR_resource_pack"
    base_mojang_dir: Path = (
        Path.home()
        / ".var"
        / "app"
        / "io.mrarm.mcpelauncher"
        / "data"
        / "mcpelauncher"
        / "games"
        / "com.mojang"
    )

    @property
    def dev_bp_dir(self) -> Path:
        return self.base_mojang_dir / "development_behavior_packs"

    @property
    def dev_rp_dir(self) -> Path:
        return self.base_mojang_dir / "development_resource_packs"

    @property
    def prod_bp_dir(self) -> Path:
        return self.base_mojang_dir / "behavior_packs"

    @property
    def prod_rp_dir(self) -> Path:
        return self.base_mojang_dir / "resource_packs"


def resolve_pack_paths(src_root: Path, config: AddonConfig) -> tuple[Path, Path]:
    """Valida y retorna las rutas absolutas del Behavior Pack y Resource Pack.

    Args:
        src_root: Carpeta raíz que contiene las carpetas del add-on.
        config: Configuración con los nombres esperados de las carpetas.

    Returns:
        Tupla `(bp_path, rp_path)` con rutas existentes.

    Raises:
        FileNotFoundError: Si falta alguna de las dos carpetas.
    """
    bp_path: Path = (src_root / config.bp_folder_name).resolve()
    rp_path: Path = (src_root / config.rp_folder_name).resolve()

    if not bp_path.is_dir():
        raise FileNotFoundError(f"No se encontró el Behavior Pack en: {bp_path}")
    if not rp_path.is_dir():
        raise FileNotFoundError(f"No se encontró el Resource Pack en: {rp_path}")

    return bp_path, rp_path


def copy_pack(source: Path, destination_root: Path, target_folder_name: str) -> None:
    """Reemplaza el contenido de un pack en el directorio destino de com.mojang.

    Args:
        source: Carpeta origen del pack.
        destination_root: Carpeta base destino (ej. development_behavior_packs).
        target_folder_name: Nombre que tendrá la carpeta dentro del destino.
    """
    destination_root.mkdir(parents=True, exist_ok=True)
    target_path: Path = destination_root / target_folder_name

    if target_path.exists():
        shutil.rmtree(target_path)

    shutil.copytree(source, target_path)
    print(f"[OK] Copiado: {source.name} -> {target_path}")


def cmd_debug(src_root: Path, config: AddonConfig) -> None:
    """Copia BP y RP a las carpetas de desarrollo."""
    bp_path, rp_path = resolve_pack_paths(src_root, config)
    copy_pack(bp_path, config.dev_bp_dir, f"{config.addon_name}_BP")
    copy_pack(rp_path, config.dev_rp_dir, f"{config.addon_name}_RP")


def cmd_build(src_root: Path, config: AddonConfig) -> None:
    """Copia BP y RP a las carpetas finales de instalación."""
    bp_path, rp_path = resolve_pack_paths(src_root, config)
    copy_pack(bp_path, config.prod_bp_dir, f"{config.addon_name}_BP")
    copy_pack(rp_path, config.prod_rp_dir, f"{config.addon_name}_RP")


def _add_folder_to_zip(zf: zipfile.ZipFile, folder: Path, arc_prefix: str) -> None:
    """Agrega recursivamente los archivos de una carpeta al archivo ZIP."""
    for file_path in folder.rglob("*"):
        if file_path.is_file():
            relative_path: Path = file_path.relative_to(folder)
            arcname: str = str(Path(arc_prefix) / relative_path)
            zf.write(file_path, arcname=arcname)


def cmd_release(src_root: Path, config: AddonConfig) -> None:
    """Genera un archivo .mcaddon empaquetando BP y RP en la carpeta raíz."""
    bp_path, rp_path = resolve_pack_paths(src_root, config)
    output_file: Path = src_root.resolve() / f"{config.addon_name}.mcaddon"

    with zipfile.ZipFile(output_file, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        _add_folder_to_zip(zf, bp_path, f"{config.addon_name}_BP")
        _add_folder_to_zip(zf, rp_path, f"{config.addon_name}_RP")

    print(f"[OK] Paquete generado: {output_file}")


def build_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos CLI."""
    parser = argparse.ArgumentParser(
        description="Compila/despliega un add-on de Minecraft Bedrock en Linux."
    )
    parser.add_argument(
        "command",
        choices=("debug", "build", "release"),
        help="Acción a ejecutar.",
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=Path.cwd(),
        help="Carpeta raíz del proyecto (por defecto: directorio actual).",
    )
    return parser


def main() -> int:
    """Punto de entrada principal."""
    parser: argparse.ArgumentParser = build_parser()
    args: argparse.Namespace = parser.parse_args()
    config = AddonConfig()

    try:
        if args.command == "debug":
            cmd_debug(args.src, config)
        elif args.command == "build":
            cmd_build(args.src, config)
        elif args.command == "release":
            cmd_release(args.src, config)
    except FileNotFoundError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
