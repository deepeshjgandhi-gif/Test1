#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ ! -f "${ROOT_DIR}/docker-compose.yml" ]]; then
  echo "ERROR: docker-compose.yml not found in ${ROOT_DIR}" >&2
  exit 1
fi

cd "${ROOT_DIR}"
docker compose -f docker-compose.yml up -d qdrant api

echo "Started qdrant + api from: ${ROOT_DIR}"
echo "Open API docs at: http://localhost:8010/docs"
