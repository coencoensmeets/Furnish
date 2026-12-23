#!/usr/bin/env python3
"""Serves the site and turns a Funda link into a house.   ~/.local/share/house-plan-venv/bin/python server.py [port]
Floor plans are fetched automatically from Funda, or can be dropped on the site."""
import json, os, re, subprocess, sys, threading, time, urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT = Path(__file__).resolve().parent; HOUSE = Path(os.environ.get('HOUSE_DIR', '/mnt/c/Users/coenc/Documents/House')); PIPE = HOUSE / 'tools' / 'funda'
sys.path[:0] = [str(PIPE), str(ROOT / 'tools')]
import funda_house as FH, house_json
OUT = Path(os.environ.get('FUNDA_OUT', HOUSE / 'Funda')); SITE = Path(os.environ.get('HOUSES_DIR', ROOT / 'houses')); SITE.mkdir(exist_ok=True); PUB = ROOT / 'public' / 'houses'
if 'FUNDA_DOWNLOADS' in os.environ: FH.DOWN = Path(os.environ['FUNDA_DOWNLOADS'])
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5180; KNOWN = {'44610716': 'klimmenderstraat-104'}
PIECES = Path(os.environ.get('ELEMENTS_DIR', ROOT / 'elements')); PIECES.mkdir(exist_ok=True); PID = re.compile(r'my-[a-z0-9-]{1,60}')
jobs, lock, one = {}, threading.Lock(), threading.Lock(); EXT = {'.png', '.jpg', '.jpeg', '.webp', '.pdf'}

def ready(ident):
    s = KNOWN.get(ident) or next((p.stem for p in SITE.glob(f'*-{ident}.json')), None); return s
def weight(ps): return sum(q.stat().st_size for p in ps for q in ([p] if p.is_file() else p.rglob('*')) if q.is_file())
def build(link, ident, slug, srcs, area=None):
    j = jobs[ident]
    with one:                                                    # one house at a time: plan reading is heavy
        try:
            j.update(state='building', text='Reading the floor plans')
            r = subprocess.run([sys.executable, str(PIPE / 'funda_house.py'), link, '--out', str(OUT), *(['--area', str(area)] if area else []), '--plans', *map(str, srcs)], capture_output=True, text=True, timeout=900)
            if 'NEED-AREA' in r.stderr: j.update(state='need-area', text='These plans have no written sizes'); return
            if r.returncode: raise RuntimeError((r.stderr.strip().splitlines() or ['The plans could not be read'])[-1] if 'Traceback' in r.stderr else r.stderr.strip() or 'The plans could not be read')
            j['text'] = 'Building the rooms'; keep = [l for l in r.stdout.splitlines() if re.match(r'CHECK|SKIPPED|Living|ESTIMATED', l)] ; worst = max([float(x) for x in re.findall(r'worst ([\d.]+) cm', r.stdout)] or [0])
            total = next((re.search(r'together ([\d.]+)', l)[1] for l in keep if l.startswith('Living')), None)
            rep = dict(estimated=any(l.startswith('ESTIMATED') for l in keep), area=float(total or 0), worst=worst, order=any(l.startswith('CHECK') for l in keep), skipped=sum(l.startswith('SKIPPED') for l in keep))
            house_json.convert(OUT / f'{slug}-{ident}', SITE / f'{slug}-{ident}.json', rep); j.update(state='ready', house=f'{slug}-{ident}', report=rep)
        except Exception as e: j.update(state='failed', text=str(e)[:600])
def start(link, ident, slug, srcs, area=None):
    with lock:
        if jobs.get(ident, {}).get('state') in ('queued', 'building'): return
        jobs[ident] = dict(state='queued', text='Waiting for the previous house'); threading.Thread(target=build, args=(link, ident, slug, srcs, area), daemon=True).start()
def ask(link, again=False, area=None):
    ident, slug = FH.listing(link); s = ready(ident); j = jobs.get(ident, {})
    if j.get('state') in ('queued', 'building'): return j
    if s and not again: return dict(state='ready', house=s, report=j.get('report'))
    if j.get('state') in ('failed', 'need-area') and not again and not area: return j
    up = OUT / f'{slug}-{ident}' / 'plans'; srcs = [up] if up.is_dir() and any(up.iterdir()) else FH.saved_for(ident, slug)
    if not srcs: srcs = ([up] if FH.fetch_plans(link, up) else []) or srcs
    if not srcs: return dict(state='need-plans', text=slug)
    w = weight(srcs)                                             # a page that is still being saved keeps growing
    if not area and j.get('weight') != w: jobs[ident] = dict(state='need-plans', text='Found them, waiting for the download to finish', weight=w, found=True); return jobs[ident]
    start(link, ident, slug, srcs, area); return jobs[ident]

CHAT = ('You are the assistant inside an interior design site. The user sees their floor plan next to this chat and it updates after your turn. '
        'Always read state before changing anything, and use the room the user names; if they name none, use the room they are looking at. '
        'A nook, alcove or niche means where="nook". Report only what a tool result says: if ok is false, nothing was placed, so say why and offer an alternative. '
        'Never say something fits or stands somewhere unless the result says so. Do not remove or move other pieces without asking first. '
        'If something should come where another piece is now, or two pieces should swap, use move_piece with instead_of, not near_item. Before you say something moved, check that the result shows it: a result far from what was asked is not done, so say honestly what happened. '
        'People must be able to walk: do not fill a room, leave space rather than add one more piece, and never use tight unless the user insists after you told them. For any remark about walking, space or a bad layout use fix_layout on that room at once, not single moves. Afterwards read walking or walking_problems in the result: only say it is solved if walking_problems is gone. If the user says it is still wrong, believe them: the problem is not solved, so use fix_layout with force = true. If state lists walking_problems in a room you worked on, fix them with fix_layout. '
        'If they want something the catalogue does not have, or ask for a new or own piece, make it with design_piece: look critically at the picture you get back, compare it with what was asked, and improve it until it is right, usually once or twice. Then place it if they named a room. '
        'Answer in one or two short plain sentences, without markdown, ids or coordinates.')
class H(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.js': 'text/javascript'}; protocol_version = 'HTTP/1.1'
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT / 'dist'), **k)
    def log_message(self, *a): pass
    def js(self, d, code=200): b = json.dumps(d).encode(); self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
    def mine(self):                                              # only this computer's own page may use the api
        h = self.headers.get('Host', ''); o = self.headers.get('Origin'); ok = h.rsplit(':', 1)[0] in ('localhost', '127.0.0.1') and (not o or o.split('//')[-1] == h)
        if not ok: self.close_connection = True; self.js(dict(error='not allowed'), 403)
        return ok
    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        if not self.path.startswith('/assets/index-'): self.send_header('Cache-Control', 'no-cache')
        super().end_headers()
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == '/api/houses':
            if not self.mine(): return
            L = [];
            for p in [*PUB.glob('*.json'), *sorted(SITE.glob('*.json'), key=lambda p: -p.stat().st_mtime)]:
                if not p.name.endswith('.style.json'): d = json.load(open(p)); L.append(dict(house=p.stem, label=d.get('label') or d['title'], floors=len(d['floors']), link=d.get('link')))
            return self.js(L)
        m = re.fullmatch(r'/houses/([a-z0-9-]+)\.json', u.path)
        if m and (SITE / f'{m[1]}.json').is_file(): return self.js(json.load(open(SITE / f'{m[1]}.json')))
        if u.path == '/api/elements':
            if not self.mine(): return
            L = []
            for p in sorted(PIECES.glob('my-*.json'), key=lambda p: -p.stat().st_mtime):
                try: L.append({**json.loads(p.read_text()), 'id': p.stem})
                except ValueError: pass
            return self.js(L)
        m = re.fullmatch(r'/elements/(my-[a-z0-9-]+)\.glb', u.path)
        if m:
            f = PIECES / f'{m[1]}.glb'
            if not f.is_file(): return self.js(dict(error='not found'), 404)
            b = f.read_bytes(); self.send_response(200); self.send_header('Content-Type', 'model/gltf-binary'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return
        super().do_GET()
    def do_POST(self):
        if not self.mine(): return
        n = int(self.headers.get('Content-Length') or 0); u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        if n > 80e6: self.close_connection = True; return self.js(dict(error='That file is too big'), 413)
        body = self.rfile.read(n)
        try:
            if u.path == '/api/upload':
                ident, slug = FH.listing(q['link']); name = re.sub(r'[^\w .-]', '_', Path(q['name']).name)[-80:]
                if Path(name).suffix.lower() not in EXT: return self.js(dict(error='Use pictures or a PDF'), 400)
                d = OUT / f'{slug}-{ident}' / 'plans'; d.mkdir(parents=True, exist_ok=True)
                if q.get('first'): [p.unlink() for p in d.iterdir() if p.is_file()]
                (d / name).write_bytes(body); jobs.pop(ident, None); return self.js(dict(ok=True))
            if u.path == '/api/import': d = json.loads(body); return self.js(ask(str(d['link']), bool(d.get('again')), min(2000, max(10, float(d['area']))) if d.get('area') else None))
            if u.path == '/api/elements/model':
                if body[:4] != b'glTF': return self.js(dict(error='That is not a .glb model'), 400)
                if n > 40e6: return self.js(dict(error='That model is larger than 40 MB'), 413)
                base = 'my-' + (re.sub(r'[^a-z0-9]+', '-', q.get('name', '').lower()).strip('-')[:40] or 'model'); ident = base; k = 2
                while any((d / f'{ident}{e}').exists() for d in (PIECES, PIECES / 'removed') for e in ('.json', '.glb')): ident = f'{base}-{k}'; k += 1
                (PIECES / f'{ident}.glb').write_bytes(body); return self.js(dict(id=ident))
            if u.path == '/api/elements':                        # the page only saves models; described pieces come from the chat
                d = json.loads(body); ident = str(d.pop('id', ''))
                if not PID.fullmatch(ident) or not (PIECES / f'{ident}.glb').is_file() or not isinstance(d.get('model'), dict) or n > 20000: return self.js(dict(error='That piece is incomplete'), 400)
                d['rev'] = int(time.time() * 1000); (PIECES / f'{ident}.json').write_text(json.dumps(d)); return self.js(dict(ok=True, id=ident))
            if u.path in ('/api/elements/delete', '/api/elements/restore'):          # removed pieces are kept aside, so it can be undone
                ident = str(json.loads(body)['id']); bin_ = PIECES / 'removed'; bin_.mkdir(exist_ok=True); a, b = (PIECES, bin_) if u.path.endswith('delete') else (bin_, PIECES)
                if not PID.fullmatch(ident) or not (a / f'{ident}.json').is_file(): return self.js(dict(error='That piece is not there any more'), 404)
                for e in ('.json', '.glb'):
                    if (a / f'{ident}{e}').is_file(): (a / f'{ident}{e}').replace(b / f'{ident}{e}')
                return self.js(dict(ok=True))
            if u.path == '/api/claude':
                import tempfile, uuid as _uuid
                payload = json.loads(body)
                design = payload.get('design', {'house': 'unknown', 'items': [], 'rooms': {}})
                messages = payload.get('messages', [])
                session_id = payload.get('session_id') or str(_uuid.uuid4())
                # Write design to a temp file the MCP server will read/write
                tmp = Path(tempfile.gettempdir()) / f'interior-{session_id}.json'
                tmp.write_text(json.dumps(design))
                mcp_cfg = Path(tempfile.gettempdir()) / f'interior-mcp-{session_id}.json'
                mcp_config = {'mcpServers': {'interior': {'command': 'python3', 'args': [str(Path(__file__).parent / 'interior_mcp.py')], 'env': {'INTERIOR_DESIGN_FILE': str(tmp), 'INTERIOR_VIEW': json.dumps(payload.get('view') or {}), 'HOUSES_DIR': str(SITE), 'ELEMENTS_DIR': str(PIECES)}}}}
                mcp_cfg.write_text(json.dumps(mcp_config))
                prompt = messages[-1]['content'] if messages else ''
                cid_file = Path(tempfile.gettempdir()) / f'interior-cid-{session_id}.txt'
                cid = cid_file.read_text().strip() if cid_file.is_file() else None
                cmd = ['claude', '--print', '--verbose', '--output-format', 'stream-json', '--mcp-config', str(mcp_cfg), '--strict-mcp-config', '--tools', '', '--allowedTools', 'mcp__interior', '--append-system-prompt', CHAT]
                if cid: cmd += ['--resume', cid]
                else: cmd += ['-p', prompt]
                self.send_response(200); self.send_header('Content-Type', 'text/event-stream'); self.send_header('Cache-Control', 'no-store'); self.send_header('X-Accel-Buffering', 'no'); self.send_header('Connection', 'close'); self.close_connection = True; self.end_headers()      # closing is what tells the page the answer is complete
                def sse(obj): line = f'data: {json.dumps(obj, separators=(",",":"))}\n\n'.encode(); self.wfile.write(line); self.wfile.flush()
                try:
                    proc = subprocess.Popen(cmd + (['-p', prompt] if cid else []), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(ROOT))
                    limit = threading.Timer(240, proc.kill); limit.daemon = True; limit.start()
                    stderr_buf = []
                    def _drain():
                        for ln in proc.stderr: stderr_buf.append(ln)
                    threading.Thread(target=_drain, daemon=True).start()
                    last_text, seen_tools = '', set()
                    for raw in proc.stdout:
                        raw = raw.strip()
                        if not raw: continue
                        try: ev = json.loads(raw)
                        except: continue
                        t = ev.get('type')
                        if t == 'system':
                            sid = ev.get('session_id')
                            if sid and not cid: cid_file.write_text(sid)
                        elif t == 'assistant':
                            for blk in ev.get('message', {}).get('content', []):
                                if blk.get('type') == 'text':
                                    full = blk.get('text', '')
                                    delta = full[len(last_text):] if full.startswith(last_text) else full
                                    if delta: sse({'type': 'text', 'text': delta})
                                    last_text = full
                                elif blk.get('type') == 'tool_use':
                                    tid = blk.get('id') or blk.get('name', '')
                                    if tid not in seen_tools:
                                        seen_tools.add(tid)
                                        sse({'type': 'tool_call', 'name': blk.get('name', '')})
                    proc.wait(); limit.cancel()
                    if proc.returncode: raise RuntimeError(''.join(stderr_buf).strip()[-300:] or 'Claude stopped before it was finished')
                    updated_design = json.loads(tmp.read_text()) if tmp.is_file() else design
                    sse({'type': 'done', 'design': updated_design, 'session_id': session_id})
                except (BrokenPipeError, ConnectionResetError): proc.kill()        # the page was closed
                except Exception as exc:
                    try: sse({'type': 'error', 'message': str(exc)})
                    except OSError: pass
                return
        except SystemExit as e: return self.js(dict(error=str(e)), 400)
        except (KeyError, ValueError): return self.js(dict(error='That request is incomplete'), 400)
        self.js(dict(error='unknown'), 404)
if __name__ == '__main__': print(f'Interior builder: http://localhost:{PORT}', flush=True); ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
