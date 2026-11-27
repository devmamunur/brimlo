#!/bin/bash
# Brimlo Radar daily update. Run by the Claude scheduled task "radar-daily-update" (macOS blocks launchd/cron from ~/Documents).
# Runs at most once a day: daily_update skips itself when it already ran today.
# Log: tools/research/data/daily.log
cd "$(dirname "$0")/.." || exit 1
NODE_BIN="$HOME/Library/Application Support/Herd/config/nvm/versions/node/v24.14.1/bin"
[ -d "$NODE_BIN" ] && export PATH="$NODE_BIN:$PATH"
export PATH="$PATH:/usr/local/bin:/opt/homebrew/bin"
{
  echo "=== $(date '+%Y-%m-%d %H:%M:%S %Z')"
  node_modules/.bin/tsx packages/cli/src/index.ts daily_update --trigger cli 2>&1 | grep -v ExperimentalWarning | grep -v trace-warnings
} 2>&1 | tee -a data/daily.log
