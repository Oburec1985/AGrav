'use strict';

/*
 * Corporate Proxy for Obsidian
 * ---------------------------------------------------------------
 * Obsidian (Electron 39 / Chromium 142) has no proxy settings of its own.
 * Chromium does not accept "user:pass@host:port" in proxy rules, and its
 * in-app proxy-auth ("login") event is not delivered to plugin code here.
 * Obsidian's own main-process request code even answers auth challenges
 * with empty credentials (on("login", (e, cb) => cb())), so a plain
 * "setProxy" plugin cannot authenticate against our Squid proxy.
 *
 * Solution: this plugin starts a small local HTTP/CONNECT relay proxy on
 * 127.0.0.1:<localPort> that forwards everything to the real corporate
 * proxy and injects the required "Proxy-Authorization: Basic ..." header.
 * Obsidian's Electron session is then pointed at 127.0.0.1:<localPort>,
 * which needs no authentication. Everything works - renderer requests and
 * main-process requestUrl calls (community-plugin browser/installer).
 *
 * Debug log: %APPDATA%\obsidian\corp-proxy.log
 */

const obsidian = require('obsidian');
const fs = require('fs');
const path = require('path');
const http = require('http');
const net = require('net');

const DEFAULTS = {
    enabled: true,
    proxyHost: 'prox.mera.local',
    proxyPort: 3128,
    username: '',
    password: '',
    localPort: 3129,
    bypassRules: '<local>'
};

let LOG_FILE = null;
function log() {
    try {
        if (!LOG_FILE) {
            let dir = null;
            try { dir = require('electron').remote.app.getPath('userData'); } catch (e) {}
            if (!dir) dir = process.env.APPDATA ? path.join(process.env.APPDATA, 'obsidian') : null;
            if (!dir) return;
            LOG_FILE = path.join(dir, 'corp-proxy.log');
        }
        const parts = [];
        for (let i = 0; i < arguments.length; i++) {
            const a = arguments[i];
            if (typeof a === 'string') parts.push(a);
            else { try { parts.push(JSON.stringify(a)); } catch (e) { parts.push(String(a)); } }
        }
        fs.appendFileSync(LOG_FILE, new Date().toISOString() + ' ' + parts.join(' ') + '\n');
    } catch (e) { /* logging must never break the app */ }
}

function getRemote() {
    let electron = null;
    try { electron = require('electron'); } catch (e) { log('require(electron) failed', String(e)); }
    if (!electron && typeof window !== 'undefined' && window.electron) electron = window.electron;
    if (!electron) throw new Error('electron module is not available in renderer');
    if (electron.remote) return electron.remote;
    return require('@electron/remote');
}

function userDataDir() {
    try { return require('electron').remote.app.getPath('userData'); } catch (e) {}
    return process.env.APPDATA ? path.join(process.env.APPDATA, 'obsidian') : null;
}

function credentialsFilePath() {
    const dir = userDataDir();
    return dir ? path.join(dir, 'corp-proxy-credentials.json') : null;
}

function basicAuth(user, pass) {
    return 'Basic ' + Buffer.from(String(user) + ':' + String(pass), 'utf8').toString('base64');
}

/* ------------------------------------------------------------------ */
/* Local relay proxy: 127.0.0.1:<localPort> -> upstream proxy with auth */
/* ------------------------------------------------------------------ */
class AuthRelay {
    constructor(opts) {
        this.upstreamHost = opts.upstreamHost;
        this.upstreamPort = opts.upstreamPort;
        this.username = opts.username;
        this.password = opts.password;
        this.localPort = opts.localPort;
        this.server = null;
        this.activeSockets = new Set();
    }

    get authHeader() {
        // Proxies without authentication must not receive an empty Basic header.
        if (!this.username && !this.password) return '';
        return basicAuth(this.username, this.password);
    }

    start() {
        return new Promise((resolve, reject) => {
            if (this.server) { resolve({ port: this.localPort }); return; }
            const server = http.createServer();
            server.on('request', (req, res) => this.onRequest(req, res));
            server.on('connect', (req, clientSocket, head) => this.onConnect(req, clientSocket, head));
            server.on('clientError', (err, socket) => { try { socket.destroy(); } catch (e) {} });
            server.on('connection', (socket) => {
                this.activeSockets.add(socket);
                socket.on('close', () => this.activeSockets.delete(socket));
                socket.on('error', function () {});
            });
            server.once('error', (err) => {
                try { server.close(); } catch (e) {}
                this.server = null;
                reject(err);
            });
            server.listen(this.localPort, '127.0.0.1', () => {
                this.server = server;
                log('relay listening on 127.0.0.1:' + this.localPort + ' -> ' + this.upstreamHost + ':' + this.upstreamPort);
                resolve({ port: this.localPort });
            });
        });
    }

    stop() {
        const server = this.server;
        this.server = null;
        if (server) { try { server.close(); } catch (e) {} }
        for (const socket of Array.from(this.activeSockets)) {
            try { socket.destroy(); } catch (e) {}
        }
        this.activeSockets.clear();
    }

    onRequest(req, res) {
        const headers = Object.assign({}, req.headers);
        if (this.authHeader) headers['proxy-authorization'] = this.authHeader;
        else delete headers['proxy-authorization'];
        delete headers['proxy-connection'];
        const up = http.request({
            host: this.upstreamHost,
            port: this.upstreamPort,
            method: req.method,
            path: req.url,
            headers: headers
        }, (upRes) => {
            try { res.writeHead(upRes.statusCode, upRes.headers); } catch (e) { res.writeHead(502); res.end(); return; }
            upRes.pipe(res);
        });
        up.on('error', (err) => {
            log('relay http error', String(err && err.message || err));
            try { res.writeHead(502, { 'content-type': 'text/plain' }); res.end('Corporate proxy relay error'); } catch (e) {}
        });
        req.pipe(up);
    }

    onConnect(req, clientSocket, head) {
        const target = req.url;
        clientSocket.on('error', function () {});
        const upstream = net.connect(this.upstreamPort, this.upstreamHost);
        upstream.on('error', (err) => {
            log('relay connect error', String(err && err.message || err));
            try { clientSocket.end('HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n'); } catch (e) {}
        });
        upstream.on('connect', () => {
            const authLine = this.authHeader ? 'Proxy-Authorization: ' + this.authHeader + '\r\n' : '';
            upstream.write(
                'CONNECT ' + target + ' HTTP/1.1\r\n' +
                'Host: ' + target + '\r\n' +
                authLine +
                'Proxy-Connection: keep-alive\r\n' +
                '\r\n'
            );
        });
        let buf = Buffer.alloc(0);
        let established = false;
        const onData = (chunk) => {
            if (established) { return; }
            buf = Buffer.concat([buf, chunk]);
            if (buf.length > 65536) {
                try { clientSocket.destroy(); } catch (e) {}
                try { upstream.destroy(); } catch (e) {}
                return;
            }
            const idx = buf.indexOf('\r\n\r\n');
            if (idx === -1) { return; }
            const headerText = buf.slice(0, idx + 4).toString('latin1');
            const rest = buf.slice(idx + 4);
            const statusLine = headerText.split('\r\n')[0] || '';
            const m = /^HTTP\/\d(?:\.\d)?\s+(\d{3})/.exec(statusLine);
            const code = m ? parseInt(m[1], 10) : 0;
            if (code !== 200) {
                log('relay CONNECT rejected', statusLine);
                try { clientSocket.end('HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n'); } catch (e) {}
                try { upstream.destroy(); } catch (e) {}
                return;
            }
            established = true;
            upstream.removeListener('data', onData);
            try { clientSocket.write(headerText); } catch (e) {}
            if (rest.length) { try { clientSocket.write(rest); } catch (e) {} }
            if (head && head.length) { try { upstream.write(head); } catch (e) {} }
            clientSocket.pipe(upstream);
            upstream.pipe(clientSocket);
        };
        upstream.on('data', onData);
        clientSocket.on('close', () => { try { upstream.destroy(); } catch (e) {} });
        upstream.on('close', () => { try { clientSocket.destroy(); } catch (e) {} });
    }
}

/* ------------------------------------------------------------------ */
/* Plugin                                                              */
/* ------------------------------------------------------------------ */
class CorpProxyPlugin extends obsidian.Plugin {
    async onload() {
        log('onload: start');
        await this.loadSettings();
        this.addSettingTab(new CorpProxySettingTab(this.app, this));
        this.relay = null;
        this.activeLocalPort = null;
        this.register(() => { if (this.relay) { this.relay.stop(); this.relay = null; } });
        this.addCommand({
            id: 'restart-corp-proxy',
            name: 'Restart corporate proxy',
            callback: async () => { await this.applyProxy(true); }
        });
        this.addCommand({
            id: 'diagnose-corp-proxy',
            name: 'Diagnose corporate proxy',
            callback: async () => {
                const r = await this.diagnose();
                new obsidian.Notice('Corporate Proxy: ' + r);
            }
        });
        await this.applyProxy(false);
        log('onload: done');
    }

    onunload() {
        log('onunload');
        if (this.relay) { this.relay.stop(); this.relay = null; }
        const session = this._session;
        if (session) { try { session.setProxy({}); } catch (e) {} }
    }

    async loadSettings() {
        this.settings = Object.assign({}, DEFAULTS, await this.loadData());
        // Credentials are kept outside the vault (userData dir) when possible.
        const credFile = credentialsFilePath();
        if (credFile) {
            try {
                const raw = fs.readFileSync(credFile, 'utf8');
                const creds = JSON.parse(raw);
                if (creds && typeof creds === 'object') {
                    if (typeof creds.username === 'string') this.settings.username = creds.username;
                    if (typeof creds.password === 'string') this.settings.password = creds.password;
                }
            } catch (e) { /* no credentials file yet */ }
        }
        // Migrate credentials out of data.json into the userData credentials file.
        if (this.settings.username || this.settings.password) {
            this.writeCredentialsFile();
            const dataToSave = Object.assign({}, this.settings, { username: '', password: '' });
            try { await this.saveData(dataToSave); } catch (e) {}
        }
    }

    writeCredentialsFile() {
        const credFile = credentialsFilePath();
        if (!credFile) return;
        try {
            fs.writeFileSync(credFile, JSON.stringify({
                username: String(this.settings.username || ''),
                password: String(this.settings.password || '')
            }, null, 2), 'utf8');
        } catch (e) { log('writeCredentialsFile failed', String(e)); }
    }

    async saveSettings() {
        const dataToSave = Object.assign({}, this.settings, { username: '', password: '' });
        await this.saveData(dataToSave);
        this.writeCredentialsFile();
    }

    getSession() {
        if (this._session) return this._session;
        try {
            const remote = getRemote();
            this._session = remote.session.defaultSession;
        } catch (e) {
            log('getSession failed', String(e && e.stack ? e.stack : e));
        }
        return this._session;
    }

    buildRules() {
        const addr = '127.0.0.1:' + String(this.activeLocalPort || this.settings.localPort);
        return 'http=' + addr + ';https=' + addr;
    }

    async startRelayWithRetry() {
        let port = parseInt(this.settings.localPort, 10) || 3129;
        const firstPort = port;
        for (let attempt = 0; attempt < 10; attempt++) {
            const relay = new AuthRelay({
                upstreamHost: String(this.settings.proxyHost),
                upstreamPort: parseInt(this.settings.proxyPort, 10) || 3128,
                username: String(this.settings.username),
                password: String(this.settings.password),
                localPort: port
            });
            try {
                await relay.start();
                this.relay = relay;
                this.activeLocalPort = port;
                if (port !== firstPort) log('local port ' + firstPort + ' busy, using ' + port);
                return relay;
            } catch (e) {
                try { relay.stop(); } catch (e2) {}
                if (e && e.code === 'EADDRINUSE') { port++; continue; }
                log('relay start failed', String(e && e.stack ? e.stack : e));
                throw e;
            }
        }
        throw new Error('no free local port for proxy relay');
    }

    async applyProxy(notify) {
        const session = this.getSession();
        if (!session) { log('applyProxy: no session'); return; }
        try {
            if (this.settings.enabled) {
                if (this.relay) { this.relay.stop(); this.relay = null; }
                await this.startRelayWithRetry();
                await session.setProxy({
                    proxyRules: this.buildRules(),
                    proxyBypassRules: String(this.settings.bypassRules || '<local>')
                });
                log('setProxy applied:', this.buildRules());
                try {
                    const resolved = await session.resolveProxy('https://github.com');
                    log('resolveProxy(https://github.com) ->', String(resolved));
                } catch (e) { log('resolveProxy failed', String(e)); }
                if (notify) new obsidian.Notice('Corporate Proxy: ON (127.0.0.1:' + this.activeLocalPort + ')');
            } else {
                if (this.relay) { this.relay.stop(); this.relay = null; }
                await session.setProxy({});
                log('proxy disabled (system settings)');
                if (notify) new obsidian.Notice('Corporate Proxy: OFF');
            }
        } catch (e) {
            log('applyProxy failed', String(e && e.stack ? e.stack : e));
            if (notify) new obsidian.Notice('Corporate Proxy error: ' + String(e && e.message || e));
        }
    }

    async diagnose() {
        const out = {};
        try {
            const mod = require('obsidian');
            if (mod && typeof mod.requestUrl === 'function') {
                try {
                    const r = await mod.requestUrl({ url: 'https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json' });
                    out.requestUrl = r.status + ', len=' + String((r.text || '').length);
                } catch (e) { out.requestUrl = 'ERR ' + String(e && e.message || e); }
                try {
                    const g = await mod.requestUrl({ url: 'https://github.com/obsidianmd/obsidian-releases' });
                    out.github = g.status;
                } catch (e) { out.github = 'ERR ' + String(e && e.message || e); }
            } else {
                out.requestUrl = 'unavailable';
            }
        } catch (e) { out.requestUrl = 'ERR ' + String(e && e.message || e); }
        try {
            const f = await fetch('https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json', { cache: 'no-store' });
            out.fetch = f.status;
        } catch (e) { out.fetch = 'ERR ' + String(e && e.message || e); }
        log('diagnose', out);
        return JSON.stringify(out);
    }
}

/* ------------------------------------------------------------------ */
/* Settings UI                                                         */
/* ------------------------------------------------------------------ */
class CorpProxySettingTab extends obsidian.PluginSettingTab {
    constructor(app, plugin) {
        super(app, plugin);
        this.plugin = plugin;
    }

    display() {
        const containerEl = this.containerEl;
        containerEl.empty();

        new obsidian.Setting(containerEl)
            .setName('Enable corporate proxy')
            .setDesc('Route Obsidian traffic through the corporate proxy (Basic auth handled locally).')
            .addToggle((toggle) => toggle
                .setValue(!!this.plugin.settings.enabled)
                .onChange(async (value) => {
                    this.plugin.settings.enabled = value;
                    await this.plugin.saveSettings();
                    await this.plugin.applyProxy(false);
                }));

        new obsidian.Setting(containerEl)
            .setName('Proxy host')
            .setDesc('Corporate HTTP proxy host, e.g. prox.mera.local')
            .addText((text) => text
                .setValue(String(this.plugin.settings.proxyHost))
                .onChange(async (value) => {
                    this.plugin.settings.proxyHost = value.trim();
                    await this.plugin.saveSettings();
                }));

        new obsidian.Setting(containerEl)
            .setName('Proxy port')
            .addText((text) => text
                .setValue(String(this.plugin.settings.proxyPort))
                .onChange(async (value) => {
                    this.plugin.settings.proxyPort = parseInt(value, 10) || 3128;
                    await this.plugin.saveSettings();
                }));

        new obsidian.Setting(containerEl)
            .setName('Proxy username')
            .addText((text) => text
                .setValue(String(this.plugin.settings.username))
                .onChange(async (value) => {
                    this.plugin.settings.username = value.trim();
                    await this.plugin.saveSettings();
                }));

        new obsidian.Setting(containerEl)
            .setName('Proxy password')
            .setDesc('Stored in %APPDATA%\\obsidian\\corp-proxy-credentials.json (outside the vault).')
            .addText((text) => {
                text.inputEl.type = 'password';
                text.setValue(String(this.plugin.settings.password))
                    .onChange(async (value) => {
                        this.plugin.settings.password = value;
                        await this.plugin.saveSettings();
                    });
            });

        new obsidian.Setting(containerEl)
            .setName('Local relay port')
            .setDesc('Local port Obsidian connects to (default 3129; next free port is used if busy).')
            .addText((text) => text
                .setValue(String(this.plugin.settings.localPort))
                .onChange(async (value) => {
                    this.plugin.settings.localPort = parseInt(value, 10) || 3129;
                    await this.plugin.saveSettings();
                }));

        new obsidian.Setting(containerEl)
            .setName('Bypass rules')
            .setDesc('Chromium proxy bypass list. Default <local> keeps loopback/intranet direct.')
            .addText((text) => text
                .setValue(String(this.plugin.settings.bypassRules))
                .onChange(async (value) => {
                    this.plugin.settings.bypassRules = value;
                    await this.plugin.saveSettings();
                }));

        new obsidian.Setting(containerEl)
            .setName('Apply settings')
            .setDesc('Restarts the local relay and re-applies the proxy.')
            .addButton((btn) => btn.setButtonText('Apply').setCta().onClick(async () => {
                await this.plugin.applyProxy(true);
            }));
    }
}

module.exports = CorpProxyPlugin;
