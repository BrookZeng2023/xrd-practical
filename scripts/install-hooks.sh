#!/bin/sh
# Point this clone at the tracked hooks. Run once per clone (idempotent).
cd "$(dirname "$0")/.." && git config core.hooksPath .githooks && echo "core.hooksPath=.githooks"
