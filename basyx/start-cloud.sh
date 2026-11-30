#!/bin/sh
set -eu

: "${BASYX_API_KEY:?BASYX_API_KEY is required}"
: "${MONGODB_URI:?MONGODB_URI is required}"

export XDG_CONFIG_HOME=/tmp/caddy-config
export XDG_DATA_HOME=/tmp/caddy-data
mkdir -p "$XDG_CONFIG_HOME" "$XDG_DATA_HOME"

cd /application

java -jar basyxExecutable.jar --server.port=8082 --server.address=127.0.0.1 &
JAVA_PID=$!

caddy run --config /application/Caddyfile --adapter caddyfile &
CADDY_PID=$!

trap 'kill "$JAVA_PID" "$CADDY_PID" 2>/dev/null || true' EXIT
trap 'exit 0' TERM INT

while kill -0 "$JAVA_PID" 2>/dev/null &&
      kill -0 "$CADDY_PID" 2>/dev/null; do
    sleep 2
done

exit 1
