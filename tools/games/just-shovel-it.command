#!/bin/bash
# Starts JUST SHOVEL IT! (full game) in CrossOver without Steam's Play button.
# Why: from Steam it closes after ~5 s (24 Dec 2026); started directly it works (DXMT, DirectX 11).
CX="$HOME/Applications/CrossOver.app/Contents/SharedSupport/CrossOver/bin"
GAME='C:\Program Files (x86)\Steam\steamapps\common\JUST SHOVEL IT!\Project_Snow\Binaries\Win64\Project_Snow-Win64-Shipping.exe'
running() { ps -axo command= | grep -v grep | grep -q '^C:.*Project_Snow-Win64-Shipping.exe'; }
if running; then echo "The game is already open."; exit 0; fi
if ! ps -axo command= | grep -q '^C:.*steam\.exe'; then
  echo "Opening Steam first (20 seconds)..."
  "$CX/cxstart" --bottle Steam 'C:\Program Files (x86)\Steam\steam.exe' >/dev/null 2>&1 &
  sleep 20
fi
SteamAppId=5128700 SteamGameId=5128700 nohup "$CX/wine" --bottle Steam --cx-app "$GAME" Project_Snow -d3d11 >/dev/null 2>&1 &
sleep 12
if running; then echo "The game is open. Have fun!"; else echo "The game did not start. Tell Claude."; exit 1; fi
