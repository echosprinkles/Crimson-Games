#!/bin/zsh
#flask App on Port 5020
cd "$(dirname "$0")"
PORT=5020
PIDS=$(lsof -tiTCP:$PORT -sTCP:LISTEN)
if [ -n "$PIDS" ]; then
    echo "Stopping old server on port $PORT (pid $PIDS)"
    kill $PIDS; sleep 1
fi
source .venv/bin/activate
exec flask run --port $PORT