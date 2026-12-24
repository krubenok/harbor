#!/usr/bin/env bash
# Run from the parent of the three checkouts, using an authenticated private profile.
set -euo pipefail
umask 077
dir=harbor/induction/sep3676
case ${1:-original} in
  original|rows|constants|reuse|pdf) ;;
  *) echo "usage: $0 [original|rows|constants|reuse|pdf]" >&2; exit 2 ;;
esac
logs=$(mktemp -d)
echo "Private logs in $logs" >&2
opencode/script/sep3676/copilot.sh check >&2
index=0
tasks=(sales-accounting excel-market-research excel-data-transformation)
profile=${1:-original}
if [[ $profile == pdf ]]; then
  tasks=(course-schedule reimbursement-form-filler university-course-selection)
  profile=reuse
fi
for task in "${tasks[@]}"; do
  for model in claude-haiku-5.5 gpt-6.1-terra; do
    arms=(legacy typed guided)
    if (( index % 2 )); then arms=(guided typed legacy); fi
    if [[ $profile == rows ]]; then
      arms=(typed rows)
      if (( index % 2 )); then arms=(rows typed); fi
    fi
    if [[ $profile == constants ]]; then
      arms=(rows constants)
      if (( index % 2 )); then arms=(constants rows); fi
    fi
    if [[ $profile == reuse ]]; then
      arms=(legacy typed typed legacy)
      if (( index % 2 )); then arms=(typed legacy legacy typed); fi
    fi
    run=0
    index=$((index+1))
    for arm in "${arms[@]}"; do
      flags=()
      suffix=
      if [[ $profile == reuse ]]; then
        flags+=(--reuse)
        suffix="-$((run/2+1))"
        run=$((run+1))
      fi
      if [[ $arm != legacy ]]; then flags+=(--typed); fi
      if [[ $arm == guided ]]; then flags+=(--guidance); fi
      if [[ $arm == rows ]]; then flags+=(--rows); fi
      if [[ $arm == constants ]]; then flags+=(--rows --constants); fi
      echo "$task $model $arm" >&2
      .venv/bin/python -Bu "$dir/pilot.py" --task "$task" --mode code \
        --model "github-copilot/$model" "${flags[@]}" > "$logs/$task-$model-$arm$suffix" 2>&1
    done
  done
done
.venv/bin/python -B "$dir/summarize.py" --db "${XDG_DATA_HOME:-$HOME/.local/share}/opencode/opencode-local.db" "$logs"/*
