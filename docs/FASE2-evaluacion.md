# Fase 2 — Informe de evaluación

Fecha: 2026-12-05  
Prioridad del usuario: **verdadero Roblox Player de PC**, no Android.

---

## 1. Soluciones existentes

| # | Solución | Ejecuta Player Windows | Ejecuta algo Roblox | Calidad para el objetivo |
|---|---|---|---|---|
| 1 | **Wine + instalador oficial** (este proyecto) | Instala sí / lanza **no** | Player binario presente, Hyperion lo mata | Única vía “Player PC” sin Android; **bloqueada por Hyperion** |
| 2 | **TuxBlox** | No (Roadmap) | Studio Windows ✅ | Mejor ingeniería Wine; Player aún no |
| 3 | **Vinegar** | No | Studio Windows ✅ | Estable para Studio |
| 4 | **Sober / Cordial / Mocktail / Nightcap** | No | **Cliente Android** | Juego sí, **no es PC Windows** — fuera de prioridad |
| 5 | **Waydroid** | No | Android en contenedor | Fuera de prioridad |
| 6 | **VM Windows (+GPU passthrough)** | **Sí** (Windows real) | Player oficial real | Cumple “Player PC”; coste alto; Roblox desaconseja VMs |
| 7 | **Doble arranque Windows** | **Sí** | Player oficial real | Cumple 100%; ya hay partición Windows en el disco |
| 8 | Parchear Hyperion / exploits | — | — | **Prohibido** en este proyecto |

---

## 2. Qué funciona actualmente (verificado)

1. **Canal oficial de descarga** — instalador y paquetes con hash.  
2. **Instalación del Player bajo Wine** — completa, sin modificar binarios.  
3. **Stack gráfico del equipo** — Vulkan 1.4, RADV, DXVK 3.2, `/dev/ntsync`, Hyprland 0.57.  
4. **Studio Windows bajo Wine** — vía proyectos activos (no implementado aún en este repo).  
5. **Diagnóstico del bloqueo** — firma exacta: `.byfron` + `0x50000018` + exit 187.

## 3. Qué NO funciona

1. **`RobloxPlayerBeta.exe` no llega a crear logs ni ventana** bajo Wine 11.23.  
2. **No existe bypass documentado** (2026) de Hyperion para Wine/Proton.  
3. **TuxBlox aún no publica Player.**  
4. Ningún launcher open-source ejecuta hoy el Player Windows en Linux.

---

## 4. Componentes a desarrollar

Módulo | Responsabilidad | Estado en Fase 3
---|---|---
`deps` | Detectar wine, winetricks, Vulkan, GPU, ntsync, Wayland, espacio | ✅
`deploy` | Obtener versión + instalador solo desde CDNs oficiales + verificación MD5 | ✅
`prefix` | Crear/gestionar prefijo Wine aislado (win64, win10, DXVK) | ✅
`hyperion` | Detectar firma de bloqueo en logs/PE sin tocar el binario | ✅
`launch` | Lanzar Player con URI, capturar logs, clasificar fallo | ✅
`cli` | Comando `robloxlinux` (status, install, launch, doctor) | ✅
`gui` | GTK4/libadwaita compatible Hyprland | ✅
`packaging` | `.desktop` en `~/.local/share/applications` (sin root) | ✅
monitor | Revisar API de versión / cambiar de política | ✅ (básico)
Studio | Modo Studio (ruta Wine probada por comunidad) | Parcial (detección + docs; sin bootstrap completo)

**No desarrollar:** bypasses, patches de binarios, spoof de Wine, APKs, creds.

---

## 5. Limitaciones que NO podemos resolver desde Linux

| Límite | Responsable | Condición de desbloqueo |
|---|---|---|
| Hyperion mata Player bajo Wine | Roblox Corporation | Compatible Hyperion↔Wine, o checks condicionales, o soporte Linux |
| Device Trust sin attestation HW | Roblox / hardware | Certificación del runtime (casi imposible no oficial) |
| ToS §9.2 (nov 2026) | Legal Roblox | No intentar circunventar |
| Riesgo de ban si algún día corre | Roblox | Decisión del usuario + cambio de política |

**¿Qué tendría que cambiar para que sea posible?**

1. **Corto plazo (sin Roblox):** nada legítimo desbloquea Player hoy.  
2. **Medio plazo:** TuxBlox/u otro publica Player “legítimamente, sin modificar el cliente” → deberíamos integrar/adaptar.  
3. **Largo plazo (Roblox):** declaración tipo “aiming to support Wine again” + Hyperion compatible → nuestro launcher está diseñado para ese día (descarga oficial + prefix + launch).  
4. **Alternativa real ya disponible:** Windows real (doble arranque o VM) = Player PC 100%.

---

## 6. Riesgos

| Riesgo | Nivel | Notas |
|---|---|---|
| Ban de cuenta por correr cliente no soportado | Medio–Alto si Player llegara a correr | Hoy el riesgo es bajo porque **no llega a ejecutarse** |
| Circunventar Hyperion | **Prohibido** | Excluir del proyecto |
| Instalar binarios de fuentes dudosas | Excluido | Solo `setup.rbxcdn.com` / `clientsettingscdn.roblox.com` |
| Estabilidad de prefix Wine | Bajo | Aislado en `~/.local/share/robloxlinux` o `~/.wine-roblox` |
| Modificar Hyprland | Excluido | Solo `.desktop` de usuario |
| Paquetes de sistema | **Requieren autorización** | El diseño actual usa solo wine del sistema ya instalado |

---

## 7. Conclusión de Fase 2

- **Existe una vía técnica legítima de ingeniería** (prefix + CDN oficial + launch + diagnóstico + GUI).  
- **Existe un muro de producto** (Hyperion) que no se elimina desde Linux sin violar restricciones.  
- **El proyecto no se abandona:** se entrega como plataforma lista para Player cuando la política cambie, con Studio como camino Wine ya viable, y con diagnóstico honesto del bloqueo.

**Respuesta directa al obstáculo:**  
El obstáculo es **Hyperion (Byfron) dentro de `RobloxPlayerBeta`**, que aborta el proceso con `STATUS_FATAL_APP_EXIT` al detectar Wine. Para hacerlo posible, **Roblox tendría que hacer Hyperion compatible con Wine** (o publicar soporte). Nada en el ecosistema open-source actual lo ha logrado en 2026 sin parchear el anti-cheat (prohibido aquí).
