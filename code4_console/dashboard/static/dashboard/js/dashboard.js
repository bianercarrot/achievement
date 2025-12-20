const services = JSON.parse(document.getElementById('service-data').textContent);
let pollTimer = null;
let countdownTimer = null;

const el = (id) => document.getElementById(id);

function renderHealth(data) {
    const grid = el('health-grid');
    grid.innerHTML = '';
    data.services.forEach((svc) => {
        const card = document.createElement('div');
        card.className = 'health-card';
        card.innerHTML = `
            <div class="title">${svc.name}</div>
            <div class="status ${svc.status}"><span class="dot"></span>${svc.status === 'up' ? '在线' : '离线'}</div>
            <p class="detail">${svc.detail || ''}</p>
        `;
        grid.appendChild(card);
    });
}

async function fetchHealth() {
    const res = await fetch('/api/health/');
    if (!res.ok) return;
    const data = await res.json();
    renderHealth(data);
}

function startPoll() {
    stopPoll();
    pollTimer = setInterval(fetchHealth, 8000);
}

function stopPoll() {
    if (pollTimer) clearInterval(pollTimer);
}

function storeToken(token) {
    if (token) localStorage.setItem('code4_token', token);
    updateSessionPanel();
}

function clearToken() {
    localStorage.removeItem('code4_token');
    updateSessionPanel();
}

function decodeBase64Url(str) {
    try {
        return JSON.parse(atob(str.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - str.length % 4) % 4)));
    } catch (e) {
        return null;
    }
}

function parseJwt(token) {
    if (!token || token.split('.').length !== 3) return null;
    const [h, p] = token.split('.');
    const header = decodeBase64Url(h);
    const payload = decodeBase64Url(p);
    if (!header || !payload) return null;
    return { header, payload };
}

function humanTime(ts) {
    if (!ts) return '--';
    const date = new Date(ts * 1000);
    return date.toLocaleString();
}

function updateCountdown(exp) {
    if (countdownTimer) clearInterval(countdownTimer);
    const countdownEl = el('countdown');
    const expiryText = el('expiry-text');
    if (!exp) {
        countdownEl.textContent = '--';
        expiryText.textContent = '尚未解析';
        return;
    }
    const tick = () => {
        const now = Math.floor(Date.now() / 1000);
        const left = exp - now;
        if (left <= 0) {
            countdownEl.textContent = '已过期';
            expiryText.textContent = `exp @ ${humanTime(exp)}`;
            clearInterval(countdownTimer);
            return;
        }
        const min = Math.floor(left / 60);
        const sec = left % 60;
        countdownEl.textContent = `${min} 分 ${sec} 秒`;
        expiryText.textContent = `exp @ ${humanTime(exp)}`;
    };
    tick();
    countdownTimer = setInterval(tick, 1000);
}

function updateSessionPanel() {
    const token = localStorage.getItem('code4_token') || '';
    el('token-field').value = token;
    if (!token) {
        el('session-status').textContent = '尚未存储 token';
        el('user-value').textContent = '--';
        el('role-value').textContent = '角色 --';
        el('jwt-header').textContent = '{ }';
        el('jwt-payload').textContent = '{ }';
        updateCountdown(null);
        return;
    }
    const parsed = parseJwt(token);
    if (!parsed) {
        el('session-status').textContent = 'Token 格式异常';
        updateCountdown(null);
        return;
    }
    el('session-status').textContent = '已载入 token';
    el('jwt-header').textContent = JSON.stringify(parsed.header, null, 2);
    el('jwt-payload').textContent = JSON.stringify(parsed.payload, null, 2);
    el('user-value').textContent = parsed.payload.sub || '--';
    el('role-value').textContent = `角色 ${parsed.payload.role || '--'}`;
    el('issued-at').textContent = parsed.payload.iat ? humanTime(parsed.payload.iat) : '--';
    el('issuer').textContent = parsed.payload.iss || '--';
    updateCountdown(parsed.payload.exp);
}

async function decodeTokenViaApi() {
    const token = el('token-field').value.trim();
    if (!token) return;
    const res = await fetch(`/api/decode/?token=${encodeURIComponent(token)}`);
    const box = el('error-box');
    box.hidden = true;
    if (!res.ok) {
        const data = await res.json();
        box.textContent = data.error || '解析失败';
        box.hidden = false;
        return;
    }
    const data = await res.json();
    el('jwt-header').textContent = JSON.stringify(data.header, null, 2);
    el('jwt-payload').textContent = JSON.stringify(data.payload, null, 2);
    if (data.payload) {
        localStorage.setItem('code4_token', token);
        el('token-field').value = token;
        el('user-value').textContent = data.payload.sub || '--';
        el('role-value').textContent = `角色 ${data.payload.role || '--'}`;
        el('issued-at').textContent = data.payload.iat ? humanTime(data.payload.iat) : '--';
        el('issuer').textContent = data.payload.iss || '--';
        updateCountdown(data.payload.exp);
    }
}

async function sendRequest() {
    const preset = el('api-select').value;
    const url = (preset || el('api-url').value).trim();
    const method = el('http-method').value;
    const bodyText = el('request-body').value.trim();
    const token = localStorage.getItem('code4_token') || '';
    const errorBox = el('error-box');
    errorBox.hidden = true;

    if (!url) {
        errorBox.textContent = '请输入完整的 API 地址';
        errorBox.hidden = false;
        return;
    }

    let body = null;
    if (bodyText) {
        try {
            body = JSON.parse(bodyText);
        } catch (e) {
            errorBox.textContent = '请求体必须是合法 JSON';
            errorBox.hidden = false;
            return;
        }
    }

    const res = await fetch('/api/proxy/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, method, body, token }),
    });

    const data = await res.json();
    if (!res.ok) {
        errorBox.textContent = data.error || '请求失败';
        errorBox.hidden = false;
        return;
    }

    const statusEl = el('response-status');
    statusEl.textContent = data.status;
    statusEl.style.background = data.status >= 400 ? 'rgba(255,95,109,0.18)' : 'rgba(56,217,151,0.18)';
    el('response-headers').textContent = JSON.stringify(data.headers, null, 2);
    el('response-body').textContent = typeof data.body === 'string' ? data.body : JSON.stringify(data.body, null, 2);
}

function renderLinks() {
    const grid = el('link-grid');
    grid.innerHTML = '';
    services.forEach((svc) => {
        const card = document.createElement('div');
        card.className = 'link-card';
        card.innerHTML = `
            <div>
                <div class="meta">${svc.key.toUpperCase()}</div>
                <div class="name">${svc.name}</div>
                <div class="meta">${svc.base_url}</div>
            </div>
            <a class="btn primary" href="${svc.base_url}" target="_blank"><i class="fa-solid fa-arrow-up-right-from-square"></i> 打开</a>
        `;
        grid.appendChild(card);
    });
}

function copyToken() {
    const token = el('token-field').value.trim();
    if (!token) return;
    navigator.clipboard.writeText(token);
}

function bootstrap() {
    renderLinks();
    fetchHealth();
    startPoll();
    updateSessionPanel();

    el('refresh-health').addEventListener('click', fetchHealth);
    el('auto-poll').addEventListener('change', (e) => {
        if (e.target.checked) {
            startPoll();
        } else {
            stopPoll();
        }
    });
    el('decode-token').addEventListener('click', decodeTokenViaApi);
    el('copy-token').addEventListener('click', copyToken);
    el('clear-token').addEventListener('click', clearToken);
    el('send-request').addEventListener('click', sendRequest);
    el('token-field').addEventListener('input', (e) => storeToken(e.target.value.trim()));
    el('api-select').addEventListener('change', (e) => {
        if (e.target.value) {
            el('api-url').value = '';
        }
    });
}

document.addEventListener('DOMContentLoaded', bootstrap);
