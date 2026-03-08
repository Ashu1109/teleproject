#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."
streamlit run src/calldesk/dashboard/app.py
