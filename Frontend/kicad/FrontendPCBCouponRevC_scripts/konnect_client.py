"""Persistent Konnect stdio client (same protocol as ~/.claude/tools/kon.py)."""
import json, subprocess, time
from pathlib import Path
EXE = str(Path.home()/"Documents/KiCad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/bin/konnect.exe")
class K:
    def __init__(s, *sets):
        s.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8'); s.n = 0
        s.rpc('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'kclient', 'version': '1'}})
        s.rpc('notifications/initialized', notify=True)
        if sets: s.rpc('tools/call', {'name': 'load_toolset', 'arguments': {'name': list(sets)}})
    def rpc(s, method, params=None, notify=False):
        m = {'jsonrpc': '2.0', 'method': method}
        if params is not None: m['params'] = params
        if not notify: s.n += 1; m['id'] = s.n
        s.p.stdin.write(json.dumps(m)+'\n'); s.p.stdin.flush()
        while not notify:
            r = json.loads(s.p.stdout.readline())
            if r.get('id') == s.n: return r
    def call(s, tool, check=True, **a):
        for _ in range(60):                         # AS_BUSY: KiCad refused before changing anything
            t = s.once(tool, check, **a)
            if 'AS_BUSY' not in str(t): return t
            time.sleep(.25)
        raise RuntimeError(f'{tool}: KiCad stays busy')
    def once(s, tool, check, **a):
        r = s.rpc('tools/call', {'name': tool, 'arguments': a}); res = r.get('result')
        if res is None: raise RuntimeError(f"{tool}: {r.get('error')}")
        t = '\n'.join(c.get('text', '') for c in res['content'])
        if res.get('isError') and check and 'AS_BUSY' not in t: raise RuntimeError(f'{tool} {json.dumps(a)[:300]}: {t[:1500]}')
        try: return json.loads(t)
        except ValueError: return t
    def close(s): s.p.stdin.close(); s.p.wait(timeout=20)
