#!/usr/bin/env bash
# usage: cc.sh TOOL '<json args>'   -> prints tool result text
S="C:/Users/hirth/AppData/Local/Temp/claude/1de5f2ab3d15b77c/e9d4d05f-74b5-4dda-a096-daad8028fb7d/scratchpad"
f="$S/cc/args_$$.json"; printf '%s' "$2" > "$f"
npx --yes @chatcut/cli@latest tools call "$1" --args-file "$(cygpath -w "$f")" --json --timeout ${3:-300} 2>/dev/null \
 | "C:/Users/hirth/AppData/Local/Programs/Python/Python313/python.exe" -I -c "
import sys,json
d=json.loads(sys.stdin.read())
if not d.get('ok'): print('ERROR', json.dumps(d)[:3000]); sys.exit(1)
r=d['result']
for c in r.get('content',[]):
    if c.get('type')=='text' and not c['text'].startswith(('<memory>','<assets>')): print(c['text'])
if r.get('isError'): sys.exit(2)
"
