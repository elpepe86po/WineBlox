#!/usr/bin/env bash
# Instalación de usuario (sin root): alias + menú de aplicaciones.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/src"

# 1) Lanzador CLI en ~/.local/bin
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/robloxlinux" <<EOF
#!/usr/bin/env bash
export PYTHONPATH="${SRC}\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 -m robloxlinux "\$@"
EOF
chmod +x "$HOME/.local/bin/robloxlinux"

# 2) Menú de aplicaciones (usuario)
APPDIR="$HOME/.local/share/applications"
mkdir -p "$APPDIR"
sed "s|\\\$HOME/Desarrollo/RobloxLinux|${ROOT}|g" "$ROOT/packaging/robloxlinux.desktop" \
  > "$APPDIR/robloxlinux.desktop"
# Desktop entry needs absolute path without shell vars — rewrite properly
cat > "$APPDIR/robloxlinux.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=RobloxLinux
Comment=Roblox Player oficial (Windows) bajo Wine — diagnóstico e instalación
Exec=env PYTHONPATH=${SRC} python3 -m robloxlinux gui
Icon=applications-games
Terminal=false
Categories=Game;
Keywords=roblox;wine;player;
EOF
update-desktop-database "$APPDIR" 2>/dev/null || true

echo "Instalado:"
echo "  CLI : $HOME/.local/bin/robloxlinux"
echo "  GUI : $APPDIR/robloxlinux.desktop"
echo "Prueba: robloxlinux doctor"
