#!/usr/bin/env bash
# usage: cc.sh TOOL '<json args>' [timeout]   -> prints tool result text
# Calls ChatCut Desktop through the official CLI. Prefer pipeline/cc.py from Python.
f="$(mktemp -t ccargs.XXXXXX).json"; printf '%s' "$2" > "$f"
PY="$(command -v python || command -v python3)"
argf="$f"; command -v cygpath >/dev/null && argf="$(cygpath -w "$f")"
npx --yes @chatcut/cli@latest tools call "$1" --args-file "$argf" --json --timeout ${3:-300} 2>/dev/null \
 | "$PY" -I -c "
import sys,json
d=json.loads(sys.stdin.read())
if not d.get('ok'): print('ERROR', json.dumps(d)[:3000]); sys.exit(1)
r=d['result']
for c in r.get('content',[]):
    if c.get('type')=='text' and not c['text'].startswith(('<memory>','<assets>')): print(c['text'])
if r.get('isError'): sys.exit(2)
"
rc=$?; rm -f "$f"; exit $rc
