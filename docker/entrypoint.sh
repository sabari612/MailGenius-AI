#!/bin/bash
set -e

MODE="${1:-streamlit}"

if [ "$MODE" = "api" ]; then
    exec uvicorn backend.main:app --host 0.0.0.0 --port 8000
elif [ "$MODE" = "all" ]; then
    uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
    exec streamlit run app.py --server.port 8501 --server.address 0.0.0.0
else
    exec streamlit run app.py --server.port 8501 --server.address 0.0.0.0
fi
