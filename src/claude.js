/**
 * Claude AI chat panel — drives the claude CLI via /api/claude (SSE).
 * No ANTHROPIC_API_KEY needed: uses Claude Code's own authentication.
 */
export class Claude {
  constructor(app) {
    this.app = app;
    this.messages = [];
    this.sessionId = null;
    this.busy = false;
    this._build();
  }

  _build() {
    const el = document.createElement('div');
    el.className = 'ai-panel';
    el.hidden = true;
    el.innerHTML = `<div class="ai-panel__head"><span>Claude</span><button class="ib ib--sm" data-cls aria-label="Close">✕</button></div><div class="ai-panel__log" role="log" aria-live="polite"></div><div class="ai-panel__foot"><textarea class="ai-input" placeholder="Ask Claude to design your space\u2026" rows="2" aria-label="Message to Claude"></textarea><button class="btn ai-send">Send</button></div>`;
    document.getElementById('ui').appendChild(el);
    this.panel = el;
    this.log = el.querySelector('.ai-panel__log');
    this.input = el.querySelector('.ai-input');
    el.querySelector('[data-cls]').onclick = () => this.show(false);
    el.querySelector('.ai-send').onclick = () => this._send();
    this.input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); this._send(); }
    });
  }

  show(v) {
    this.panel.hidden = v === undefined ? !this.panel.hidden : !v;
    if (!this.panel.hidden) this.input.focus();
  }

  _msg(role, text, extra = '') {
    const el = document.createElement('div');
    el.className = `ai-msg ai-msg--${role}${extra ? ' ' + extra : ''}`;
    el.textContent = text;
    this.log.appendChild(el);
    this.log.scrollTop = this.log.scrollHeight;
    return el;
  }

  ask(text) { this.show(true); if (this.busy) return this.draft(text); this.input.value = text; this._send(); }
  draft(text) { this.show(true); this.input.value = text; this.input.focus(); this.input.setSelectionRange(text.length, text.length); }

  async _send() {
    const text = this.input.value.trim();
    if (!text || this.busy) return;
    this.input.value = '';
    this.busy = true;
    this._msg('user', text);
    this.messages.push({ role: 'user', content: text });
    const thinking = this._msg('assistant', '\u2026', 'ai-msg--thinking');
    try { await this._stream(text); }
    catch (e) { this._msg('assistant', `\u26a0 ${e.message}`); }
    finally { thinking.remove(); this.busy = false; }
  }

  async _stream() {
    const app = this.app;
    const resp = await fetch('/api/claude', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: this.messages, design: app.design, session_id: this.sessionId, view: { floor: app.house.cur, room: app.focus ?? null } }),
    });
    if (!resp.ok) { const e = await resp.json().catch(() => ({})); throw new Error(e.error || `Server error ${resp.status}`); }

    const reader = resp.body.getReader(), dec = new TextDecoder();
    let buf = '';
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      const parts = buf.split('\n\n'); buf = parts.pop();
      for (const part of parts) {
        const line = part.trim();
        if (!line.startsWith('data:')) continue;
        let ev; try { ev = JSON.parse(line.slice(5).trim()); } catch { continue; }
        if (ev.type === 'text' && ev.text) {
          let last = this.log.querySelector('.ai-msg--assistant:not(.ai-msg--tool):not(.ai-msg--thinking):last-child');
          if (!last) last = this._msg('assistant', '');
          last.textContent += ev.text;
          this.log.scrollTop = this.log.scrollHeight;
        } else if (ev.type === 'tool_call') {
          this._msg('assistant', `\u2699 ${ev.name.replace(/^mcp__interior__/, '').replace(/_/g, ' ')}\u2026`, 'ai-msg--tool');
        } else if (ev.type === 'error') {
          throw new Error(ev.message);
        } else if (ev.type === 'done') {
          if (ev.session_id) this.sessionId = ev.session_id;
          const fresh = await app.loadPieces(); if (fresh.length) app.ui.showMine(); if (ev.design) { await app.load(ev.design); app.commit(); }
          this.log.querySelectorAll('.ai-msg--tool').forEach(el => {
            if (el.textContent.endsWith('\u2026')) el.textContent = el.textContent.replace('\u2699', '\u2713').replace('\u2026', '');
          });
        }
      }
    }
  }
}
