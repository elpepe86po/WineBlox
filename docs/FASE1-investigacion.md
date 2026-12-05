# Fase 1 — Investigación técnica: Roblox Windows Player en Linux

Fecha: 2026-12-05  
Entorno: CachyOS/Arch, Hyprland 0.57.2, kernel 7.3.7-2-cachyos, Ryzen 5 3600, RX 5500 XT 4 GB, 16 GB RAM, x86_64  
Objetivo: ejecutar el **verdadero cliente oficial de Windows** (no Android) con la mayor fidelidad posible.

---

## 1. Cómo funciona el cliente de Roblox para Windows

### 1.1 Cadena de arranque (2026)

```
Navegador → roblox-player:1+launchmode:play+…
    → RobloxPlayerInstaller.exe / bootstrapper
        → descarga desde setup.rbxcdn.com (manifest + zips por hash MD5)
        → %LOCALAPPDATA%\Roblox\Versions\version-<guid>\
            RobloxPlayerBeta.exe   (cliente principal, PE64)
            RobloxPlayerBeta.dll   (motor + Hyperion)
            content/, shaders/, ssl/, …
```

| Pieza | Rol |
|---|---|
| API de versión | `clientsettingscdn.roblox.com/v2/client-version/WindowsPlayer` → `clientVersionUpload` (ej. `version-a6be0dc9d0dd480e`, build 0.749.0.7491426) |
| CDN de paquetes | `setup.rbxcdn.com/{version}-RobloxPlayerInstaller.exe` y zips (`RobloxApp.zip`, `shaders.zip`, …) con MD5 en `rbxPkgManifest` |
| Instalador | `RobloxPlayerInstaller.exe` (PE64) — reconoce Wine en logs (`Running under WINE version …`) |
| Cliente | `RobloxPlayerBeta.exe` (~145 MB) + `RobloxPlayerBeta.dll` |
| Motor gráfico | **Direct3D11** por defecto (`GraphicsMode`: Automatic, D3D11, OpenGL, Metal, Vulkan, NoGraphics). **No existe D3D12 en Player.** FFlags: `FFlagDebugGraphicsPreferD3D11` / `PreferVulkan` |
| Anti-tamper | **Hyperion/Byfron**: secciones PE `.byfron` en EXE y DLL (verificado en binario oficial instalado) |
| Login/UI extra | WebView2 (instalador corre `MicrosoftEdgeWebview2Setup.exe`) |

### 1.2 Deployment API (canal oficial)

- Versión: `https://clientsettingscdn.roblox.com/v2/client-version/WindowsPlayer`
- Instalador: `https://setup.rbxcdn.com/{clientVersionUpload}-RobloxPlayerInstaller.exe` (MD5 verificado contra manifest)
- Manifest: `…-rbxPkgManifest` → lista de zips con hash + tamaño
- **No redistribuimos binarios**: solo descarga desde canales oficiales de Roblox.

---

## 2. Compatibilidad con Wine y Proton

### 2.1 Estado real (2026)

| Componente | ¿Funciona bajo Wine? | Fuente |
|---|---|---|
| **Roblox Studio** (Windows) | **Sí**, de forma mantenida | Vinegar, TuxBlox; sin Hyperion en Studio |
| **Roblox Player** (Windows) | **No — bloqueo intencional** | VinegarHQ FAQ; rbx-linux-runtime; experimento propio 2026-12-05 |
| Instalador (`RobloxPlayerInstaller.exe`) | **Sí** (descarga e instala completo) | Experimento propio |
| `RobloxPlayerBeta.exe` | **No** (muere al iniciar Hyperion) | Experimento propio |

### 2.2 Experimento propio (2026-12-05, Wine 11.23 oficial Arch)

Reproducido en `~/.wine-roblox`:

1. Prefijo win64 + Windows 10 + corefonts + vcrun2022 + DXVK 3.2 → OK  
2. Descarga oficial `RobloxPlayerInstaller.exe` (13 821 392 bytes, MD5 `be49d873…`) → OK  
3. Instalación completa: `RobloxPlayerBeta.exe` 145 310 672 bytes + ~350 MB contenido → OK  
4. Lanzamiento → **exit 187**, sin logs de jugador:

```
NtRaiseHardError 0x50000018   → STATUS_FATAL_APP_EXIT
Secciones PE: .byfron en RobloxPlayerBeta.exe y .byfron en RobloxPlayerBeta.dll
Últimos RIP en rango de RobloxPlayerBeta.dll (código Hyperion)
```

El instalador también loguea: `client App (InstallerFailedToLaunchClient) did not signal startup`.

**Conclusión:** el stack de Wine/DXVK/gráficos no es el fallo; Hyperion termina el proceso a propósito antes de crear logs.

### 2.3 Proton

Mismo problema de Hyperion (anti-cheat del binario, no del runtime). Proton no aporta un bypass legítimo. No hay entrada de Proton AppDB que habilite Roblox Player.

### 2.4 Cita de Roblox (política)

- **Bitdancer** (DevForum): *“There is potential to unblock both technologies. For Wine, it depends on making Hyperion compatible.”*
- **Bitdancer**: Hyperion con todas las features *“does not work on Wine”* — features indocumentadas; al habilitarlas se rompió el modo condicional y se bloqueó Wine por abuso en cheats.
- **AtomicOperation (2023):** *“aiming to support Wine again”* — sin fecha ni compromiso.
- VinegarHQ FAQ: sin bypass documentado; intentarlo puede banear la cuenta.

---

## 3. Hyperion — limitaciones

| Aspecto | Detalle |
|---|---|
| Tipo | Anti-tamper/anti-cheat embebido en el binario (sección `.byfron`) |
| Comportamiento bajo Wine | Detecta entorno → `STATUS_FATAL_APP_EXIT` (0x50000018) → exit ~187 |
| ¿Es bug de Wine? | **No.** Es política + tecnología (VinegarHQ, rbx-linux-runtime) |
| Bypass público verificado 2026 | **Ninguno** |
| Riesgo de intentarlo | Ban de cuenta (ToS §9.2: no circunventar medidas de seguridad) |
| Device Trust API (nov 2026) | Dispositivos sin attestation de hardware → nivel de confianza bajo; afecta a runtimes no oficiales |
| ¿Qué tendría que cambiar? | Roblox debería: (a) hacer compatible Hyperion con Wine, o (b) reintroducir checks condicionales, o (c) publicar soporte Linux. **No está en su roadmap público.** |

**Límite duro del proyecto:** no podemos (y no debemos) modificar Hyperion, el binario ni el anti-cheat.

---

## 4. Proyectos comunitarios (actividad 2026)

| Proyecto | Repo | Qué ejecuta | ¿Player Windows? | Estado |
|---|---|---|---|---|
| **Vinegar** | github.com/vinegarhq/vinegar | Studio vía Wine + DXVK | No | Activo (push 2026-12-01) |
| **TuxBlox** | github.com/tuxblox/tuxblox | Studio vía Wine/Proton propio; **Player “in progress”** | **No aún** | Activo; GPL; sin fecha de Player |
| **Sober** | vinegarhq/sober | Runtime Android x86-64 | No (es Android) | Activo, cerrado |
| **Cordial** | luohoa97/cordial | Android nativo (bionic) | No | Activo, GPL |
| **Mocktail** | komaruworld/mocktail | Android + voz | No | Activo, Apache-2.0 |
| **rbx-linux-runtime** | zaz-zy/rbx-linux-runtime | Docs de Player bajo Wine (sin bypass) | Meta sí, realidad no | Dormant (docs excelentes) |
| **Bloxstrap→Corestrap** | selvoxel/corestrap | Bootstrapper Windows .NET | Parcial/bloqueado | Maintenance |
| **Grapejuice / rlw** | — | Player+Studio Wine antiguos | Abandonados 2024 | Muertos |
| **Waydroid** | waydroid | Contenedor Android completo | No | Activo genérico |
| **goop-launcher** | aaf2tbz/goop-launcher | Prefijo Wine+DXVK experimental | Intenta, Hyperion-limitado | Experimental |

### TuxBlox (el más relevante para Player)

- Ejecuta binarios **oficiales sin modificar** (rechaza archivos alterados).
- Wine 11 + fork Proton empaquetado; GTK4/libadwaita; NTSYNC; XWayland para Roblox.
- README: *“Roblox Player support is still in progress”* — **hoy solo Studio**.
- FAQ: *“For Player, account safety will not be guaranteed… anti-cheat may flag your account.”*
- **No podemos depender de él para Player hoy**, pero es el mejor precedente de ingeniería.

### rbx-linux-runtime

- Documenta que Player **no corre** bajo Wine y que es intencional.
- Non-goals: sin bypass, sin spoof de Wine, sin patch de binarios.
- Modelo a seguir para nuestro launcher: entorno listo + telemetría si Roblox cambia.

---

## 5. Vulkan, DXVK, Wayland, Hyprland (GPU propia)

| Capa | Estado en este equipo | Detalle |
|---|---|---|
| Vulkan | **1.4.363** (vulkaninfo) | Cumple piso DXVK 3.x (Vulkan 1.4) |
| GPU | RX 5500 XT (Navi 14) + Mesa RADV | RDNA1 soportado en DXVK 3.x upstream |
| DXVK | 3.2 instalable en prefijo | D3D11→Vulkan; Vinegar usa DXVK 3.2 para Studio |
| Roblox | **D3D11** (no D3D12) | VKD3D-Proton **innecesario** |
| Ruta alterna | `FFlagDebugGraphicsPreferVulkan` | Vulkan nativo del motor (probado vía Sober en Linux) |
| Hyprland | 0.57.2 | `wp_pointer_warp_v1` desde 0.51 → warp de ratón Wine OK |
| Wine Wayland | Default desde Wine 10; XWayland aún más maduro | Recomendación práctica: XWayland para el juego |
| NTSync | **`/dev/ntsync` presente**, kernel 7.3.7 | Wine 11+ lo usa; ayuda frame-pacing, no anti-cheat |

**Veredicto gráfico (si Hyperion no bloqueara):** la pila **sí funcionaría** en este hardware. El obstáculo no es Vulkan/DXVK/Wayland.

---

## 6. Qué es técnicamente posible vs bloqueado

### Posible desde Linux (hoy)

| Tarea | Estado |
|---|---|
| Descarga oficial del Player/Studio por CDN | ✅ Verificado |
| Prefijo Wine + DXVK + vcrun | ✅ Verificado |
| Instalación completa del Player | ✅ Verificado |
| Diagnóstico fino del bloqueo Hyperion | ✅ Verificado |
| Ejecutar **Studio** Windows bajo Wine | ✅ Comunidad (Vinegar/TuxBlox) |
| Integración de escritorio + GUI Hyprland | ✅ GTK4 disponible en el sistema |
| Monitoreo de cambios de política/versión | ✅ API pública de versión |

### Bloqueado (no resoluble desde Linux sin violar restricciones)

| Tarea | Motivo |
|---|---|
| Ejecutar `RobloxPlayerBeta.exe` jugable | Hyperion → `STATUS_FATAL_APP_EXIT` |
| “Aron”/parchear `.byfron` o DLL | Prohibido (restricciones del usuario + ToS) |
| Spoof de entorno para engañar a Hyperion | Circunventar medidas de seguridad |
| Experiencia “100% Windows Player” | Requiere que Roblox haga compatible Hyperion con Wine |

---

## 7. Fuentes principales

- https://vinegarhq.org/Home/rol_faq.html  
- https://github.com/zaz-zy/rbx-linux-runtime/blob/research/foundation/docs/RESEARCH.md  
- https://github.com/tuxblox/tuxblox (README + FAQ)  
- https://tuxblox.net/  
- https://github.com/vinegarhq/vinegar  
- https://devforum.roblox.com/t/323696 (Bitdancer / historia)  
- https://create.roblox.com/docs/reference/engine/enums/GraphicsMode  
- https://github.com/doitsujin/dxvk (requisitos, RDNA1)  
- Experimento local 2026-12-05: `~/.wine-roblox`, logs `/tmp/roblox-beta*.log`  
