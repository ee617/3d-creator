from pathlib import Path
import subprocess
import sys
import zipfile


def test_cli_generates_pack(tmp_path: Path) -> None:
    out = tmp_path / "pack"
    cmd = [sys.executable, "src/roblox_asset_ai.py", "--theme", "cyber", "--seed", "11", "--output", str(out)]
    subprocess.run(cmd, check=True)

    zip_files = list(out.glob("roblox_enemy_pack_cyber_11.zip"))
    assert zip_files, "No se generó el ZIP"

    with zipfile.ZipFile(zip_files[0]) as zf:
        names = set(zf.namelist())
    assert {"enemy.obj", "weapon.obj", "import_roblox.lua", "package.json"}.issubset(names)
