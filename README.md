# Roblox Asset AI (enemigo + arma 3D)

Este proyecto crea un **pack descargable** con:
- `enemy.obj` (enemigo low-poly)
- `weapon.obj` (arma low-poly)
- `import_roblox.lua` (script de ayuda para unir arma al enemigo)
- `package.json` (metadatos)

## Uso rápido

```bash
python3 src/roblox_asset_ai.py --theme fantasy --seed 7 --output dist/mi_pack
```

Al final tendrás un ZIP listo para usar en Roblox Studio.

## Importar en Roblox

1. Abre Roblox Studio.
2. Ve a **Asset Manager** > **Bulk Import**.
3. Importa `enemy.obj` y `weapon.obj`.
4. Inserta ambos como `MeshPart` en `Workspace`.
5. Ejecuta `import_roblox.lua` en un Script para parentar el arma y crear el weld.

## Temas

- `fantasy` (espada clásica)
- `cyber` o `sci-fi` (arma tipo energía)

## Nota

Es una IA procedural ligera (variación por semilla), pensada para prototipos rápidos de enemigos en proyectos Roblox.
