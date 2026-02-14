#!/usr/bin/env python3
"""Generador procedural de assets 3D para Roblox (enemigo + arma)."""

from __future__ import annotations

import argparse
import json
import random
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

Vec3 = Tuple[float, float, float]


@dataclass
class Mesh:
    name: str
    vertices: List[Vec3]
    faces: List[Tuple[int, int, int]]

    def translated(self, dx: float, dy: float, dz: float) -> "Mesh":
        verts = [(x + dx, y + dy, z + dz) for x, y, z in self.vertices]
        return Mesh(name=self.name, vertices=verts, faces=self.faces[:])


def box(width: float, height: float, depth: float, name: str) -> Mesh:
    """Crea un cubo centrado en el origen y triangulado."""
    hw, hh, hd = width / 2, height / 2, depth / 2
    vertices = [
        (-hw, -hh, -hd),
        (hw, -hh, -hd),
        (hw, hh, -hd),
        (-hw, hh, -hd),
        (-hw, -hh, hd),
        (hw, -hh, hd),
        (hw, hh, hd),
        (-hw, hh, hd),
    ]
    faces = [
        (1, 2, 3),
        (1, 3, 4),
        (5, 6, 7),
        (5, 7, 8),
        (1, 5, 8),
        (1, 8, 4),
        (2, 6, 7),
        (2, 7, 3),
        (4, 3, 7),
        (4, 7, 8),
        (1, 2, 6),
        (1, 6, 5),
    ]
    return Mesh(name=name, vertices=vertices, faces=faces)


def merge_meshes(name: str, meshes: Sequence[Mesh]) -> Mesh:
    vertices: List[Vec3] = []
    faces: List[Tuple[int, int, int]] = []
    offset = 0
    for mesh in meshes:
        vertices.extend(mesh.vertices)
        faces.extend((a + offset, b + offset, c + offset) for a, b, c in mesh.faces)
        offset += len(mesh.vertices)
    return Mesh(name=name, vertices=vertices, faces=faces)


def write_obj(mesh: Mesh, output_file: Path) -> None:
    with output_file.open("w", encoding="utf-8") as f:
        f.write(f"o {mesh.name}\n")
        for x, y, z in mesh.vertices:
            f.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
        for a, b, c in mesh.faces:
            f.write(f"f {a} {b} {c}\n")


def build_enemy(rng: random.Random, theme: str) -> Mesh:
    body_width = rng.uniform(1.0, 1.4)
    body_height = rng.uniform(1.3, 1.8)
    body_depth = rng.uniform(0.6, 1.0)
    head_size = rng.uniform(0.5, 0.8)
    leg_height = rng.uniform(0.8, 1.2)

    body = box(body_width, body_height, body_depth, "body").translated(0, leg_height + body_height / 2, 0)
    head = box(head_size, head_size, head_size, "head").translated(0, leg_height + body_height + head_size / 2, 0)

    leg_gap = body_width * 0.22
    leg_w = body_width * 0.28
    leg_d = body_depth * 0.45
    leg_l = box(leg_w, leg_height, leg_d, "leg_l").translated(-leg_gap, leg_height / 2, 0)
    leg_r = box(leg_w, leg_height, leg_d, "leg_r").translated(leg_gap, leg_height / 2, 0)

    arm_h = body_height * 0.65
    arm_w = body_width * 0.22
    arm_d = body_depth * 0.35
    arm_y = leg_height + body_height * 0.64
    arm_l = box(arm_w, arm_h, arm_d, "arm_l").translated(-body_width * 0.66, arm_y, 0)
    arm_r = box(arm_w, arm_h, arm_d, "arm_r").translated(body_width * 0.66, arm_y, 0)

    enemy = merge_meshes("enemy_" + theme, [body, head, leg_l, leg_r, arm_l, arm_r])
    return enemy


def build_weapon(rng: random.Random, theme: str) -> Mesh:
    if theme in {"futuro", "cyber", "sci-fi"}:
        handle = box(0.16, 0.9, 0.16, "handle").translated(0, 0.45, 0)
        core = box(0.28, 0.9, 0.2, "energy_core").translated(0, 1.2, 0)
        blade_tip = box(0.1, 0.55, 0.1, "tip").translated(0, 1.9, 0)
        return merge_meshes("weapon_blade_" + theme, [handle, core, blade_tip])

    blade_len = rng.uniform(1.1, 1.5)
    handle_len = rng.uniform(0.55, 0.8)
    cross_w = rng.uniform(0.45, 0.7)
    handle = box(0.16, handle_len, 0.16, "handle").translated(0, handle_len / 2, 0)
    cross = box(cross_w, 0.12, 0.2, "crossguard").translated(0, handle_len + 0.06, 0)
    blade = box(0.24, blade_len, 0.11, "blade").translated(0, handle_len + blade_len / 2 + 0.1, 0)
    return merge_meshes("weapon_sword_" + theme, [handle, cross, blade])


def create_roblox_lua(enemy_name: str, weapon_name: str) -> str:
    return f'''-- Script de ayuda para Roblox Studio\n-- 1) Importa enemy.obj y weapon.obj como MeshPart.\n-- 2) Renombra las piezas importadas para coincidir con los nombres.\n\nlocal enemy = workspace:FindFirstChild("{enemy_name}")\nlocal weapon = workspace:FindFirstChild("{weapon_name}")\n\nif enemy and weapon then\n    weapon.Parent = enemy\n    weapon.CFrame = enemy.CFrame * CFrame.new(0.8, 1.5, 0)\n    local weld = Instance.new("WeldConstraint")\n    weld.Part0 = enemy\n    weld.Part1 = weapon\n    weld.Parent = enemy\nend\n'''


def write_package(out_dir: Path, theme: str, seed: int, enemy: Mesh, weapon: Mesh) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)

    enemy_file = out_dir / "enemy.obj"
    weapon_file = out_dir / "weapon.obj"
    lua_file = out_dir / "import_roblox.lua"
    meta_file = out_dir / "package.json"

    write_obj(enemy, enemy_file)
    write_obj(weapon, weapon_file)

    lua_file.write_text(create_roblox_lua(enemy.name, weapon.name), encoding="utf-8")

    meta_file.write_text(
        json.dumps(
            {
                "tool": "roblox-asset-ai",
                "theme": theme,
                "seed": seed,
                "files": [enemy_file.name, weapon_file.name, lua_file.name],
                "units": "studs (aprox)",
                "import": "Roblox Studio > Asset Manager > Bulk Import",
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    zip_path = out_dir / f"roblox_enemy_pack_{theme}_{seed}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file in (enemy_file, weapon_file, lua_file, meta_file):
            zf.write(file, arcname=file.name)
    return zip_path


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="IA generativa simple para assets 3D de Roblox")
    parser.add_argument("--theme", default="fantasy", help="Tema del enemigo/arma (fantasy, cyber, sci-fi)")
    parser.add_argument("--seed", type=int, default=42, help="Semilla para repetir resultado")
    parser.add_argument("--output", type=Path, default=Path("dist/pack"), help="Directorio de salida")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    rng = random.Random(args.seed)
    enemy = build_enemy(rng, args.theme)
    weapon = build_weapon(rng, args.theme)
    zip_path = write_package(args.output, args.theme, args.seed, enemy, weapon)
    print(f"✅ Pack generado: {zip_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
