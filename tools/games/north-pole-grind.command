#!/bin/bash
# Starts North Pole Grind (itch.io, Unity, free) in the CrossOver "Steam" bottle (DXMT).
# Game folder: Steam bottle > drive_c\Games\NorthPoleGrind . Forces DirectX 11 (Unity can pick DX12, which is risky in CrossOver).
CX="$HOME/Applications/CrossOver.app/Contents/SharedSupport/CrossOver/bin"
GAME='C:\Games\NorthPoleGrind\NorthPoleGrind.exe'
running() { ps -axo command= | grep -v grep | grep -q 'NorthPoleGrind.exe'; }
if running; then echo "The game is already open."; exit 0; fi
cd "$HOME/Library/Application Support/CrossOver/Bottles/Steam/drive_c/Games/NorthPoleGrind" || exit 1
nohup "$CX/wine" --bottle Steam --cx-app "$GAME" -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720 >/tmp/npg.log 2>&1 &
sleep 15
if running; then echo "The game is open. Have fun!"; else echo "The game did not start. Tell Claude."; exit 1; fi
