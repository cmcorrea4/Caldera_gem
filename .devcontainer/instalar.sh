#!/usr/bin/env bash
# Se ejecuta una sola vez, al crear el Codespace: instala Ollama y descarga el modelo.
set -e
MODELO="${MODELO_OLLAMA:-gemma3:4b}"

echo "==> Instalando dependencias"
sudo apt-get update -y && sudo apt-get install -y zstd curl

if ! command -v ollama >/dev/null 2>&1; then
  echo "==> Instalando Ollama"
  curl -fsSL https://ollama.com/install.sh | sh
fi

echo "==> Descargando el modelo $MODELO (puede tardar unos minutos)"
mkdir -p .logs
OLLAMA_HOST=127.0.0.1:11434 nohup ollama serve > .logs/ollama-instalacion.log 2>&1 &
PID=$!
for i in $(seq 1 30); do curl -s http://127.0.0.1:11434/api/tags >/dev/null && break; sleep 1; done
ollama pull "$MODELO" || echo "AVISO: no se pudo descargar $MODELO; hazlo luego con: ollama pull $MODELO"
kill $PID 2>/dev/null || true
echo "==> Instalación terminada"
