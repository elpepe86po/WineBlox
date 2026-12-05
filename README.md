# RobloxLinux / WineBlox

**Español** | [English](README.en.md) | [Русский](README.ru.md)

**Ejecutar el cliente oficial de Roblox Player para Windows en Linux (Wine), sin versión Android, sin modificar binarios y sin evadir Hyperion.**

> **Estado (2026-12):** la instalación oficial funciona; el **lanzamiento del Player está bloqueado por Hyperion** (`STATUS_FATAL_APP_EXIT`). Este proyecto documenta ese muro con precisión y queda listo si Roblox cambia de política.  
> **Studio** (Windows) sí puede correr hoy con [Vinegar](https://github.com/vinegarhq/vinegar) o [TuxBlox](https://github.com/tuxblox/tuxblox).

## Características

- Instalador **solo desde CDNs oficiales** de Roblox (`setup.rbxcdn.com`)
- Prefijo Wine aislado (sin root)
- Detección de dependencias (Wine, Vulkan, NTSync, Wayland/Hyprland)
- Diagnóstico honesto del bloqueo **Hyperion** (lectura PE de sección `.byfron`)
- CLI + **GUI GTK4/libadwaita** (compatible Hyprland)
- Tests unitarios sin red

## Estructura

```
RobloxLinux/
├── docs/
│   ├── FASE1-investigacion.md
│   └── FASE2-evaluacion.md
├── src/robloxlinux/
├── packaging/
├── scripts/
├── tests/
├── README.md          # español
├── README.en.md       # English
├── README.ru.md       # Русский
├── LICENSE
└── .gitignore
```

## Requisitos

- x86_64, GPU con Vulkan (AMD/RADV recomendado)
- `wine` en el PATH
- Opcional: `winetricks` (fonts, vcrun2022, DXVK)
- Hyprland/Wayland o X11

## Instalación (usuario, sin root)

```bash
git clone <repo>
cd RobloxLinux   # o el nombre del clon
./scripts/install-user.sh
robloxlinux doctor
```

## Uso

```bash
robloxlinux doctor     # dependencias
robloxlinux install    # prefijo + instalador oficial
robloxlinux launch     # lanzar y diagnosticar
robloxlinux status     # estado PE / .byfron
robloxlinux recheck    # versión oficial vs instalada
robloxlinux gui        # interfaz gráfica
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Documentación

| Documento | Contenido |
|---|---|
| [FASE1-investigacion.md](docs/FASE1-investigacion.md) | Cliente Windows, Wine, Hyperion, proyectos, gráficos |
| [FASE2-evaluacion.md](docs/FASE2-evaluacion.md) | Qué funciona, qué no, riesgos, desbloqueo |

## Restricciones

- No se desactiva, evita ni parchea Hyperion
- No se modifican binarios de Roblox
- Solo CDNs oficiales de Roblox
- No se exponen cookies ni credenciales
- No se modifica la configuración de Hyprland

## Obstáculo (respuesta corta)

**Hyperion** dentro de `RobloxPlayerBeta` detecta Wine y aborta el proceso.  
Para que funcione, **Roblox tendría que hacer compatible Hyperion con Wine**. No existe bypass documentado (2026); no se implementa ninguno.

## Licencia

MIT — ver [LICENSE](LICENSE).  
Roblox es marca de Roblox Corporation; este proyecto no está afiliado a Roblox.
