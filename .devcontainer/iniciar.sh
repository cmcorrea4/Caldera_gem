#!/usr/bin/env bash
# Se ejecuta cada vez que el Codespace arranca: levanta Ollama y el servidor de la caldera.
cd "$(dirname "$0")/.."
mkdir -p .logs

if command -v ollama >/dev/null 2>&1 && ! pgrep -x ollama >/dev/null; then
  OLLAMA_HOST=127.0.0.1:11434 OLLAMA_KEEP_ALIVE=15m setsid nohup ollama serve > .logs/ollama.log 2>&1 < /dev/null &
fi

pkill -f "python3 servidor.py" 2>/dev/null || true
setsid nohup python3 servidor.py > .logs/servidor.log 2>&1 < /dev/null &

sleep 2
echo "Caldera B-201 lista en el puerto 8000 (pestaña PUERTOS)."
echo "Registros: .logs/servidor.log y .logs/ollama.log"
