"""Station Operations Console — local HTML dashboard, no external assets.

The host backend supplies PAGE.replace("__TOKEN__", local_session_token).
All server-management effects go through the local, token-authenticated JSON API.
"""

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Station Operations Console</title>
<style>
:root{color-scheme:dark;--bg:#101720;--surface:#192430;--surface2:#111b26;--border:#34465a;--text:#e6eef6;--muted:#a1b1c1;--green:#63d6b6;--amber:#f5c16c;--red:#eca399;--blue:#8ac6ff;--radius:10px}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:14px/1.4 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{padding:20px 28px;border-bottom:1px solid var(--border);background:var(--surface2);display:flex;gap:16px;align-items:center;justify-content:space-between}
h1,h2,h3,p{margin:0}h1{font-size:22px;font-weight:670;letter-spacing:.1px}h2{font-size:16px;margin-bottom:12px}h3{font-size:14px;margin-bottom:6px}small,.muted{color:var(--muted)}
.subhead{margin-top:4px;color:var(--muted);font-size:13px}
header .brand{display:flex;gap:12px;align-items:center}.mark{display:grid;place-items:center;height:39px;width:39px;border:1px solid #438477;border-radius:9px;background:#15423d;color:var(--green);font-size:17px;font-weight:bold}
button,input,select,textarea{font:inherit;color:var(--text)}
button{border:1px solid #52677b;border-radius:6px;background:#263748;padding:8px 12px;cursor:pointer;white-space:normal}
button:hover:not(:disabled){border-color:var(--green);background:#305064}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,a:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
button:disabled{opacity:.5;cursor:not-allowed}
button.primary{background:#18765f;border-color:#329982;color:#fff;font-weight:600}
button.danger{background:#482c30;border-color:#8b5760}
button.minor{background:var(--surface2)}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
nav{padding:0 26px;display:flex;gap:18px;border-bottom:1px solid var(--border);background:var(--surface2)}
nav button{background:none;border:none;border-radius:0;border-bottom:3px solid transparent;padding:12px 4px;color:var(--muted);font-weight:600}
nav button.active{color:var(--text);border-bottom-color:var(--green)}
.shell{max-width:1600px;margin:0 auto;padding:18px 24px;display:grid;grid-template-columns:300px minmax(0,1fr);gap:18px;align-items:start}
.panel{min-width:0;padding:16px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);margin-bottom:14px}
.row,.actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.actions{margin:9px 0 13px}
.stack{display:grid;gap:8px}
.profile-list button{width:100%;display:block;text-align:left;margin-bottom:7px;background:var(--surface2)}
.profile-list button.selected{background:#233f46;border-color:var(--green)}
.profile-list strong{display:block;overflow-wrap:anywhere}
.profile-list .meta{display:block;margin-top:4px;color:var(--muted);font-size:12px}
.pill{display:inline-block;border-radius:15px;border:1px solid var(--border);padding:3px 8px;font-size:11px;font-weight:600;letter-spacing:.25px;vertical-align:middle}
.ok{color:var(--green)}.warn{color:var(--amber)}.bad{color:var(--red)}.info{color:var(--blue)}
.pill.ok{background:#123a33;border-color:#2c7b68}.pill.warn{background:#49391e;border-color:#8a6d38}.pill.bad{background:#43252c;border-color:#875b65}
.banner{display:flex;justify-content:space-between;gap:10px;align-items:start;margin-bottom:12px}
.banner small{display:block;margin-top:3px;overflow-wrap:anywhere}
.banner h2{margin-bottom:0}
.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.metric{padding:10px 11px;min-width:0;border-radius:7px;background:var(--surface2);border:1px solid var(--border)}
.metric small{display:block;font-size:12px;color:var(--muted)}
.metric strong{display:block;font-size:15px;overflow-wrap:anywhere;margin-top:4px}
.stat{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid #304255}
.stat:last-child{border:0}.stat>span{overflow-wrap:anywhere}.stat>span:last-child{text-align:right}
label{color:var(--muted);display:block;font-size:12px;font-weight:550}
input,select,textarea{width:100%;background:var(--surface2);border:1px solid #46596e;border-radius:6px;padding:8px;margin:4px 0 10px;min-width:0}
input[type=checkbox]{width:auto;margin:0 7px 0 0;vertical-align:middle}
input[type=number]{appearance:auto}
textarea{min-height:70px;resize:vertical}
fieldset{border:0;margin:0;padding:0;min-width:0}legend{font-size:13px;color:var(--text);font-weight:650;margin:8px 0 10px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 12px}.wide{grid-column:1/-1}.twothirds{grid-column:span 2}
.checks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.hint{font-size:12px;color:var(--muted);margin:3px 0 10px}
.fieldgroup{border-top:1px solid var(--border);padding-top:12px;margin-top:10px}
#notice{border:1px solid var(--border);background:var(--surface2);border-radius:8px;padding:10px 12px;margin-bottom:14px;min-height:39px;white-space:pre-wrap;overflow-wrap:anywhere}
#notice.error{border-color:#8b5760;color:var(--red)}#notice.success{border-color:#347d70;color:var(--green)}
pre{white-space:pre-wrap;overflow-wrap:anywhere;overflow:auto;max-height:390px;margin:9px 0 0;background:#0e1722;border:1px solid var(--border);border-radius:7px;padding:12px;font:12px/1.45 ui-monospace,"Liberation Mono",monospace;color:#d0e0ee}
.progress-track{width:100%;height:7px;border-radius:5px;background:#29384a;overflow:hidden}.progress-bar{height:100%;background:var(--green)}
.cardgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:10px}
.project-card{border:1px solid var(--border);background:var(--surface2);padding:13px;border-radius:8px;min-width:0}
.project-card.chosen{border-color:var(--green)}
.project-card p{margin:7px 0;color:var(--muted);font-size:13px;overflow-wrap:anywhere}.project-card .row{margin-top:9px}
.job{margin-top:10px;padding:10px;border:1px solid var(--border);background:var(--surface2);border-radius:7px;overflow-wrap:anywhere}
.job .row{justify-content:space-between}
.job p{margin:5px 0;color:var(--muted);white-space:pre-wrap}
.empty{color:var(--muted);padding:10px 0}
[hidden]{display:none!important}
@media(max-width:1100px){.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.shell{grid-template-columns:250px minmax(0,1fr)}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){header{padding:13px 14px}nav{padding:0 14px;gap:13px}.shell{padding:12px;grid-template-columns:1fr}.cardgrid{grid-template-columns:1fr}.checks{grid-template-columns:1fr}.grid{grid-template-columns:1fr}.twothirds{grid-column:1/-1}h1{font-size:19px}}
.chartgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.chartcard{padding:11px;border:1px solid var(--border);background:var(--surface2);border-radius:8px;min-width:0}.chartcard h3{margin:0 0 5px}.chartcard canvas{display:block;width:100%;height:165px;background:#0c1420;border-radius:5px}.chartcard small{display:block;margin-top:6px;overflow-wrap:anywhere}
.commandgroup{border:1px solid var(--border);border-radius:8px;background:var(--surface2);padding:10px;margin:10px 0}.commandgroup>summary{font-weight:650;cursor:pointer;padding:7px}.commandcard{border-top:1px solid var(--border);padding:13px 8px;overflow-wrap:anywhere}.commandcard:first-of-type{margin-top:5px}.commandcard .banner{margin-bottom:6px}.commandcard p{margin:6px 0}.commandcard small{display:block;margin:5px 0}
@media(max-width:760px){.chartgrid{grid-template-columns:1fr}nav{flex-wrap:wrap;gap:8px}}
</style>
</head>
<body>
<header>
  <div class="brand"><div class="mark" aria-hidden="true">SO</div><div>
    <h1>Station Operations Console</h1>
    <div class="subhead">Local SS14, BYOND and OpenDream server management</div>
  </div></div>
  <div class="row"><span class="pill info" id="dashboard-status">Connecting</span><button id="refresh">Refresh</button></div>
</header>
<nav aria-label="Console views">
  <button id="nav-servers" class="active" data-view="servers">Servers</button>
  <button id="nav-projects" data-view="projects">Projects &amp; releases</button>
  <button id="nav-maps" data-view="maps">Maps</button>
  <button id="nav-backups" data-view="backups">Backup &amp; recovery</button>
  <button id="nav-access" data-view="access">Access control</button>
  <button id="nav-stats" data-view="stats">Statistics</button>
  <button id="nav-commands" data-view="commands">Commands</button>
  <button id="nav-operations" data-view="operations">Operations &amp; jobs</button>
  <button id="nav-activity" data-view="activity">Operator activity</button>
</nav>
<main class="shell">
  <aside>
    <section class="panel">
      <div class="banner"><h2>Server profiles</h2><button id="new-profile" class="minor">+ New</button></div>
      <div id="profiles" class="profile-list"><div class="empty">Loading profiles…</div></div>
    </section>
    <section class="panel">
      <h2>Host resources</h2>
      <div id="host"><div class="empty">Waiting for host metrics.</div></div>
      <div class="hint">CPU and network rates use consecutive samples. Missing values are not treated as zero.</div>
    </section>
    <section class="panel">
      <h2>Local game engines</h2>
      <div id="engines"><div class="empty">Detecting engines…</div></div>
      <button id="refresh-engines" class="minor">Refresh engine status</button>
    </section>
  </aside>
  <article>
    <div id="notice" role="status" aria-live="polite">Connecting to local console…</div>
    <section id="view-servers">
      <section class="panel">
        <div class="banner"><div><h2 id="profile-heading">Server overview</h2><small id="profile-version">Select a profile to begin.</small></div><span class="pill" id="profile-state">—</span></div>
        <div class="actions">
          <button id="start" class="primary">Host / Start</button>
          <button id="stop" class="danger">Stop</button>
          <button id="restart">Restart</button>
          <button id="build">Build</button>
          <button id="diagnostics" class="minor">Diagnostics</button>
          <button id="save" class="minor">Save profile</button>
          <a id="connect-link" hidden>Connect</a>
          <button id="copy-address" class="minor" hidden>Copy address</button>
        </div>
        <div id="live" class="metrics" aria-live="polite"></div>
        <div class="hint" id="profile-hint">Build and Host act on the saved profile. Status is observed independently of the command result.</div>
        <pre id="diagnostics-result" hidden aria-label="Server connectivity and configuration diagnostics"></pre>
        <details id="diagnostics-export-panel" hidden class="fieldgroup">
          <summary>Export a local diagnostics report</summary>
          <label>New absolute JSON output path<input id="diagnostics-destination" autocomplete="off" placeholder="/home/you/Downloads/station-diagnostics.json"></label>
          <div class="actions"><button id="diagnostics-export" disabled>Export diagnostics JSON</button></div>
          <p class="hint">The report is a separate local file. Existing files are not overwritten. Export does not upload or share the report.</p>
          <div id="diagnostics-export-result" role="status" aria-live="polite"></div>
        </details>
        <details id="fork-capability-panel" hidden class="fieldgroup">
          <summary>Engine and fork capabilities</summary>
          <div class="actions"><button id="fork-capability-refresh" class="minor">Read capability descriptors</button></div>
          <div id="fork-capability-status" class="hint">No capability descriptors loaded.</div>
          <div id="fork-capability-results"></div>
        </details>
      </section>
      <section class="panel" id="configuration">
        <h2>Profile configuration</h2>
        <form id="profile-form">
        <div class="grid">
          <label class="twothirds">Profile name<input id="name" autocomplete="off" placeholder="Example: Aster Reach — testing"></label>
          <label>Game engine<select id="engine"><option value="ss14">Space Station 14</option><option value="byond">BYOND / SS13</option><option value="opendream">OpenDream / SS13</option></select></label>
          <label class="wide">Detected installed runtime
            <select id="runtimes"><option value="">Choose an installed runtime</option></select>
          </label>
          <div class="wide row"><button type="button" id="load-runtime" class="minor">Use detected configuration</button><button type="button" id="scan-runtimes" class="minor">Rescan installed runtimes</button></div>
          <label class="wide">Runtime / installation directory<input id="runtime" autocomplete="off" placeholder="/path/to/installed/server"></label>
          <label class="wide">Save / data directory<input id="data" autocomplete="off" placeholder="/path/to/persistent/data"></label>
          <div class="wide hint">Keep each independent campaign in its own data directory. Selecting a profile does not copy, delete or reset a saved world.</div>
        </div>
        <fieldset id="generic-config" hidden class="fieldgroup"><legend>BYOND / OpenDream launch and build inputs</legend>
          <div class="grid">
            <label class="wide">Project or compiled entry (.dme, .dmb, .dll, .json)<input id="entry" autocomplete="off"></label>
            <label class="wide">Engine executable path<input id="executable" autocomplete="off" placeholder="DreamDaemon or the OpenDream executable"></label>
            <label class="wide">Additional engine arguments (quoted as needed)<textarea id="args" spellcheck="false"></textarea></label>
          </div>
          <small>Use an actual installed entry and executable. Enter argument text only, not a shell command. A source project is not necessarily built or hostable; available actions depend on the selected engine and its files.</small>
        </fieldset>
        <fieldset class="fieldgroup"><legend>Connection and resources</legend>
          <div class="grid">
            <label>Game port<input type="number" id="port" min="1" max="65535"></label>
            <label id="status-port-field">SS14 launcher / HTTP status port<input type="number" id="status_port" min="1" max="65535"></label>
            <label>Bind address<input id="bind" list="bind-options" placeholder="127.0.0.1"><datalist id="bind-options"><option value="127.0.0.1">Private to this computer</option><option value="0.0.0.0">All IPv4 interfaces</option></datalist></label>
            <label>CPU core limit (0 = unrestricted)<input type="number" id="cpus" min="0" step="1"></label>
            <label>RAM limit MiB (0 = unrestricted)<input type="number" id="memory" min="0" step="1"></label>
          </div>
          <label class="wide" style="margin:8px 0"><input type="checkbox" id="admin_control">Enable private local native administrator control on next start (supported runtimes only)</label>
          <label class="wide" style="margin:8px 0"><input type="checkbox" id="operator_control">Enable native operator actions and measured tick-rate feed on next start (supported runtimes only)</label>
          <small>This opt-in enables the console's typed native access-control operations where installed and supported. It is not a public administrator service. Port listening and recorded server status are local observations; the console does not configure your router, change firewall rules or prove Internet reachability.</small>
        </fieldset>
        <fieldset id="ss14-config" class="fieldgroup"><legend>SS14 start conditions</legend>
          <div class="grid">
            <label>Map prototype ID<input id="map" list="maps" autocomplete="off"><datalist id="maps"></datalist></label>
            <label>Game preset ID<input id="preset" autocomplete="off"></label>
            <label>Native authentication mode<select id="auth"><option value="1">1 — retain private default</option><option value="0">0 — native mode</option><option value="2">2 — native mode</option></select></label>
            <div class="wide row"><button id="scan-maps" class="minor" type="button">Read map prototypes</button><small id="maps-note"></small></div>
            <label class="wide">Advertised game connection (optional, udp://host:port)<input id="connect" placeholder="Blank uses configured local address"></label>
          </div>
          <div class="checks">
            <label><input type="checkbox" id="whitelist">Whitelist enabled</label>
            <label><input type="checkbox" id="advertise">Advertise on the SS14 hub</label>
            <label><input type="checkbox" id="persistence">Persistence enabled</label>
            <label><input type="checkbox" id="autosave">Autosave enabled</label>
            <label><input type="checkbox" id="pause">Pause when empty</label>
            <label><input type="checkbox" id="rotation">Map rotation</label>
          </div>
          <div class="hint">Map and preset IDs must exist in the selected runtime. Choosing a different start does not create a new saved world or bypass that server's normal admission requirements.</div>
        </fieldset>
        </form>
      </section>
      <section class="panel" id="portable-profile">
        <div class="banner"><div><h2>Portable profile settings</h2><small>Export sanitized settings or preview a local profile file without applying it.</small></div></div>
        <div class="fieldgroup">
          <h3>Export selected saved profile</h3>
          <p id="portable-export-profile" class="hint">Select a saved profile.</p>
          <label>New absolute JSON file<input id="portable-export-path" autocomplete="off" placeholder="/home/you/Downloads/server-settings.json"></label>
          <div class="actions"><button id="portable-export" disabled>Export portable profile</button></div>
          <p class="hint">Export excludes local runtime/save paths, executables, raw arguments, exact bind addresses, advertised connection strings and other unspecified fields. A new owner-private file is created; existing files are not overwritten.</p>
          <div id="portable-export-result" role="status" aria-live="polite"></div>
        </div>
        <div class="fieldgroup">
          <h3>Read-only import preview</h3>
          <label>Existing absolute JSON file<input id="portable-preview-path" autocomplete="off" placeholder="/home/you/Downloads/server-settings.json"></label>
          <div class="actions"><button id="portable-preview" disabled>Preview imported settings</button></div>
          <p class="hint">This reads an owner-private portable profile file. It does not create or change a server profile, copy a save, install a runtime or start a server. Choose local resources and review the settings manually.</p>
          <div id="portable-preview-result" role="status" aria-live="polite"></div>
        </div>
      </section>
      <section class="panel">
        <div class="banner"><div><h2>Selected server log</h2><small id="log-count">No log loaded.</small></div><div class="row"><button id="logs" class="minor">Refresh log</button><button id="copy-log" class="minor">Copy displayed</button><button id="download-log" class="minor">Download displayed</button></div></div>
        <div class="grid">
          <label class="twothirds">Filter text (case-insensitive)<input id="log-filter" placeholder="Find log lines…" autocomplete="off"></label>
          <label>Severity<select id="log-severity"><option value="all">Any severity</option><option value="trace">Trace / debug</option><option value="info">Info</option><option value="warn">Warning</option><option value="error">Error / fatal</option><option value="unknown">Unclassified</option></select></label>
        </div>
        <div class="row"><button id="log-clear-filter" class="minor">Clear filters</button><small>Only explicitly labeled severity is classified; all other lines remain unclassified.</small></div>
        <pre id="log" aria-label="Filtered server log">Select a profile and refresh its log.</pre>
      </section>
    </section>
    <section id="view-projects" hidden>
      <section class="panel">
        <div class="banner"><div><h2>Game projects</h2><small>Choose a supported project, then a concrete source or release.</small></div><button id="refresh-catalog" class="minor">Refresh catalogue</button></div>
        <div id="project-cards" class="cardgrid"><div class="empty">Loading catalogue…</div></div>
      </section>
      <section class="panel">
        <div class="banner"><div><h2 id="choice-heading">Release or source selection</h2><small id="choice-note">Select a project above.</small></div><button id="refresh-choices" class="minor" disabled>Refresh choices</button></div>
        <label>Available choice<select id="choice-select" disabled><option value="">No project selected</option></select></label>
        <div id="choice-details" class="empty">No choice selected.</div>
        <div class="actions"><button id="acquire" class="primary" disabled>Acquire selected release</button><button id="to-operations" class="minor">View progress</button></div>
        <small>Only the selected release or source is requested. Acquisition runs as a background job; download completion does not itself prove that the game is built or playable.</small>
      </section>
      <section class="panel"><h2>Acquisition and build activity</h2><div id="project-jobs"><div class="empty">No recorded jobs.</div></div></section>
    </section>
    <section id="view-maps" hidden>
      <section class="panel"><h2>Maps &amp; player tracking</h2>
      <div class="grid">
        <label class="twothirds">Server profile <select id="map-profile"></select></label>
        <label>Map source <select id="map-mode"><option value="live">Live server feed</option><option value="static">Installed map preview</option></select></label>
      </div>
      <p id="map-active" class="hint">No active map reported.</p>
      <div id="map-live-controls">
        <div class="row"><span id="live-map-status" class="pill">Waiting for live feed</span><button id="live-map-refresh">Refresh live map</button></div>
        <div class="grid">
          <label>Loaded map <select id="live-map-choice"></select></label>
          <label class="twothirds">Loaded grid <select id="live-grid-choice"></select></label>
        </div>
        <div class="row"><button id="live-overview" class="minor">Overview</button><button id="live-follow" class="primary">Follow selected player</button></div>
        <div class="grid">
          <label class="wide">Tracked players (use arrow keys to select) <select id="live-player-list" size="5" aria-label="Tracked players"></select></label>
        </div>
        <div class="row"><button id="live-player-prev" class="minor">Previous player</button><button id="live-player-next" class="minor">Next player</button><span id="live-player-info" class="muted" aria-live="polite">No tracked player selected.</span></div>
        <p class="hint">Live geometry and player positions come from the selected server's native feed. Follow centers the schematic on one reported position and automatically selects its grid. Unavailable or stale feeds do not display old tracking data.</p>
      </div>
      <div id="map-static-controls" hidden>
        <div class="row"><button id="map-scan">Scan installed maps</button><small>Installed files are previews; registered SS14 maps can be selected for the next start.</small></div>
        <div class="row"><label style="flex:1">Available map <select id="map-choice"></select></label><button id="map-preview-load">Preview</button><button id="map-use">Use for next start</button></div>
        <div class="row"><label style="flex:1">Grid / Z-level <select id="map-grid"></select></label></div>
        <p class="hint">Static file preview. Floor/turf geometry is decoded from the selected file and never shows live positions or changes.</p>
      </div>
      <div class="row"><button id="map-plus" aria-label="Zoom map in">Zoom +</button><button id="map-minus" aria-label="Zoom map out">Zoom −</button><button id="map-fit">Fit / Center</button></div>
      <p id="map-info" class="hint" aria-live="polite">Select a profile and source.</p>
      <div style="overflow:auto;max-height:75vh;border:1px solid #526274;border-radius:8px;background:#101622" id="map-scroll">
      <canvas id="map-canvas" width="1000" height="650" role="img" aria-label="Station overhead schematic" style="display:block;max-width:none"></canvas></div>
      <div id="map-legend" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:12px"></div>
      <p id="map-caption" class="hint">Schematic terrain and reported locations, not native sprite art. Choose the map-world overview or a loaded grid. World geometry is drawn only from reported transforms.</p>
      </section>
    </section>
    <section id="view-backups" hidden>
      <section class="panel">
        <div class="banner"><div><h2>Backup &amp; recovery</h2><small>Keep a stopped save as a separate recoverable checkpoint.</small></div><span id="backup-status" class="pill">Select a profile</span></div>
        <label>Server profile<select id="backup-profile"></select></label>
        <p class="hint" id="backup-source">Select an existing server profile.</p>
        <div class="fieldgroup">
          <h3>Create checkpoint</h3>
          <label>Checkpoint label (optional)<input id="backup-label" placeholder="Before playtest or new build" autocomplete="off"></label>
          <div class="actions"><button id="backup-create" class="primary" disabled>Create checkpoint</button><button id="backup-refresh" class="minor" disabled>Refresh backups</button></div>
          <p class="hint">Stop the selected instance first. A checkpoint is a copy of its saved data, not the live server process; wait for the background job to report success.</p>
        </div>
      </section>
      <section class="panel">
        <div class="banner"><div><h2>Retained backups</h2><small id="backup-list-status">Choose a profile to list its checkpoints.</small></div></div>
        <label>Choose a checkpoint<select id="backup-list" size="5" aria-label="Retained checkpoints"></select></label>
        <div id="backup-details" class="empty">No checkpoint selected.</div>
      </section>
      <section class="panel">
        <h2>Restore to a new save location</h2>
        <label>New absolute save directory<input id="restore-destination" autocomplete="off" placeholder="/path/to/new-save-directory"></label>
        <div class="actions"><button id="restore-suggest" class="minor" disabled>Suggest new directory</button><button id="restore-submit" class="primary" disabled>Restore selected checkpoint</button></div>
        <p class="hint">Choose a new, unused directory. The existing active save and the retained checkpoint are not overwritten. For SS14 and OpenDream, the console prepares a separate stopped profile using the restored save and available ports. BYOND restores only the separate data directory; review the engine's actual data layout before selecting that folder.</p>
      </section>
      <section class="panel" id="backup-retention">
        <div class="banner"><div><h2>Backup inventory &amp; retention</h2><small>Inspect, verify or pin individual checkpoints. Removal is never automatic.</small></div><button id="retention-refresh" class="minor">Refresh inventory</button></div>
        <div id="retention-capacity" class="metrics"></div>
        <div id="retention-inventory-status" class="hint">Choose a server profile.</div>
        <label>Inventory checkpoint<select id="retention-inventory" size="5" aria-label="Backup inventory" disabled></select></label>
        <div id="retention-detail" class="empty">No checkpoint selected.</div>
        <div class="actions"><button id="retention-verify" disabled>Verify full contents</button><button id="retention-pin" disabled>Pin selected checkpoint</button></div>
        <div id="retention-unknown" class="hint"></div>
        <hr>
        <div class="grid">
          <label>Keep at least this many newest backups<input id="retention-keep" type="number" min="1" max="1000" step="1" value="3"></label>
          <div class="row"><button id="retention-preview" disabled>Preview retention</button></div>
        </div>
        <p class="hint">Newest checkpoints and manual pins are protected. Invalid or unknown backups are retained. A preview is read-only and initially selects nothing.</p>
        <div id="retention-plan" class="empty">No retention preview yet.</div>
        <div class="actions"><button id="retention-apply" class="danger" disabled>Remove selected backups</button><span id="retention-selected" class="hint">No backups selected.</span></div>
        <p class="hint">Only checked backups in this exact preview can be removed. A changed backup or pin requires a fresh preview. This does not remove a live save or restore location.</p>
      </section>
      <section class="panel"><h2>Backup &amp; recovery jobs</h2><div id="backup-jobs"><div class="empty">No recorded backup or recovery jobs.</div></div></section>
    </section>
    <section id="view-access" hidden>
      <section class="panel">
        <div class="banner"><div><h2>Native access control</h2><small>Manage actual game whitelist and bans through the selected runtime’s private native adapter.</small></div><span class="pill" id="access-status">No selected profile</span></div>
        <label>Server profile<select id="access-profile"></select></label>
        <div class="row"><button id="access-refresh" class="minor">Refresh native state</button><button id="access-settings" class="minor">Open profile settings</button></div>
        <p id="access-note" class="hint" aria-live="polite">Choose a server profile. Native management is unavailable until the adapter reports readiness.</p>
        <label>Look up a specific native account (name or UUID)<input id="access-lookup" autocomplete="off" placeholder="Optional native account target"></label>
        <div class="row"><button id="access-lookup-go" class="minor">Look up account</button><button id="access-lookup-clear" class="minor">Clear lookup</button></div>
        <p class="hint">Without a complete native result, displayed lists cover only known connected or explicitly targeted accounts.</p>
      </section>
      <section class="panel">
        <div class="banner"><div><h2>Whitelist</h2><small id="whitelist-state">Native state unavailable.</small></div><div class="row"><button id="whitelist-enable">Enable whitelist</button><button id="whitelist-disable">Disable whitelist</button></div></div>
        <label>Native player name or UUID<input id="whitelist-target" autocomplete="off" placeholder="Enter a native player identity"></label>
        <div class="actions"><button id="whitelist-add" class="primary">Add to whitelist</button></div>
        <label>Reported whitelist entries<select id="whitelist-list" size="6" aria-label="Native whitelist entries"></select></label>
        <div id="whitelist-detail" class="hint">No entry selected.</div>
        <div class="actions"><button id="whitelist-more" class="minor">Load more whitelist</button><button id="whitelist-remove" class="danger">Remove selected entry</button></div>
      </section>
      <section class="panel">
        <div class="banner"><div><h2>Manual blacklist</h2><small id="blacklist-state">Native blacklist unavailable.</small></div></div>
        <p class="hint">The native manual blacklist is a separate access list, not the server's timed ban records. Blacklist entries have no reason or expiration field.</p>
        <label>Native player name or UUID<input id="blacklist-target" autocomplete="off" placeholder="Enter a native account identity"></label>
        <div class="actions"><button id="blacklist-add" class="primary">Add to blacklist</button></div>
        <label>Reported manual blacklist entries<select id="blacklist-list" size="6" aria-label="Native manual blacklist entries"></select></label>
        <div id="blacklist-detail" class="hint">No blacklist entry selected.</div>
        <div class="actions"><button id="blacklist-more" class="minor">Load more blacklist</button><button id="blacklist-remove" class="danger">Remove selected blacklist entry</button></div>
      </section>
      <section class="panel">
        <h2>Ban player</h2>
        <label>Native player name or UUID<input id="ban-target" autocomplete="off" placeholder="Enter a native player identity"></label>
        <label>Reason<input id="ban-reason" autocomplete="off" placeholder="Ban reason"></label>
        <label>Duration in minutes (blank = permanent)<input type="number" id="ban-duration" min="1" step="1" placeholder="Blank for permanent"></label>
        <button id="ban-submit" class="danger">Ban player</button>
        <p class="hint">This is a typed native ban request. It is not an unrestricted console command. Review the target and reason before applying.</p>
      </section>
      <section class="panel">
        <div class="banner"><div><h2>Reported native bans</h2><small id="ban-count">Native list unavailable.</small></div></div>
        <label>Select reported ban<select id="ban-list" size="6" aria-label="Native ban records"></select></label>
        <div id="ban-detail" class="empty">No ban selected.</div>
        <div class="actions"><button id="bans-more" class="minor">Load more bans</button><button id="ban-remove" class="primary">Unban selected player</button></div>
      </section>
    </section>
    <section id="view-stats" hidden>
      <section class="panel">
        <div class="banner"><div><h2>Live statistics</h2><small>Observed host and selected server history. Gaps remain visible; unavailable telemetry is never shown as zero.</small></div><span id="stats-status" class="pill">No data loaded</span></div>
        <div class="grid">
          <label class="twothirds">Server profile<select id="stats-profile"></select></label>
          <label>Time range<select id="stats-range"><option value="300">Last 5 minutes</option><option value="900" selected>Last 15 minutes</option><option value="3600">Last hour</option><option value="10800">Last 3 hours</option><option value="86400">Last 24 hours</option></select></label>
        </div>
        <div class="row"><button id="stats-refresh" class="minor">Refresh statistics</button><small id="stats-note">Waiting for the local sampler.</small></div>
        <p class="hint" id="stats-persistence">History persistence status not yet reported.</p>
        <div id="stats-sample-coverage" class="hint">No sample coverage reported.</div>
      </section>
      <section class="panel">
        <div class="banner"><div><h2>Export statistics CSV</h2><small>Export the currently selected profile and time range to a new local file.</small></div></div>
        <div class="grid">
          <label>Report view<select id="stats-export-view"><option value="history">Recorded sample history</option><option value="summary">Aggregate summary</option></select></label>
          <label class="wide">New absolute CSV path<input id="stats-export-destination" autocomplete="off" placeholder="/home/you/Downloads/station-statistics.csv"></label>
        </div>
        <p class="hint" id="stats-export-scope">No selected scope.</p>
        <div class="actions"><button id="stats-export" class="primary" disabled>Export CSV</button></div>
        <p class="hint">Local file only. Existing files are not overwritten. Missing telemetry is not replaced with zero. The exported row count and sample coverage are reported after completion.</p>
        <div id="stats-export-result" role="status" aria-live="polite"></div>
        <div id="stats-export-coverage"></div>
      </section>
      <section class="panel"><h2>Host resources over time</h2><div class="chartgrid">
        <div class="chartcard"><h3>Host CPU</h3><canvas id="graph-host-cpu" aria-label="Host CPU history" role="img"></canvas><small id="graph-host-cpu-note"></small></div>
        <div class="chartcard"><h3>Host RAM</h3><canvas id="graph-host-ram" aria-label="Host RAM usage history" role="img"></canvas><small id="graph-host-ram-note"></small></div>
        <div class="chartcard"><h3>Network receive</h3><canvas id="graph-host-rx" aria-label="Network download rate history" role="img"></canvas><small id="graph-host-rx-note"></small></div>
        <div class="chartcard"><h3>Network transmit</h3><canvas id="graph-host-tx" aria-label="Network upload rate history" role="img"></canvas><small id="graph-host-tx-note"></small></div>
        <div class="chartcard"><h3>Available disk</h3><canvas id="graph-host-disk" aria-label="Available disk history" role="img"></canvas><small id="graph-host-disk-note"></small></div>
      </div></section>
      <section class="panel"><h2>Selected server over time</h2><div class="chartgrid">
        <div class="chartcard"><h3>Process CPU</h3><canvas id="graph-instance-cpu" aria-label="Server process CPU history" role="img"></canvas><small id="graph-instance-cpu-note"></small></div>
        <div class="chartcard"><h3>Process RAM</h3><canvas id="graph-instance-ram" aria-label="Server process RAM history" role="img"></canvas><small id="graph-instance-ram-note"></small></div>
        <div class="chartcard"><h3>Players</h3><canvas id="graph-instance-players" aria-label="Reported player count history" role="img"></canvas><small id="graph-instance-players-note"></small></div>
        <div class="chartcard"><h3>Tick rate</h3><canvas id="graph-instance-tick" aria-label="Reported tick rate history" role="img"></canvas><small id="graph-instance-tick-note"></small></div>
        <div class="chartcard"><h3>Uptime</h3><canvas id="graph-instance-uptime" aria-label="Reported server uptime history" role="img"></canvas><small id="graph-instance-uptime-note"></small></div>
      </div><p class="hint">Player count and tick rate are available only if the selected engine supplies actual telemetry. No rate or count is assumed when the server is unavailable.</p></section>
    </section>
    <section id="view-commands" hidden>
      <section class="panel">
        <div class="banner"><div><h2>Common server commands</h2><small>Typed operations advertised by the selected engine and its available native adapter.</small></div><span id="command-status" class="pill">Choose a profile</span></div>
        <label>Server profile<select id="command-profile"></select></label>
        <div class="grid">
          <label>Filter command names and descriptions<input id="command-filter" autocomplete="off" placeholder="Example: restart, whitelist, status"></label>
          <label>Fork / project scope<select id="command-fork"><option value="">All reported scopes</option></select></label>
        </div>
        <p class="hint" id="command-fork-hint">The selected server still determines actual support. Fork-specific reference entries do not imply compatibility or permission.</p>
        <button id="command-refresh" class="minor">Refresh command catalogue</button>
        <p class="hint">Unsupported functions are shown as unavailable. Only listed, supported operations can be submitted; this is not a raw shell or unrestricted server console.</p>
      </section>
      <section class="panel"><h2>Command groups</h2><div id="command-groups"><div class="empty">No command records loaded.</div></div></section>
      <section class="panel"><h2>Most recent command result</h2><pre id="command-result">No command submitted.</pre></section>
    </section>
    <section id="view-activity" hidden>
      <section class="panel">
        <div class="banner"><div><h2>Operator activity</h2><small>Retained local operator action receipts, not game chat or console logs.</small></div><span id="activity-status" class="pill">Not loaded</span></div>
        <div class="grid">
          <label>Scope<select id="activity-profile"><option value="">All managed profiles</option></select></label>
          <label>Recent receipt limit<select id="activity-limit"><option value="50">50</option><option value="100" selected>100</option><option value="250">250</option><option value="500">500</option></select></label>
          <label>Operation<select id="activity-operation"><option value="">All operations</option></select></label>
          <label>Outcome<select id="activity-outcome"><option value="">All outcomes</option></select></label>
        </div>
        <div class="actions"><button id="activity-refresh">Refresh activity</button></div>
        <div id="activity-summary" class="metrics"></div>
        <p class="hint" id="activity-scope-note">Counts describe retained records only, not all-time operation statistics. Profile and job references are hashed.</p>
      </section>
      <section class="panel"><h2>Recent operator receipts</h2><div id="activity-events"><div class="empty">No activity loaded.</div></div></section>
    </section>
    <section id="view-operations" hidden>
      <section class="panel"><h2>Background jobs</h2><div class="hint">Acquisition, build and cleanup status is polled here without blocking the rest of the console.</div><div id="jobs"><div class="empty">No recorded jobs.</div></div></section>
      <section class="panel"><h2>Game and network services</h2><div id="services"></div></section>
      <section class="panel"><h2>Listening ports</h2><pre id="listeners">No data received.</pre></section>
      <section class="panel"><h2>Detected game processes</h2><pre id="processes">No data received.</pre></section>
      <section class="panel"><h2>Storage housekeeping</h2><p id="cleanup-policy" class="hint">Cleanup applies only the console's defined cleanup policy. It is a separate action and never runs automatically from this page.</p><button id="cleanup" class="danger">Run cleanup policy</button></section>
    </section>
  </article>
</main>
<script>
"use strict";
const E=id=>document.getElementById(id);
const state={profiles:{},instances:{},snapshot:{},runtimes:[],projects:[],choices:[],selected:"",selectedProject:"",choiceId:"",draft:false,dirty:false,formBase:{},profileBusy:false,acquireBusy:false,polling:false,activeView:"servers",engineBusy:false,catalogBusy:false,choiceRequest:0,logsByProfile:{},logPending:new Set(),diagnosticsPending:new Set()};
const strFields=["name","runtime","data","entry","executable","bind","map","preset","connect"];
const numberFields=["port","status_port","cpus","memory","auth"];
const boolFields=["whitelist","advertise","persistence","autosave","pause","rotation","admin_control","operator_control"];
const defaultProfile={name:"",engine:"ss14",runtime:"",data:"",entry:"",executable:"",args:[],port:12143,status_port:12143,bind:"127.0.0.1",map:"",preset:"",auth:1,whitelist:true,advertise:false,persistence:false,autosave:false,pause:false,rotation:false,connect:"",cpus:0,memory:0,admin_control:false,operator_control:false};
function el(tag,text,cls){const node=document.createElement(tag);if(text!==null&&text!==undefined)node.textContent=String(text);if(cls)node.className=cls;return node}
function own(o,k){return Object.prototype.hasOwnProperty.call(o||{},k)}
function filled(v){return v!==null&&v!==undefined&&v!==""}
function fmt(v,suffix=""){return filled(v)?String(v)+suffix:"—"}
function labelEngine(engine){const key=String(engine||"ss14").toLowerCase().replace(/[ _-]/g,"");return key==="ss14"||key==="spacestation14"?"SS14":key==="byond"||key==="ss13"?"BYOND":key==="opendream"?"OpenDream":String(engine)}
function engineKey(engine){const lbl=labelEngine(engine);return lbl==="SS14"?"ss14":lbl==="BYOND"?"byond":lbl==="OpenDream"?"opendream":String(engine||"ss14")}
function version(o){return o&&(o.version_label||o.version||o.release||o.tag||o.release_tag||o.commit||o.build_version)||""}
function channelLabel(o){return o&&o.stable===true?" · stable":o&&o.stable===false?" · non-stable":""}
function quoteArgument(v){const s=String(v);return s&&/^[A-Za-z0-9_./:@%+=,-]+$/.test(s)?s:"'"+s.replace(/'/g,"'\"'\"'")+"'"} 
function displayName(o,fallback="Unnamed"){return o&&(o.name||o.title||o.label||o.display_name||o.project_name)||fallback}
function array(v){if(Array.isArray(v))return v;if(v&&typeof v==="object")return Object.entries(v).map(([key,value])=>typeof value==="object"&&value!==null?Object.assign({id:key},value):{id:key,name:key,value});return []}
function object(v){if(Array.isArray(v))return Object.fromEntries(v.map((item,i)=>[item.key||item.id||item.profile_id||String(i),item]));return v&&typeof v==="object"?v:{}}
function notice(message,type=""){E("notice").textContent=String(message);E("notice").className=type}
function responseMessage(v,fallback){return v&&filled(v.message)?v.message:fallback}
async function api(action,payload={}){
 let response;
 try{response=await fetch("/api/"+action,{method:"POST",headers:{"Content-Type":"application/json","X-Aster-Token":"__TOKEN__"},body:JSON.stringify(payload),cache:"no-store"})}
 catch(error){throw Error("Local console unavailable: "+error.message)}
 let result;
 try{result=await response.json()}catch(error){throw Error("The console returned an unreadable response ("+response.status+").")}
 if(!response.ok||result.error)throw Error(result.error||result.message||("Request failed: "+response.status));
 return result;
}
function link(parent,url,label){
 try{
  const u=new URL(url);
  if(!["https:","http:"].includes(u.protocol))return;
  const a=el("a",label);a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";parent.append(a)
 }catch(_){}
}
function stats(target,rows){
 E(target).replaceChildren(...rows.map(([name,value])=>{
  const node=el("div",null,"stat"),nameNode=el("span",name),valueNode=el("span",value);node.append(nameNode,valueNode);return node
 }))
}
function metrics(target,rows){
 E(target).replaceChildren(...rows.map(([name,value])=>{
  const node=el("div",null,"metric");node.append(el("small",name),el("strong",value));return node
 }))
}
function normalize(p){return Object.assign({},defaultProfile,p||{},{engine:engineKey(p&&p.engine)})}
function showView(view){
 state.activeView=view;
 for(const name of ["servers","projects","maps","backups","access","stats","commands","operations","activity"]){E("view-"+name).hidden=name!==view;E("nav-"+name).classList.toggle("active",view===name)}
 if(view==="projects"&&!state.projects.length&&!state.catalogBusy)refreshCatalog();
 if(view==="operations")refresh();
 if(view==="maps"){mapProfiles();activateMapMode(false)}
 if(view==="backups"){backupProfiles();readBackups(true);readRetentionInventory(true)}
 if(view==="access"){accessProfiles();readAccess(true)}
 if(view==="stats"){statsProfiles();readMetrics(true)}
 if(view==="commands"){commandProfiles();readCommands(true)}
 if(view==="activity"){activityProfiles();readActivity(true)}
}
function fillForm(p){
 const value=normalize(p);state.formBase=Object.assign({},value);
 for(const key of strFields)E(key).value=value[key]??"";
 for(const key of numberFields)E(key).value=value[key]??defaultProfile[key];
 for(const key of boolFields)E(key).checked=Boolean(value[key]);
 E("engine").value=value.engine;
 const args=value.args;
 E("args").value=Array.isArray(args)?args.map(quoteArgument).join(" "):String(args||"");
 E("runtimes").value=value.runtime||"";
 updateEngineFields();
 E("maps").replaceChildren();E("maps-note").textContent="";
 state.dirty=false;
}
function currentForm(){
 const old=normalize(state.formBase);
 const p=Object.assign({},old);
 for(const key of strFields)p[key]=E(key).value.trim();
 for(const key of numberFields)p[key]=E(key).value===""?defaultProfile[key]:Number(E(key).value);
 for(const key of boolFields)p[key]=E(key).checked;
 const chosen=E("engine").value;p.engine=chosen;
 p.args=E("args").value.trim();
 return p;
}
function updateEngineFields(){
 const ss14=E("engine").value==="ss14";
 E("generic-config").hidden=false;E("ss14-config").hidden=!ss14;E("status-port-field").hidden=E("engine").value==="byond";
 E("load-runtime").disabled=!E("runtimes").value;
}
function selectProfile(key){
 if(!own(state.profiles,key))return;
 state.selected=key;state.draft=false;fillForm(state.profiles[key]);
 showProfileLog(key);E("diagnostics-result").hidden=true;
 renderProfiles();renderSelected();showView("servers");
 if(engineKey(state.profiles[key].engine)==="ss14")readMaps(false);
}
function newProfile(){
 state.selected="instance-"+Date.now().toString(36);state.draft=true;
 const p=Object.assign({},defaultProfile);
 p.name="New server";fillForm(p);state.dirty=true;
 showProfileLog("");E("diagnostics-result").hidden=true;
 renderProfiles();renderSelected();showView("servers");notice("Choose a game engine, installed runtime and a separate save/data directory, then save the profile.")
 E("name").focus();
}
function renderProfiles(){
 const nodes=Object.entries(state.profiles).map(([key,p])=>{
  const instance=state.instances[key]||{},b=el("button",null,"");
  b.classList.toggle("selected",key===state.selected);
  const line=el("strong",(instance.running||instance.pid?"● ":"○ ")+displayName(p,key));
  const v=version(p);b.append(line,el("span",labelEngine(p.engine)+(v?" · "+v:"")+channelLabel(p)+(p.port?" · "+p.port:""),"meta"));
  b.addEventListener("click",()=>selectProfile(key));return b
 });
 if(state.draft){const marker=el("button",null,"selected");marker.append(el("strong","○ "+(E("name").value||"New profile")),el("span","Unsaved profile","meta"));nodes.push(marker)}
 E("profiles").replaceChildren(...(nodes.length?nodes:[el("div","No saved profiles. Use New to add a server.","empty")]))
}
function currentInstance(){return state.instances[state.selected]||{}}
function isRunning(i){return Boolean(i.running||i.pid)}
function statusText(instance){
 const status=instance.status;
 if(!isRunning(instance))return ["STOPPED",""];
 if(instance.ambiguous)return ["MULTIPLE PROCESSES","warn"];
 if(status&&typeof status==="object")return ["ONLINE","ok"];
 if(instance.ready===true)return ["ONLINE","ok"];
 return ["RUNNING","ok"]
}
function address(profile){
 if(!profile||!profile.port)return "";
 const bind=profile.bind||"127.0.0.1";
 const host=bind==="0.0.0.0"?"127.0.0.1":bind;
 if(!/^[a-zA-Z0-9.-]+$/.test(host))return "";
 const port=engineKey(profile.engine)==="ss14"?profile.status_port||profile.port:profile.port;
 return host+":"+port;
}
function renderSelected(){
 const p=state.profiles[state.selected],i=currentInstance(),running=isRunning(i),available=Boolean(p),editing=available||state.draft;
 E("configuration").hidden=!editing;
 E("profile-heading").textContent=available?displayName(p,state.selected):state.draft?"New server profile":"Server overview";
 E("profile-version").textContent=available?labelEngine(p.engine)+" · "+(version(p)||"Version not reported")+channelLabel(p)+(state.dirty?" · Unsaved edits":""):state.draft?"Unsaved profile":"Select or create a profile.";
 const [status,statusClass]=available?statusText(i):["—",""];
 E("profile-state").textContent=status;E("profile-state").className="pill "+statusClass;
 E("start").disabled=state.profileBusy||!available||running||state.dirty;
 E("stop").disabled=state.profileBusy||!available||!running;
 E("restart").disabled=state.profileBusy||!available||!running||state.dirty;
 E("build").disabled=state.profileBusy||!available||running||state.dirty;
 E("save").disabled=state.profileBusy||!editing;
 E("diagnostics").disabled=!available||state.diagnosticsPending.has(state.selected);
 renderDiagnosticsTools();renderPortableControls();
 E("logs").disabled=!available||state.logPending.has(state.selected);
 const s=i.status&&typeof i.status==="object"?i.status:{};
 if(available){
  let listenUdp=own(i,"udp")?(i.udp?"Listening":"Not listening"):"—";
  let listenTcp=own(i,"tcp")?(i.tcp?"Listening":"Not listening"):"—";
  const ss14=engineKey(p.engine)==="ss14";
  metrics("live",[["Server process",status],["Players",fmt(s.players??i.players)],["Current map",fmt(s.map??i.map)],["Process ID",fmt(i.pid)],["Process CPU",fmt(i.cpu,"%")],["Process RAM",fmt(i.ram??i.rss_mib," MiB")],[ss14?"Game UDP":"UDP listener",listenUdp],[ss14?"Launcher/status TCP":"Game TCP",listenTcp],["Actual game port",fmt(i.actual_port??p.port)],["Actual status port",fmt(i.actual_status_port??p.status_port)]]);
 }else E("live").replaceChildren(el("div","No saved server selected.","empty"));
 const connection=p?address({...p,port:i.actual_port??p.port,status_port:i.actual_status_port??p.status_port}):address(p);
 E("copy-address").hidden=!connection;
 E("connect-link").hidden=!connection||engineKey(p.engine)==="opendream";
 if(connection&&engineKey(p.engine)!=="opendream"){
  E("connect-link").href=(engineKey(p.engine)==="ss14"?"ss14://":"byond://")+connection;
  E("connect-link").textContent="Connect "+connection;
 }
 E("copy-address").dataset.address=connection;
 E("profile-hint").textContent=state.dirty?"Save changes before starting, building or restarting. Stop the running server if necessary before editing its settings.":available&&running&&!filled(s.players)&&!filled(i.players)?"Process detected. Player count is unavailable until this engine exposes observed status.":"Build and Host act on the saved profile. Command success is not proof of completed startup.";
}
function renderHost(){
 const h=state.snapshot.host||{};
 const rows=[["Host CPU",fmt(h.cpu,"%")],["RAM",filled(h.ram_used)&&filled(h.ram_total)?h.ram_used+" / "+h.ram_total+" MiB":"—"],["Swap used",fmt(h.swap_used," MiB")],["Storage free",fmt(h.disk_free," GiB")],["Download",fmt(h.rx," KiB/s")],["Upload",fmt(h.tx," KiB/s")],["Local addresses",Array.isArray(h.ips)?h.ips.join(", "):fmt(h.ips)]];
 stats("host",rows);
 const service=state.snapshot.services||{},services=Array.isArray(service)?service.map(s=>[displayName(s,s.id||"Service"),fmt(s.status??s.state??s.value)]):Object.entries(service).map(([k,v])=>[k,typeof v==="object"?fmt(v.status??v.state):fmt(v)]);
 const gameServices=services.filter(([name])=>/^(?:user service manager|network-online\.target|NetworkManager\.service|systemd-resolved\.service)$/i.test(String(name))||/(^|[-_. ])(?:station|ss14|byond|dreamdaemon|opendream)(?:[-_. ]|$)/i.test(String(name)));
 stats("services",gameServices.length?gameServices:[["Services","No observations"]]);
 const listeners=state.snapshot.listeners;
 E("listeners").textContent=Array.isArray(listeners)?listeners.map(l=>typeof l==="string"?l:JSON.stringify(l)).join("\n")||"No listening ports reported.":typeof listeners==="string"?listeners:"No data received.";
 const processes=array(state.snapshot.processes).filter(p=>!/(^|[-_. ])lci(?:[-_. ]|$)/i.test(typeof p==="string"?p.split(/\s+/)[0]:String(p.name||p.engine||"")));
 E("processes").textContent=processes.length?processes.map(p=>typeof p==="string"?p:[fmt(p.pid),labelEngine(p.engine),p.name||p.entry||p.dll||"",p.data||p.runtime||"",p.port?"game :"+p.port:"",p.status_port?"status :"+p.status_port:""].filter(Boolean).join("  ")).join("\n"):"No matching game process reported.";
 if(filled(state.snapshot.cleanup_policy))E("cleanup-policy").textContent=typeof state.snapshot.cleanup_policy==="string"?state.snapshot.cleanup_policy:JSON.stringify(state.snapshot.cleanup_policy);
}
function jobStatus(j){return String(j.status||j.state||"unknown")}
function jobClass(s){s=s.toLowerCase();return ["completed","complete","success","succeeded","done"].includes(s)?"ok":["failed","error","cancelled","held"].includes(s)?"bad":["active","running","queued","pending","in_progress","downloading","building"].includes(s)?"warn":""}
function jobNodes(predicate=null){
 const jobs=array(state.snapshot.jobs).filter(j=>!predicate||predicate(j));
 if(!jobs.length)return [el("div","No recorded jobs.","empty")];
 return jobs.map((j,index)=>{
  const block=el("div",null,"job"),top=el("div",null,"row"),status=jobStatus(j);
  const name=j.label||j.name||j.action||j.type||j.kind||j.id||("Job "+(index+1));
  top.append(el("strong",name),el("span",status,"pill "+jobClass(status)));block.append(top);
  let description=j.message||j.error||j.detail||j.description||j.output;
  if(description)block.append(el("p",typeof description==="string"?description:JSON.stringify(description)));
  const progress=Number(j.percent??j.progress_percent??(typeof j.progress==="number"?j.progress:NaN));
  if(Number.isFinite(progress)&&progress>=0&&progress<=100){const track=el("div",null,"progress-track");track.setAttribute("role","progressbar");track.setAttribute("aria-label","Job progress");track.setAttribute("aria-valuenow",String(progress));const bar=el("div",null,"progress-bar");bar.style.width=progress+"%";track.append(bar);block.append(track,el("small",Math.round(progress)+"%"))}
  const versionLabel=version(j);
  const updated=j.updated_at||j.completed_at||j.started_at||j.created_at||"";
  if(versionLabel||updated)block.append(el("p",[versionLabel,updated].filter(Boolean).join(" · ")));
  if(filled(j.result)){const resultText=typeof j.result==="string"?j.result:JSON.stringify(j.result,null,2);block.append(el("pre",resultText))}
  if(filled(j.id))block.append(el("small","Job "+j.id));
  return block;
 });
}
function renderJobs(){E("jobs").replaceChildren(...jobNodes());E("project-jobs").replaceChildren(...jobNodes());renderBackupJobs()}
async function refresh(){
 if(state.polling)return;state.polling=true;
 try{
  const snapshot=await api("snapshot");
  state.snapshot=snapshot;state.profiles=object(snapshot.profiles);state.instances=object(snapshot.instances);
  const status=E("dashboard-status");status.textContent="Local console connected";status.className="pill ok";
  if(!state.selected&&!state.draft&&Object.keys(state.profiles).length){selectProfile(Object.keys(state.profiles).find(k=>isRunning(state.instances[k]||{}))||Object.keys(state.profiles)[0])}
  renderProfiles();renderSelected();renderHost();renderJobs();if(state.activeView==="maps")mapActive();if(state.activeView==="backups"){backupProfiles(false);renderBackupStatus();readBackups(false);renderRetentionStatus()}if(state.activeView==="access"){accessProfiles(false);renderAccessActions();readAccess(false)}if(state.activeView==="stats"){statsProfiles(false);readMetrics(false)}if(state.activeView==="commands"){commandProfiles(false);readCommands(false)}if(state.activeView==="activity"){activityProfiles();readActivity(false)}
 }catch(error){
  const status=E("dashboard-status");status.textContent="Connection interrupted";status.className="pill bad";
  if(state.snapshot.host===undefined)notice(error.message,"error");
 }finally{state.polling=false}
}
async function discover(){
 E("scan-runtimes").disabled=true;
 try{
  const result=await api("discover");state.runtimes=array(result.runtimes);
  const items=[new Option("Choose an installed runtime","")];
  for(const p of state.runtimes){
   const runtime=p.runtime||p.path||p.directory;
   if(!runtime)continue;
   const v=version(p);
   items.push(new Option(displayName(p,runtime.split("/").filter(Boolean).pop()||"Installed runtime")+" · "+labelEngine(p.engine)+(v?" · "+v:"")+channelLabel(p),runtime));
  }
  E("runtimes").replaceChildren(...items);
  const saved=E("runtime").value;E("runtimes").value=saved;
  updateEngineFields();
 }catch(error){notice("Runtime detection: "+error.message,"error")}
 finally{E("scan-runtimes").disabled=false}
}
function useRuntime(){
 if(!state.selected)newProfile();
 const runtime=E("runtimes").value;
 const detected=state.runtimes.find(p=>(p.runtime||p.path||p.directory)===runtime);
 if(!detected)return;
 const form=currentForm(),newValue=Object.assign({},form,detected,{runtime,engine:engineKey(detected.engine||form.engine)});
 if(!detected.name)newValue.name=form.name;
 if(state.draft&&form.data&&!detected.data)newValue.data=form.data;
 fillForm(newValue);state.dirty=true;renderProfiles();renderSelected();
 notice("Detected configuration loaded into the editor. Review the data directory and ports before saving.");
 if(engineKey(newValue.engine)==="ss14")readMaps(false)
}
async function readMaps(report=true){
 if(E("engine").value!=="ss14"||!E("runtime").value.trim())return;
 E("scan-maps").disabled=true;
 try{
  const requestRuntime=E("runtime").value;
  const result=await api("maps",{profile:currentForm()});
  if(E("runtime").value!==requestRuntime)return;
  const maps=array(result.maps).map(m=>typeof m==="string"?m:m.id||m.name||m.map).filter(Boolean);
  E("maps").replaceChildren(...maps.map(m=>new Option(String(m),String(m))));
  E("maps-note").textContent=maps.length?maps.length+" available map IDs":"No map IDs reported";
  if(report)notice(maps.length?maps.length+" map IDs read from the selected runtime.":"No map IDs reported; verify the runtime path.");
 }catch(error){E("maps-note").textContent="Map scan unavailable";if(report)notice(error.message,"error")}
 finally{E("scan-maps").disabled=false}
}
async function profileAction(action){
 if(state.profileBusy||!state.selected)return;
 const key=state.selected;state.profileBusy=true;renderSelected();
 try{
  if(action==="save"){
   const profile=currentForm();if(!profile.name)throw Error("Enter a profile name before saving.");
   if(!profile.runtime)throw Error("Select or enter the installed runtime directory.");
   if(!profile.data)throw Error("Enter the correct save/data directory.");
   const result=await api("save",{key,profile});
   state.profiles[key]=result.profile||profile;
   if(state.selected===key){state.draft=false;fillForm(state.profiles[key])}
   notice(responseMessage(result,"Profile saved."),"success");
  }else{
   if(!state.profiles[key])throw Error("Save a profile first.");
   if(state.dirty&&action!=="stop")throw Error("Save configuration changes first.");
   const result=await api(action,{key});
   if(action==="logs"){const value=result.log??result.text??result.output??"No log data returned.";E("log").textContent=Array.isArray(value)?value.join("\n"):String(value)}
   else notice(responseMessage(result,action+" request accepted."),"success");
  }
  await refresh()
 }catch(error){notice(error.message,"error")}
 finally{state.profileBusy=false;renderProfiles();renderSelected()}
}
async function engineStatus(){
 if(state.engineBusy)return;state.engineBusy=true;E("refresh-engines").disabled=true;
 try{
  const result=await api("engine_status"),engines=array(result.engines);
  const nodes=engines.map(e=>{
   const node=el("div",null,"stat");const left=el("span",labelEngine(e.engine||e.id||e.name)),right=el("span",null);
   const installed=e.installed??e.available??e.present;
   const status=e.status||e.state||e.value||(installed===true?"Detected":installed===false?"Not installed":"Unknown");
   right.append(el("span",status,installed===true?"ok":installed===false?"warn":""));
   const v=version(e);if(v)right.append(el("small"," · "+v));
   if(e.path||e.executable){right.append(el("small"," "+(e.path||e.executable)))}
   node.append(left,right);return node;
  });
  E("engines").replaceChildren(...(nodes.length?nodes:[el("div","No engine records returned.","empty")]));
 }catch(error){E("engines").replaceChildren(el("div",error.message,"empty"))}
 finally{state.engineBusy=false;E("refresh-engines").disabled=false}
}
function projectId(p){return p.id||p.project_id||p.key||""}
function choiceId(c){return c.id||c.choice_id||c.key||c.tag||""}
function renderCatalog(){
 const cards=state.projects.map(p=>{
  const id=projectId(p),card=el("div",null,"project-card"+(id===state.selectedProject?" chosen":""));
  card.append(el("h3",displayName(p,id||"Project")),el("span",labelEngine(p.engine),"pill info"));
  if(p.description||p.summary||p.notes)card.append(el("p",p.description||p.summary||p.notes));
  const v=version(p);if(v)card.append(el("p","Known version: "+v+channelLabel(p)));
  const row=el("div",null,"row");
  const select=el("button","View releases","minor");select.disabled=!id;select.addEventListener("click",()=>chooseProject(id));row.append(select);
  link(row,p.source_url||p.repository_url||p.repo_url||p.repository||p.url,"Source");link(row,p.wiki_url||p.wiki||p.docs_url||p.docs,"Wiki / docs");link(row,p.downloads_url,"Official downloads");link(row,p.build_docs_url||p.build_url,"Build guide");link(row,p.config_docs_url||p.config_url,"Configuration");link(row,p.map_docs_url,"Map guide");link(row,p.engine_downloads_url,"Engine download");link(row,p.compatibility_url,"Compatibility");
  card.append(row);return card;
 });
 E("project-cards").replaceChildren(...(cards.length?cards:[el("div","No project records returned.","empty")]))
}
async function refreshCatalog(){
 if(state.catalogBusy)return;state.catalogBusy=true;E("refresh-catalog").disabled=true;
 try{
  const result=await api("catalog");state.projects=array(result.projects);renderCatalog()
 }catch(error){E("project-cards").replaceChildren(el("div",error.message,"empty"));notice(error.message,"error")}
 finally{state.catalogBusy=false;E("refresh-catalog").disabled=false}
}
function describeChoice(){
 const selected=state.choices.find(c=>String(choiceId(c))===E("choice-select").value);
 state.choiceId=selected?choiceId(selected):"";
 const target=E("choice-details");
 if(!selected){target.replaceChildren(el("p","No release/source choice selected.","empty"));E("acquire").disabled=true;return}
 const title=displayName(selected,state.choiceId);
 const lines=[["Choice",title],["Version / revision",fmt(version(selected))],["Kind",fmt(selected.kind||selected.type)],["Size",fmt(selected.size_label||selected.size)]];
 if(selected.asset_name)lines.push(["Asset",selected.asset_name]);
 if(selected.description||selected.notes)lines.push(["Details",selected.description||selected.notes]);
 target.replaceChildren(...lines.map(([n,v])=>{let row=el("div",null,"stat");row.append(el("span",n),el("span",v));return row}));
 const links=el("div",null,"row");link(links,selected.url||selected.release_url||selected.source_url,"Release/source details");target.append(links);
 E("acquire").disabled=state.acquireBusy||!state.selectedProject||!state.choiceId;
}
async function chooseProject(id){
 state.selectedProject=id;state.choices=[];state.choiceId="";renderCatalog();
 const project=state.projects.find(p=>String(projectId(p))===String(id));
 E("choice-heading").textContent=project?displayName(project,id)+" · release selection":"Release selection";
 E("choice-note").textContent="Reading available choices…";E("choice-select").disabled=true;E("acquire").disabled=true;E("refresh-choices").disabled=false;
 E("choice-select").replaceChildren(new Option("Loading choices…",""));
 const request=++state.choiceRequest;
 try{
  const result=await api("choices",{project_id:id});
  if(request!==state.choiceRequest)return;
  state.choices=array(result.choices);
  const items=[new Option("Choose a release or source","")];
  for(const c of state.choices){
   const value=choiceId(c);if(!value)continue;
   const v=version(c);items.push(new Option(displayName(c,value)+(v?" · "+v:""),value));
  }
  E("choice-select").replaceChildren(...items);E("choice-select").disabled=items.length<=1;
  E("choice-note").textContent=items.length>1?(items.length-1)+" choices available. Select a specific revision.":"No available release/source choices reported.";
  describeChoice()
 }catch(error){
  if(request!==state.choiceRequest)return;
  E("choice-select").replaceChildren(new Option("Choice lookup failed",""));E("choice-note").textContent=error.message;describeChoice()
 }
}
async function acquire(){
 if(state.acquireBusy||!state.selectedProject||!state.choiceId)return;
 state.acquireBusy=true;E("acquire").disabled=true;
 const project_id=state.selectedProject,choice_id=state.choiceId;
 try{
  const result=await api("acquire",{project_id,choice_id});
  notice(responseMessage(result,"Acquisition request submitted; see background jobs."),"success");
  refresh()
 }catch(error){notice(error.message,"error")}
 finally{state.acquireBusy=false;describeChoice()}
}
async function cleanup(){
 const button=E("cleanup");button.disabled=true;
 try{const result=await api("cleanup",{});notice(responseMessage(result,"Cleanup request submitted."),"success");refresh()}
 catch(error){notice(error.message,"error")}
 finally{button.disabled=false}
}
async function copy(value){
 if(!value)return;
 try{await navigator.clipboard.writeText(value);notice("Copied to clipboard.","success")}
 catch(_){notice("Clipboard unavailable. Copy this value manually:\n"+value)}
}

// A log's raw text and filters belong to its saved profile, not the selected tab.
function logRecord(key){
 if(!key)return null;
 if(!own(state.logsByProfile,key))state.logsByProfile[key]={raw:null,filter:"",severity:"all"};
 return state.logsByProfile[key];
}
function logSeverity(line){
 const str=String(line),patterns=[
  /\[\s*(trace|trc|debug|dbg|information|info|inf|notice|warning|warn|wrn|error|err|critical|crit|crt|fatal|ftl)\s*\]/i,
  /(?:^|\s)(?:level|severity)\s*=\s*["']?(trace|trc|debug|dbg|information|info|inf|notice|warning|warn|wrn|error|err|critical|crit|crt|fatal|ftl)\b/i,
  /(?:^|\s)(trace|trc|debug|dbg|information|info|inf|notice|warning|warn|wrn|error|err|critical|crit|crt|fatal|ftl)\s*[:|]/i
 ];
 let token="";
 for(const pattern of patterns){const match=str.match(pattern);if(match){token=match[1].toLowerCase();break}}
 if(["trace","trc","debug","dbg"].includes(token))return "trace";
 if(["information","info","inf","notice"].includes(token))return "info";
 if(["warning","warn","wrn"].includes(token))return "warn";
 if(["error","err","critical","crit","crt","fatal","ftl"].includes(token)||/^\s*runtime error\s*:/i.test(str))return "error";
 return "unknown";
}
function filterLog(record){
 if(!record||record.raw===null)return {text:"",shown:0,total:0};
 const raw=record.raw,lines=raw===""?[]:raw.split(/\r?\n/);
 if(lines.length&&lines[lines.length-1]==="")lines.pop();
 const query=String(record.filter||"").toLowerCase(),severity=record.severity||"all";
 const display=lines.filter(line=>(!query||line.toLowerCase().includes(query))&&(severity==="all"||logSeverity(line)===severity));
 return {text:!query&&severity==="all"?raw:display.join("\n"),shown:display.length,total:lines.length};
}
function displayedLog(){return filterLog(logRecord(state.selected)).text}
function showProfileLog(key){
 const record=logRecord(key);
 E("log-filter").value=record?.filter||"";
 E("log-severity").value=record?.severity||"all";
 E("log-filter").disabled=!key;E("log-severity").disabled=!key;E("log-clear-filter").disabled=!key;
 renderProfileLog(key);
}
function renderProfileLog(key=state.selected){
 const record=logRecord(key),result=filterLog(record);
 E("log").textContent=record?.raw!==null&&record?.raw!==undefined?(result.text||"(No matching log lines.)"):key?"Refresh this profile's log.":"Save or select a profile before reading its log.";
 E("log-count").textContent=record?.raw!==null&&record?.raw!==undefined?result.shown+" of "+result.total+" lines shown":"No log loaded.";
 E("copy-log").disabled=!record||record.raw===null||!result.text;
 E("download-log").disabled=!record||record.raw===null||!result.text;
 E("logs").disabled=!own(state.profiles,key)||state.logPending.has(key);
}
function updateLogFilter(){
 const record=logRecord(state.selected);if(!record)return;
 record.filter=E("log-filter").value;record.severity=E("log-severity").value;
 renderProfileLog(state.selected);
}
async function fetchProfileLog(){
 const key=state.selected;if(!own(state.profiles,key)||state.logPending.has(key))return;
 state.logPending.add(key);renderProfileLog(key);
 try{
  const result=await api("logs",{key}),value=result.log??result.text??result.output??"";
  const record=logRecord(key);record.raw=Array.isArray(value)?value.join("\n"):String(value);
  if(state.selected===key)renderProfileLog(key);
 }catch(error){
  if(state.selected===key)notice(error.message,"error");
 }finally{
  state.logPending.delete(key);if(state.selected===key)renderProfileLog(key);
 }
}
// Portable profiles are a closed metadata schema, not a settings application
// shortcut. Preview never feeds fillForm, save, launch or any native command.
const portableState={key:"",exportPending:false,previewPending:false,exportRequest:0,previewRequest:0};
const portableSchema="station-console-portable-profile.v1";
const portableFlagLabels={whitelist:"Whitelist",advertise:"Public hub advertising",persistence:"Persistence",autosave:"Autosave",pause:"Pause when empty",rotation:"Map rotation",admin_control:"Private native administrator control",operator_control:"Native operator control"};
const portableChoices={"select-runtime":"Choose an installed local runtime / executable.","select-data-directory":"Choose the local save/data directory.","select-local-bind":"Choose this computer's actual bind address.","review-auth-and-public-exposure":"Review authentication, advertised access and public exposure.","verify-local-map-and-preset":"Verify the map and preset IDs exist in the chosen local runtime.","review-local-control-authority":"Review native administrator and operator control authority before enabling it."};
function renderPortableControls(){
 const key=state.selected,p=state.profiles[key];
 if(key!==portableState.key){portableState.key=key;portableState.exportRequest++;portableState.exportPending=false;E("portable-export-path").value="";E("portable-export-result").replaceChildren()}
 E("portable-export-profile").textContent=p?"Saved profile: "+displayName(p,key)+(state.dirty?" · Unsaved form edits are not included.":""):"Select a saved profile. Import preview does not require one.";
 E("portable-export").disabled=!p||portableState.exportPending||!explicitDiagnosticPath(E("portable-export-path").value);
 E("portable-export-path").disabled=portableState.exportPending;
 E("portable-preview").disabled=portableState.previewPending||!explicitDiagnosticPath(E("portable-preview-path").value);
 E("portable-preview-path").disabled=portableState.previewPending;
}
function portableSettingRows(profile){
 if(!profile||typeof profile!=="object"||!["ss14","byond","opendream"].includes(profile.engine))return [];
 const rows=[["Engine",labelEngine(profile.engine)]],num=(key,label,min,max,integer=true)=>{
  const value=profile[key];if(typeof value==="number"&&Number.isFinite(value)&&(!integer||Number.isSafeInteger(value))&&value>=min&&value<=max)rows.push([label,String(value)]);
 };
 num("port","Game port",1,65535);num("status_port","Status port",1,65535);num("memory","RAM limit (MiB; 0 unrestricted)",0,1048576);num("cpus","CPU limit (0 unrestricted)",0,4096,false);
 if(profile.engine==="ss14"&&[0,1,2].includes(profile.auth))rows.push(["Native authentication mode",String(profile.auth)]);
 if(["loopback","wildcard","specific","unknown"].includes(profile.bind_scope))rows.push(["Bind scope only",profile.bind_scope]);
 for(const [key,label] of Object.entries(portableFlagLabels))if(typeof profile[key]==="boolean")rows.push([label,profile[key]?"Requested on":"Requested off"]);
 for(const [key,label] of [["map","Map prototype"],["preset","Game preset"]])if(typeof profile[key]==="string"&&/^[A-Za-z][A-Za-z0-9_-]{0,95}$/.test(profile[key]))rows.push([label,profile[key]]);
 return rows;
}
function portableReceipt(result,destination){
 return result&&result.status==="exported"&&result.schema===portableSchema&&explicitDiagnosticPath(result.path)===destination&&Number.isSafeInteger(result.bytes)&&result.bytes>=0&&result.bytes<=16384;
}
function renderPortablePreview(result){
 const target=E("portable-preview-result");target.replaceChildren();
 const rows=portableSettingRows(result?.profile);
 if(result?.schema!==portableSchema||result.status!=="preview-only"||result.saved!==false||result.started!==false||!Array.isArray(result.required_local_choices)||!rows.length){
  target.append(el("p","No valid read-only portable profile preview was reported. Nothing was applied by this interface.","warn"));return;
 }
 target.append(el("p","Preview only · not saved · not started.","ok"));
 for(const [label,value] of rows){const div=el("div",null,"stat");div.append(el("span",label),el("span",value));target.append(div)}
 target.append(el("h3","Local choices still required"));
 const local=result.required_local_choices.filter(code=>typeof code==="string"&&own(portableChoices,code));
 if(local.length){const list=el("ul");for(const code of local)list.append(el("li",portableChoices[code]));target.append(list)}
 if(result.required_local_choices.some(code=>typeof code!=="string"||!own(portableChoices,code)))target.append(el("p","Additional local review requirements were reported; inspect the source file and settings manually."));
 target.append(el("p","No automatic apply action is available. Use the ordinary profile settings to configure a new or existing server after review.","hint"));
}
async function exportPortableProfile(){
 const key=portableState.key,destination=explicitDiagnosticPath(E("portable-export-path").value);
 if(!state.profiles[key]||!destination||portableState.exportPending)return;
 const n=++portableState.exportRequest;portableState.exportPending=true;renderPortableControls();
 E("portable-export-result").textContent="Exporting saved portable settings…";
 try{
  const result=await api("profile_export",{key,destination});
  if(n!==portableState.exportRequest||key!==portableState.key)return;
  const target=E("portable-export-result");target.replaceChildren();
  if(!portableReceipt(result,destination)){target.append(el("p","No matching export receipt was reported. Check the destination before retrying.","warn"));return}
  target.append(el("p","Portable profile exported locally.","ok"));
  for(const [label,value] of [["Path",result.path],["Schema",result.schema],["Size",byteLabel(result.bytes)]]){const div=el("div",null,"stat");div.append(el("span",label),el("span",value));target.append(div)}
 }catch(error){if(n===portableState.exportRequest)E("portable-export-result").textContent=error.message}
 finally{if(n===portableState.exportRequest){portableState.exportPending=false;renderPortableControls()}}
}
async function previewPortableProfile(){
 const source=explicitDiagnosticPath(E("portable-preview-path").value);
 if(!source||portableState.previewPending)return;
 const n=++portableState.previewRequest;portableState.previewPending=true;renderPortableControls();
 E("portable-preview-result").textContent="Reading portable profile metadata…";
 try{
  const result=await api("profile_import_preview",{source});
  if(n!==portableState.previewRequest)return;
  renderPortablePreview(result);
 }catch(error){if(n===portableState.previewRequest)E("portable-preview-result").textContent=error.message}
 finally{if(n===portableState.previewRequest){portableState.previewPending=false;renderPortableControls()}}
}
E("portable-export-path").addEventListener("input",()=>{E("portable-export-result").replaceChildren();renderPortableControls()});
E("portable-preview-path").addEventListener("input",()=>{E("portable-preview-result").replaceChildren();renderPortableControls()});
E("portable-export").addEventListener("click",exportPortableProfile);
E("portable-preview").addEventListener("click",previewPortableProfile);

const diagnosticTools={key:"",destination:"",pending:false,request:0,receipt:null,capabilityPending:false,capabilityRequest:0,capabilities:null};
function explicitDiagnosticPath(raw){
 const value=String(raw||"").trim();
 if(!value.startsWith("/")||!value.endsWith(".json")||value.length>4096||/[\u0000-\u001f\u007f]/.test(value)||value.split("/").some(part=>part===".."||part==="."))return "";
 const parts=value.split("/").filter(Boolean);
 return parts.length&&parts[parts.length-1]!==".json"?"/"+parts.join("/"):"";
}
function renderDiagnosticsTools(){
 const key=state.selected,p=state.profiles[key];
 E("diagnostics-export-panel").hidden=!p;E("fork-capability-panel").hidden=!p;
 if(key!==diagnosticTools.key){
  diagnosticTools.key=key;diagnosticTools.request++;diagnosticTools.capabilityRequest++;diagnosticTools.pending=false;diagnosticTools.capabilityPending=false;diagnosticTools.receipt=null;diagnosticTools.capabilities=null;
  E("diagnostics-destination").value="";E("diagnostics-export-result").replaceChildren();E("diagnostics-export-panel").open=false;
  E("fork-capability-panel").open=false;E("fork-capability-results").replaceChildren();E("fork-capability-status").textContent="No capability descriptors loaded.";
 }
 E("diagnostics-export").disabled=!p||diagnosticTools.pending||!explicitDiagnosticPath(E("diagnostics-destination").value);
 E("diagnostics-destination").disabled=!p||diagnosticTools.pending;
 E("fork-capability-refresh").disabled=!p||diagnosticTools.capabilityPending;
}
function showDiagnosticsExport(result,destination){
 const wrap=E("diagnostics-export-result");wrap.replaceChildren();
 if(!result||typeof result!=="object"){wrap.append(el("p","No export receipt was reported.","warn"));return}
 const receipt=result.receipt&&typeof result.receipt==="object"?result.receipt:result;
 const actual=receipt.destination??receipt.path??receipt.file;
 if(typeof actual!=="string"||explicitDiagnosticPath(actual)!==destination){wrap.append(el("p","Export returned no matching destination receipt. Check the local directory before retrying.","warn"));return}
 if(receipt.status!=="exported"||typeof receipt.schema!=="string"||!Number.isSafeInteger(receipt.bytes)||receipt.bytes<0){wrap.append(el("p","Export was not reported complete.","warn"));return}
 wrap.append(el("p","Local export receipt reported.","ok"));
 const rows=[["Destination",actual],["Status",receipt.status],["Schema",receipt.schema],["Size",receipt.bytes]];
 for(const [name,val] of rows)if(typeof val==="string"||typeof val==="number"){const div=el("div",null,"stat");div.append(el("span",name),el("span",name==="Size"&&typeof val==="number"?byteLabel(val):String(val)));wrap.append(div)}
}
async function exportDiagnostics(){
 const key=diagnosticTools.key,destination=explicitDiagnosticPath(E("diagnostics-destination").value);
 if(!key||!state.profiles[key]||!destination||diagnosticTools.pending)return;
 const n=++diagnosticTools.request;diagnosticTools.pending=true;renderDiagnosticsTools();
 E("diagnostics-export-result").textContent="Preparing local diagnostics export…";
 try{
  const result=await api("diagnostics_export",{key,destination});
  if(n!==diagnosticTools.request||key!==diagnosticTools.key)return;
  diagnosticTools.receipt=result;showDiagnosticsExport(result,destination);
 }catch(error){if(n===diagnosticTools.request)E("diagnostics-export-result").textContent=error.message}
 finally{if(n===diagnosticTools.request){diagnosticTools.pending=false;renderDiagnosticsTools()}}
}
E("diagnostics-destination").addEventListener("input",()=>{E("diagnostics-export-result").replaceChildren();renderDiagnosticsTools()});
E("diagnostics-export").addEventListener("click",exportDiagnostics);

function capabilityText(value){
 if(typeof value==="string")return value;
 if(typeof value==="boolean")return value?"Yes":"No";
 if(typeof value==="number"&&Number.isFinite(value))return String(value);
 if(Array.isArray(value))return value.filter(v=>typeof v==="string").join(", ");
 return "";
}
function addCapabilityField(parent,label,value){
 const content=capabilityText(value);if(!content)return;
 const item=el("div",null,"stat");item.append(el("span",label),el("span",content));parent.append(item);
}
function capabilityEvidence(parent,label,rows){
 if(!Array.isArray(rows)||!rows.length)return;
 const list=el("div",null,"fieldgroup");list.append(el("small",label));
 for(const entry of rows){
  if(!entry||typeof entry!=="object"||typeof entry.url!=="string")continue;
  const line=el("div",null,"row");link(line,entry.url,"Source reference");
  const pins=[typeof entry.revision==="string"?"Revision "+entry.revision:"",typeof entry.blob_sha==="string"?"Blob "+entry.blob_sha:""].filter(Boolean);
  if(pins.length)line.append(el("small",pins.join(" · ")));list.append(line);
 }
 parent.append(list);
}
function descriptorList(result){
 const raw=result?.descriptors??result?.forks??result?.FORK_DESCRIPTORS??result;
 return Array.isArray(raw)?raw:raw&&typeof raw==="object"?Object.entries(raw).filter(([,value])=>value&&typeof value==="object"&&typeof value.id==="string"&&typeof value.engine==="string").map(([,value])=>value):[];
}
function renderForkCapabilities(result){
 const wrap=E("fork-capability-results");wrap.replaceChildren();
 const rows=descriptorList(result).filter(r=>r&&typeof r==="object"&&typeof r.id==="string"&&typeof r.engine==="string");
 if(!rows.length){E("fork-capability-status").textContent="No capability descriptors reported. Actual availability is unknown.";return}
 E("fork-capability-status").textContent=rows.length+" source descriptor(s). None of these descriptors alone verifies support in this installed runtime.";
 for(const row of rows){
  const card=el("details",null,"commandgroup");
  card.append(el("summary",(capabilityText(row.name??row.id)||"Fork")+" · "+labelEngine(row.engine)));
  addCapabilityField(card,"Descriptor ID",row.id);
  addCapabilityField(card,"Engine",labelEngine(row.engine));
  addCapabilityField(card,"Repository",row.repository);
  addCapabilityField(card,"Source revision",row.source_revision);
  const tc=row.toolchain;
  if(tc&&typeof tc==="object"){
   card.append(el("h3","Toolchain"));
   for(const [label,key] of [["Kind","kind"],["Source version","source_version"],["Minimum version","minimum_version"],["Requirement","requirement"]])addCapabilityField(card,label,tc[key]);
   capabilityEvidence(card,"Toolchain source evidence",tc.evidence);
  }
  capabilityEvidence(card,"Fork source evidence",row.source_evidence);
  const entries=row.capabilities&&typeof row.capabilities==="object"&&!Array.isArray(row.capabilities)?Object.entries(row.capabilities):[];
  card.append(el("h3","Feature capability matrix"));
  for(const [feature,entry] of entries){
   if(!entry||typeof entry!=="object")continue;
   const section=el("div",null,"commandcard"),head=el("div",null,"banner");
   head.append(el("strong",feature.replace(/[-_]+/g," ").replace(/\b\w/g,v=>v.toUpperCase())),el("span","Runtime unverified","pill warn"));section.append(head);
   addCapabilityField(section,"Source state",entry.state);
   addCapabilityField(section,"Reported availability",entry.availability);
   addCapabilityField(section,"Adapter",entry.adapter);
   addCapabilityField(section,"Protocols",entry.protocols);
   addCapabilityField(section,"Requirements",entry.requirements);
   addCapabilityField(section,"Notes",entry.notes);
   capabilityEvidence(section,"Feature source evidence",entry.evidence);
   card.append(section);
  }
  if(!entries.length)card.append(el("p","No feature matrix reported."));
  wrap.append(card);
 }
}
async function readForkCapabilities(){
 const key=diagnosticTools.key;if(!key||!state.profiles[key]||diagnosticTools.capabilityPending)return;
 const n=++diagnosticTools.capabilityRequest;diagnosticTools.capabilityPending=true;renderDiagnosticsTools();
 E("fork-capability-status").textContent="Reading capability descriptors…";E("fork-capability-results").replaceChildren();
 try{
  const result=await api("fork_capabilities",{key});
  if(n!==diagnosticTools.capabilityRequest||key!==diagnosticTools.key)return;
  diagnosticTools.capabilities=result;renderForkCapabilities(result);
 }catch(error){
  if(n===diagnosticTools.capabilityRequest){diagnosticTools.capabilities=null;E("fork-capability-status").textContent=error.message}
 }finally{if(n===diagnosticTools.capabilityRequest){diagnosticTools.capabilityPending=false;renderDiagnosticsTools()}}
}
E("fork-capability-refresh").addEventListener("click",readForkCapabilities);
E("fork-capability-panel").addEventListener("toggle",()=>{if(E("fork-capability-panel").open&&!diagnosticTools.capabilities)readForkCapabilities()});

async function runDiagnostics(){
 const key=state.selected;if(!own(state.profiles,key)||state.diagnosticsPending.has(key))return;
 state.diagnosticsPending.add(key);renderSelected();
 E("diagnostics-result").hidden=false;E("diagnostics-result").textContent="Reading observed server configuration and connectivity…";
 try{
  const result=await api("diagnostics",{key});
  if(state.selected===key){E("diagnostics-result").textContent=typeof result==="string"?result:JSON.stringify(result,null,2)}
 }catch(error){
  if(state.selected===key){E("diagnostics-result").textContent=error.message}
 }finally{state.diagnosticsPending.delete(key);if(state.selected===key)renderSelected()}
}
function downloadLog(){
 const raw=displayedLog();if(!raw)return;
 const profile=state.profiles[state.selected]||{},name=String(profile.name||state.selected||"server").replace(/[^A-Za-z0-9._-]+/g,"-").slice(0,60)||"server";
 const filtered=Boolean(E("log-filter").value)||E("log-severity").value!=="all";
 const stamp=new Date().toISOString().replace(/[:.]/g,"-");
 const url=URL.createObjectURL(new Blob([raw],{type:"text/plain;charset=utf-8"}));
 const link=el("a");link.href=url;link.download=name+(filtered?"-filtered":"")+"-"+stamp+".log";document.body.append(link);link.click();link.remove();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
 notice("Downloaded displayed log lines.","success");
}

// Checkpoints are asynchronous jobs. This page neither stops a live server
// nor mutates the source save, and it never reuses a restored directory silently.
const backupState={key:"",rows:[],selected:"",request:0,reading:false,submitting:false,lastRead:0,restoreJobs:{},loaded:false};
function backupId(row){return String(row?.id??row?.backup_id??"")}
function backupLabel(row){return String(row?.label||row?.name||backupId(row)||"Unnamed checkpoint")}
function isBackupJob(job){return /\b(backup|backups|checkpoint|restore|recovery|retention)\b/i.test(String(job?.action||job?.kind||job?.type||job?.name||"").replace(/[-_]/g," "))}
function jobKey(job){return String(job?.key||job?.profile_key||job?.profile_id||backupState.restoreJobs[job?.id]?.key||"")}
function activeBackupJob(key){
 return array(state.snapshot.jobs).some(j=>isBackupJob(j)&&(!jobKey(j)||jobKey(j)===key)&&["running","active","queued","pending","in_progress"].includes(jobStatus(j).toLowerCase()));
}
function stoppedForRecovery(key){
 if(!own(state.profiles,key)||!own(state.instances,key))return false;
 const i=state.instances[key];
 return i&&i.ambiguous!==true&&!isRunning(i);
}
function backupProfiles(reset=true){
 const selector=E("backup-profile"),prior=selector.value||backupState.key||state.selected;
 const items=Object.entries(state.profiles).map(([k,p])=>[k,displayName(p,k)]);
 const existing=Array.from(selector.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(existing)!==JSON.stringify(items))selector.replaceChildren(...items.map(([k,name])=>new Option(name,k)));
 if(prior&&own(state.profiles,prior))selector.value=prior;
 const key=selector.value;
 selector.disabled=!items.length;
 if(key!==backupState.key){
  backupState.key=key;backupState.rows=[];backupState.selected="";backupState.request++;backupState.reading=false;backupState.loaded=false;backupState.lastRead=0;
  E("backup-label").value="";E("restore-destination").value="";resetRetention(key);
  E("backup-list").replaceChildren();E("backup-list-status").textContent=key?"Reading retained backups…":"Choose a profile to list its checkpoints.";
  renderBackupDetails();if(reset&&key){readBackups(true);readRetentionInventory(true)}
 }
 renderBackupStatus();
}
function backupSelection(){return backupState.rows.find(row=>backupId(row)===backupState.selected)}
function byteLabel(bytes){
 if(!Number.isFinite(bytes)||bytes<0)return "—";
 if(bytes<1024)return bytes+" B";
 const units=["KiB","MiB","GiB","TiB"];let value=bytes/1024,index=0;
 while(value>=1024&&index<units.length-1){value/=1024;index++}return value.toFixed(value>=100?0:1)+" "+units[index];
}
function backupPath(v){
 const s=String(v||"").trim();
 if(!s.startsWith("/")||s.split("/").some(part=>part===".."||part.includes("\0")))return "";
 const parts=s.split("/").filter(part=>part&&part!==".");
 return "/"+parts.join("/");
}
function validRestorePath(){
 const p=state.profiles[backupState.key],raw=E("restore-destination").value.trim(),dest=backupPath(raw),source=backupPath(p?.data);
 if(!dest||dest==="/"||dest===source)return "";
 // A restored save must not be inside the source tree or its parent itself.
 if(source&&(dest.startsWith(source+"/")||source.startsWith(dest+"/")))return "";
 return raw;
}
function renderBackupStatus(){
 const key=backupState.key,p=state.profiles[key],known=own(state.instances,key),stopped=stoppedForRecovery(key),active=activeBackupJob(key);
 const tag=E("backup-status");
 tag.textContent=!p?"Select a profile":!known?"Waiting for process status":stopped?"Stopped":"Running / ambiguous";
 tag.className="pill "+(!p||!known?"":stopped?"ok":"warn");
 E("backup-source").textContent=p?"Selected save: "+(p.data||"No data directory configured")+(active?" · A checkpoint or recovery job is active.":""):"Select an existing server profile.";
 const ready=Boolean(p?.data)&&stopped&&!backupState.submitting&&!active;
 const selected=backupSelection();
 E("backup-create").disabled=!ready;
 E("backup-refresh").disabled=!p||backupState.reading;
 E("backup-list").disabled=!backupState.rows.length;
 E("restore-suggest").disabled=!p?.data;
 E("restore-submit").disabled=!ready||!selected||!validRestorePath();
}
function renderBackupDetails(){
 const row=backupSelection();
 if(!row){E("backup-details").replaceChildren(el("div","No checkpoint selected.","empty"));renderBackupStatus();return}
 const rows=[["Label",backupLabel(row)],["Checkpoint ID",backupId(row)],["Created",fmt(row.created_at_utc||row.created)],["Size",Number.isFinite(row.size_bytes)?byteLabel(row.size_bytes):fmt(row.size)],["Files",fmt(row.file_count)],["Directories",fmt(row.directory_count)],["Status",fmt(row.status)]];
 E("backup-details").replaceChildren(...rows.map(([n,v])=>{const div=el("div",null,"stat");div.append(el("span",n),el("span",v));return div}));
 renderBackupStatus();
}
function renderBackupList(){
 const items=backupState.rows.map(row=>[backupId(row),backupLabel(row)+" · "+fmt(row.created_at_utc||row.created)]);
 const previous=backupState.selected,selector=E("backup-list");
 const current=Array.from(selector.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(current)!==JSON.stringify(items))selector.replaceChildren(...items.map(([id,label])=>new Option(label,id)));
 selector.value=items.some(([id])=>id===previous)?previous:items[0]?.[0]||"";
 backupState.selected=selector.value;
 E("backup-list-status").textContent=items.length?items.length+" retained checkpoint(s).":"No retained checkpoints reported.";
 renderBackupDetails();
}
async function readBackups(force=false){
 if(state.activeView!=="backups"||backupState.reading||(!force&&Date.now()-backupState.lastRead<4000))return;
 const key=backupState.key;if(!key||!state.profiles[key])return;
 const n=++backupState.request;backupState.reading=true;backupState.lastRead=Date.now();renderBackupStatus();
 try{
  const result=await api("backups",{key});
  if(n!==backupState.request||backupState.key!==key)return;
  const rows=array(Array.isArray(result)?result:result.backups??result.rows??[]);
  backupState.rows=rows.filter(row=>backupId(row));
  backupState.loaded=true;renderBackupList();
 }catch(error){
  if(n===backupState.request&&backupState.key===key){
   // A failed reread must not be silently treated as verified current backup custody.
   backupState.rows=[];backupState.selected="";backupState.loaded=false;
   E("backup-list").replaceChildren();E("backup-list-status").textContent=error.message;renderBackupDetails();
  }
 }finally{if(n===backupState.request){backupState.reading=false;renderBackupStatus()}}
}
function destinationSuggestion(){
 const p=state.profiles[backupState.key],source=backupPath(p?.data);if(!source||source==="/")return;
 const parts=source.split("/"),basename=parts.pop()||"save",stamp=new Date().toISOString().replace(/[:.]/g,"-");
 E("restore-destination").value=(parts.join("/")||"")+"/"+basename+"-restored-"+stamp;
 renderBackupStatus();
}
async function submitBackupAction(action){
 const key=backupState.key;
 if(backupState.submitting||!stoppedForRecovery(key)||activeBackupJob(key))return;
 const row=backupSelection(),destination=validRestorePath();
 if(action==="restore"&&(!row||!destination)){notice("Choose a retained checkpoint and a distinct absolute new-save directory.","error");return}
 backupState.submitting=true;renderBackupStatus();
 try{
  const payload=action==="backup"?{key,label:E("backup-label").value.trim()}:{key,backup_id:backupId(row),destination};
  const result=await api(action,payload);
  if(action==="restore"){
   const id=result.job_id||result.id||result.job?.id;
   if(id)backupState.restoreJobs[id]={key,destination};
  }
  notice(responseMessage(result,action==="backup"?"Checkpoint job submitted.":"Restore job submitted to the new destination."),"success");
  await refresh();
 }catch(error){notice(error.message,"error")}
 finally{backupState.submitting=false;renderBackupStatus()}
}
function restoreResult(job){
 const r=job?.result;
 if(!r||typeof r!=="object"||r.status!=="restored")return null;
 const destination=r.destination||r.data_dir;
 return backupPath(destination)?{destination,backupId:r.backup_id||r.id,profileId:r.profile_id||""}:null;
}
async function openRestoredProfile(job){
 const result=restoreResult(job);if(!result)return;
 if(!result.profileId){copy(result.destination);return}
 if(!own(state.profiles,result.profileId))await refresh();
 if(own(state.profiles,result.profileId)){
  selectProfile(result.profileId);
  notice("Opened the separate restored server profile. Verify its save path and ports before hosting.");
 }else notice("The restored profile is not yet visible in the profile list. Refresh and try again.","error");
}
function renderBackupJobs(){
 const jobs=array(state.snapshot.jobs).filter(isBackupJob),nodes=jobNodes(isBackupJob);
 if(jobs.length){
  for(let index=0;index<jobs.length;index++){
   const job=jobs[index],result=restoreResult(job);
   if(!result)continue;
   const button=el("button",result.profileId?"Open restored profile":"Copy restored save path","primary");
   button.addEventListener("click",()=>openRestoredProfile(job));nodes[index]?.append(button);
  }
 }
 E("backup-jobs").replaceChildren(...nodes);observeRetentionJobs();
}
E("backup-profile").addEventListener("change",()=>{backupProfiles();readBackups(true);readRetentionInventory(true);renderBackupJobs()});
E("backup-refresh").addEventListener("click",()=>readBackups(true));
E("backup-list").addEventListener("change",()=>{backupState.selected=E("backup-list").value;renderBackupDetails()});
E("restore-destination").addEventListener("input",renderBackupStatus);
E("restore-suggest").addEventListener("click",destinationSuggestion);
E("backup-create").addEventListener("click",()=>submitBackupAction("backup"));
E("restore-submit").addEventListener("click",()=>submitBackupAction("restore"));

// Retention operates on the exact independently inventoried checkpoint IDs.
// A preview never selects items automatically. Changes to identity/pins invalidate it.
const retentionState={key:"",inventory:null,selection:"",plan:null,checked:new Set(),request:0,pending:false,lastRead:0,jobStates:{},verified:{}};
function resetRetention(key){
 retentionState.key=key;retentionState.inventory=null;retentionState.selection="";retentionState.plan=null;retentionState.checked.clear();retentionState.request++;retentionState.pending=false;
 E("retention-inventory").replaceChildren();E("retention-capacity").replaceChildren();
 E("retention-inventory-status").textContent=key?"Reading backup inventory…":"Choose a server profile.";
 E("retention-unknown").textContent="";renderRetentionDetails();renderRetentionPlan();
}
function retainedRows(){return array(retentionState.inventory?.backups).filter(row=>backupId(row))}
function retentionRow(){return retainedRows().find(row=>backupId(row)===retentionState.selection)}
function retentionFingerprint(data){
 return JSON.stringify([data?.profile_token??null,array(data?.backups).map(r=>[backupId(r),r.manifest_sha256,r.pinned,r.created_at_utc,r.size_bytes]),array(data?.unknown).map(r=>r.id),data?.stale_pins??[]]);
}
function resetRetentionPlan(message="No retention preview yet."){
 retentionState.plan=null;retentionState.checked.clear();
 E("retention-plan").replaceChildren(el("div",message,"empty"));renderRetentionStatus();
}
function retentionKeep(){const value=Number(E("retention-keep").value);return Number.isInteger(value)&&value>=1&&value<=1000?value:null}
function exactRetentionPlan(data){
 if(!data||typeof data.plan_id!=="string"||!/^[0-9a-f]{64}$/.test(data.plan_id)||data.keep_newest!==retentionKeep()||data.profile_token!==retentionState.inventory?.profile_token||!Array.isArray(data.candidates)||!Array.isArray(data.protected))return false;
 const all=[...data.candidates,...data.protected],ids=all.map(r=>backupId(r)),known=new Map(retainedRows().map(r=>[backupId(r),r]));
 return ids.length===known.size&&new Set(ids).size===ids.length&&all.every(r=>{
  const actual=known.get(backupId(r));return actual&&r.manifest_sha256===actual.manifest_sha256&&r.pinned===actual.pinned&&r.size_bytes===actual.size_bytes;
 })&&data.candidates.every(r=>r.pinned===false)&&retainedRows().slice(0,data.keep_newest).every(r=>data.protected.some(p=>backupId(p)===backupId(r)));
}
function renderRetentionStatus(){
 const row=retentionRow(),p=state.profiles[retentionState.key],busy=retentionState.pending||activeBackupJob(retentionState.key);
 const ready=Boolean(p&&retentionState.inventory&&!busy);
 E("retention-refresh").disabled=!p||retentionState.pending;
 E("retention-inventory").disabled=!retainedRows().length||retentionState.pending;
 E("retention-verify").disabled=!ready||!row;
 E("retention-pin").disabled=!ready||!row||typeof row.pinned!=="boolean";
 E("retention-pin").textContent=row?.pinned===true?"Unpin selected checkpoint":"Pin selected checkpoint";
 E("retention-preview").disabled=!ready||retentionKeep()===null;
 E("retention-keep").disabled=retentionState.pending;
 const selected=array(retentionState.plan?.candidates).filter(r=>retentionState.checked.has(backupId(r)));
 E("retention-apply").disabled=!ready||!exactRetentionPlan(retentionState.plan)||!selected.length;
 E("retention-selected").textContent=selected.length?selected.length+" selected · "+byteLabel(selected.reduce((sum,r)=>sum+(Number.isFinite(r.size_bytes)?r.size_bytes:0),0))+" logical backup size. Actual free space may differ.":"No backups selected.";
}
function renderRetentionDetails(){
 const row=retentionRow(),details=E("retention-detail");details.replaceChildren();
 if(!row){details.append(el("div","No checkpoint selected.","empty"));renderRetentionStatus();return}
 const id=backupId(row),proof=retentionState.verified[retentionState.key]?.[id];
 const verified=proof&&proof.manifest_sha256===row.manifest_sha256&&proof.verified===true;
 for(const [name,value] of [["Label",backupLabel(row)],["Checkpoint ID",id],["Created",fmt(row.created_at_utc)],["Size",byteLabel(row.size_bytes)],["Retention",row.pinned===true?"Manually pinned":row.pinned===false?"Not pinned":"Unknown"],["Full readback",verified?"Verified at "+fmt(proof.verified_at_utc):"No exact full-content verification recorded"],["Manifest SHA-256",fmt(row.manifest_sha256)]]){
  const div=el("div",null,"stat");div.append(el("span",name),el("span",value));details.append(div);
 }
 renderRetentionStatus();
}
function renderRetentionInventory(){
 const data=retentionState.inventory,rows=retainedRows(),selector=E("retention-inventory");
 E("retention-capacity").replaceChildren(...[["Logical backup bytes",data?.logical_backup_bytes],["Filesystem total",data?.filesystem_total_bytes],["Filesystem used",data?.filesystem_used_bytes],["Filesystem free",data?.filesystem_free_bytes]].map(([name,val])=>{const div=el("div",null,"metric");div.append(el("small",name),el("strong",byteLabel(val)));return div}));
 E("retention-inventory-status").textContent=data?fmt(data.backup_count)+" retained · "+fmt(data.pinned_count)+" pinned · "+fmt(data.filesystem_path):"Backup inventory unavailable.";
 selector.replaceChildren(...rows.map(r=>new Option(backupLabel(r)+" · "+fmt(r.created_at_utc)+(r.pinned===true?" · Pinned":""),backupId(r))));
 selector.value=rows.some(r=>backupId(r)===retentionState.selection)?retentionState.selection:rows[0]?backupId(rows[0]):"";
 retentionState.selection=selector.value;
 const unknown=E("retention-unknown");unknown.replaceChildren();
 if(data){
  const missing=array(data.unknown),stale=Array.isArray(data.stale_pins)?data.stale_pins:[];
  if(missing.length)unknown.append(el("p",missing.length+" unknown or invalid checkpoint(s); retained, not eligible for removal."),...missing.map(r=>el("p",fmt(r.id)+": "+fmt(r.reason))));
  if(stale.length)unknown.append(el("p","Stale pin records (retained, not treated as existing backups): "+stale.join(", ")));
 }
 renderRetentionDetails();
}
function renderRetentionPlan(){
 const data=retentionState.plan,wrap=E("retention-plan");wrap.replaceChildren();
 if(!data){wrap.append(el("div","No retention preview yet.","empty"));renderRetentionStatus();return}
 wrap.append(el("h3","Protected checkpoints"),el("p","Keep "+data.keep_newest+" newest plus manual pins."));
 for(const r of data.protected){const div=el("div",null,"stat");div.append(el("span",backupLabel(r)+" · "+fmt(r.created_at_utc)),el("span",array(r.reasons).join(", ")));wrap.append(div)}
 if(!data.protected.length)wrap.append(el("p","No protected rows reported."));
 wrap.append(el("h3","Eligible for optional removal"),el("p",data.candidates.length+" eligible · "+byteLabel(data.candidate_bytes)+" logical backup size."));
 for(const r of data.candidates){
  const id=backupId(r),label=el("label",null,"row"),box=el("input");box.type="checkbox";box.checked=retentionState.checked.has(id);
  box.setAttribute("aria-label","Select "+backupLabel(r)+" for removal");
  box.addEventListener("change",()=>{if(box.checked)retentionState.checked.add(id);else retentionState.checked.delete(id);renderRetentionStatus()});
  label.append(box,el("span",backupLabel(r)+" · "+fmt(r.created_at_utc)+" · "+byteLabel(r.size_bytes)));wrap.append(label);
 }
 if(!data.candidates.length)wrap.append(el("div","No eligible backups.","empty"));
 if(array(data.unknown).length)wrap.append(el("p",data.unknown.length+" unknown or invalid checkpoint(s) are held."));
 renderRetentionStatus();
}
async function readRetentionInventory(force=false){
 if(state.activeView!=="backups"||retentionState.pending||!retentionState.key)return;
 if(!force&&Date.now()-retentionState.lastRead<5000)return;
 const key=retentionState.key,n=++retentionState.request;
 retentionState.pending=true;retentionState.lastRead=Date.now();renderRetentionStatus();
 try{
  const data=await api("backup_inventory",{key});
  if(n!==retentionState.request||key!==retentionState.key)return;
  if(!data||!Array.isArray(data.backups)||typeof data.profile_token!=="string")throw Error("Backup inventory response unavailable.");
  if(retentionFingerprint(retentionState.inventory)!==retentionFingerprint(data))resetRetentionPlan("Inventory or pins changed. Request a new preview.");
  retentionState.inventory=data;renderRetentionInventory();
 }catch(error){
  if(n===retentionState.request&&key===retentionState.key){retentionState.inventory=null;resetRetentionPlan("Inventory unavailable; removal disabled.");renderRetentionInventory();E("retention-inventory-status").textContent=error.message}
 }finally{if(n===retentionState.request){retentionState.pending=false;renderRetentionStatus()}}
}
async function retentionPreview(){
 const key=retentionState.key,keep=retentionKeep();
 if(!key||!retentionState.inventory||keep===null||retentionState.pending||activeBackupJob(key))return;
 const n=++retentionState.request;retentionState.pending=true;resetRetentionPlan("Reading exact retention preview…");
 try{
  const data=await api("retention_preview",{key,keep_newest:keep});
  if(n!==retentionState.request||key!==retentionState.key)return;
  if(!exactRetentionPlan(data))throw Error("Retention preview no longer matches this inventory. Refresh inventory before previewing again.");
  retentionState.plan=data;renderRetentionPlan();
 }catch(error){if(n===retentionState.request){resetRetentionPlan(error.message);notice(error.message,"error")}}
 finally{if(n===retentionState.request){retentionState.pending=false;renderRetentionStatus()}}
}
async function retentionAction(action){
 const key=retentionState.key,row=retentionRow(),plan=retentionState.plan;
 if(!key||!retentionState.inventory||retentionState.pending||activeBackupJob(key))return;
 let payload;
 if(action==="verify_backup"&&row)payload={key,backup_id:backupId(row)};
 if(action==="pin_backup"&&row&&typeof row.pinned==="boolean")payload={key,backup_id:backupId(row),pinned:!row.pinned};
 if(action==="retention_apply"&&exactRetentionPlan(plan)){
  const ids=plan.candidates.filter(r=>retentionState.checked.has(backupId(r))).map(backupId);
  if(ids.length)payload={key,plan_id:plan.plan_id,backup_ids:ids,keep_newest:plan.keep_newest,confirm:true};
 }
 if(!payload)return;
 const n=++retentionState.request;retentionState.pending=true;renderRetentionStatus();
 // Any change can invalidate previously acknowledged item membership.
 if(action!=="verify_backup")resetRetentionPlan("Request a fresh preview after this operation.");
 try{
  const result=await api(action,payload);
  if(n!==retentionState.request||key!==retentionState.key)return;
  notice(responseMessage(result,action==="pin_backup"?"Pin updated.":"Backup job submitted."),"success");
  await refresh();
 }catch(error){if(n===retentionState.request)notice(error.message,"error")}
 finally{if(n===retentionState.request){retentionState.pending=false;renderRetentionStatus();if(action!=="verify_backup")readRetentionInventory(true)}}
}
function observeRetentionJobs(){
 let changed=false;
 for(const job of array(state.snapshot.jobs).filter(isBackupJob)){
  const result=job?.result,k=jobKey(job),id=String(job.id||"");
  if(!id||!k)continue;
  const fingerprint=jobStatus(job)+"|"+String(result?.status||"");
  if(retentionState.jobStates[id]===fingerprint)continue;
  retentionState.jobStates[id]=fingerprint;
  if(result?.status==="verified"&&result.verified===true&&backupId(result)&&result.manifest_sha256){
   retentionState.verified[k]??={};retentionState.verified[k][backupId(result)]=result;
  }
  if(k===retentionState.key&&["succeeded","failed","complete","held","verified","error"].includes(jobStatus(job).toLowerCase()))changed=true;
 }
 if(changed&&state.activeView==="backups"){
  renderRetentionDetails();
  if(!retentionState.pending)readRetentionInventory(true);
 }
}
E("retention-refresh").addEventListener("click",()=>readRetentionInventory(true));
E("retention-inventory").addEventListener("change",()=>{retentionState.selection=E("retention-inventory").value;renderRetentionDetails()});
E("retention-keep").addEventListener("input",()=>resetRetentionPlan("Keep-newest policy changed. Request a new preview."));
E("retention-preview").addEventListener("click",retentionPreview);
E("retention-verify").addEventListener("click",()=>retentionAction("verify_backup"));
E("retention-pin").addEventListener("click",()=>retentionAction("pin_backup"));
E("retention-apply").addEventListener("click",()=>retentionAction("retention_apply"));

// Native access records are never inferred from profile preferences, player
// counts, database guesses or cached lists. The adapter must be positively available.
const accessState={key:"",snapshot:null,request:0,reading:false,submitting:false,lastRead:0,whitelistSelection:"",blacklistSelection:"",banSelection:"",lookup:"",paged:false};
function accessProfiles(reset=true){
 const selector=E("access-profile"),current=selector.value||accessState.key||state.selected;
 const items=Object.entries(state.profiles).map(([key,p])=>[key,displayName(p,key)]);
 const existing=Array.from(selector.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(existing)!==JSON.stringify(items))selector.replaceChildren(...items.map(([key,name])=>new Option(name,key)));
 if(current&&own(state.profiles,current))selector.value=current;
 const key=selector.value;
 selector.disabled=!items.length;
 if(key!==accessState.key){
  accessState.key=key;accessState.snapshot=null;accessState.request++;accessState.reading=false;accessState.lastRead=0;
  accessState.whitelistSelection="";accessState.blacklistSelection="";accessState.banSelection="";accessState.lookup="";E("access-lookup").value="";
  for(const id of ["whitelist-target","blacklist-target","ban-target","ban-reason","ban-duration"])E(id).value="";
  clearAccess("Reading actual native access-control state…");
  if(reset&&key)readAccess(true)
 }
 renderAccessActions();
}
function accessId(entry){return entry?.id===undefined||entry?.id===null?"":String(entry.id)}
function accessRows(name){
 if(accessState.snapshot?.available!==true||!Array.isArray(accessState.snapshot[name]))return [];
 return accessState.snapshot[name].filter(row=>accessId(row));
}
function accessSelection(name){
 const selected=name==="whitelist"?accessState.whitelistSelection:name==="blacklist"?accessState.blacklistSelection:accessState.banSelection;
 return accessRows(name).find(row=>accessId(row)===selected)
}
function clearAccess(reason){
 accessState.snapshot=null;accessState.whitelistSelection="";accessState.blacklistSelection="";accessState.banSelection="";accessState.paged=false;
 E("access-status").textContent="Native adapter unavailable";E("access-status").className="pill warn";
 E("access-note").textContent=String(reason||"This runtime has no available native access-control adapter.");
 E("whitelist-state").textContent="Native whitelist state unavailable.";
 E("blacklist-state").textContent="Native blacklist state unavailable.";
 E("ban-count").textContent="Native ban list unavailable.";
 E("whitelist-list").replaceChildren();E("blacklist-list").replaceChildren();E("ban-list").replaceChildren();
 E("whitelist-detail").textContent="No native entry available.";
 E("blacklist-detail").textContent="No native blacklist entry available.";
 E("ban-detail").replaceChildren(el("div","No native ban records available.","empty"));
 renderAccessActions();
}
function accessOptions(select,rows,previous,label){
 const items=rows.map(row=>[accessId(row),label(row)]);
 const old=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(old)!==JSON.stringify(items))select.replaceChildren(...items.map(([id,text])=>new Option(text,id)));
 select.value=items.some(([id])=>id===previous)?previous:items[0]?.[0]||"";
 return select.value;
}
function renderAccessDetails(){
 const whitelisted=accessSelection("whitelist"),blacklisted=accessSelection("blacklist"),banned=accessSelection("bans");
 E("whitelist-detail").textContent=whitelisted?displayName(whitelisted,accessId(whitelisted))+" · Native ID: "+accessId(whitelisted):"No whitelist entry selected.";
 E("blacklist-detail").textContent=blacklisted?displayName(blacklisted,accessId(blacklisted))+" · Native ID: "+accessId(blacklisted)+" · Manual blacklist; no expiry or reason":"No blacklist entry selected.";
 if(banned){
  const items=[["Player",displayName(banned,accessId(banned))],["Native ID",accessId(banned)],["Reason",fmt(banned.reason)],["Expires",fmt(banned.expires)],["State",banned.active===true?"Active":banned.active===false?"Inactive":"Unknown"]];
  E("ban-detail").replaceChildren(...items.map(([key,value])=>{const node=el("div",null,"stat");node.append(el("span",key),el("span",value));return node}));
 }else E("ban-detail").replaceChildren(el("div","No ban selected.","empty"));
 renderAccessActions();
}
function renderAccessLists(){
 const d=accessState.snapshot;
 if(d?.available!==true){clearAccess(d?.reason);return}
 E("access-status").textContent="Native adapter ready";E("access-status").className="pill ok";
 E("access-note").textContent="Native access state reported by this server. "+(d.whitelist_complete===true&&d.blacklist_complete===true&&d.bans_complete===true?"All three lists are reported complete.":"At least one list is incomplete or does not report completeness; displayed records are only those returned by the native adapter.")+(accessState.lookup?" Current lookup: "+accessState.lookup+".":"")+" Changes are reread after submission."+(accessState.paged?" Paged snapshot: automatic refresh is paused until you Refresh native state or submit an action.":"");
 const whitelist=accessRows("whitelist"),blacklist=accessRows("blacklist"),bans=accessRows("bans");
 E("whitelist-state").textContent=(d.whitelist_enabled===true?"Enabled":d.whitelist_enabled===false?"Disabled":"State not reported")+" · "+(Array.isArray(d.whitelist)?whitelist.length+" reported entries"+(d.whitelist_complete===true?" · complete":" · partial"):"List not reported");
 E("blacklist-state").textContent=Array.isArray(d.blacklist)?blacklist.length+" reported manual blacklist entries"+(d.blacklist_complete===true?" · complete":" · partial"):"List not reported";
 E("ban-count").textContent=Array.isArray(d.bans)?bans.length+" reported records · "+bans.filter(x=>x.active===true).length+" active"+(d.bans_complete===true?" · complete":" · partial"):"List not reported";
 accessState.whitelistSelection=accessOptions(E("whitelist-list"),whitelist,accessState.whitelistSelection,row=>displayName(row,accessId(row))+" · "+accessId(row));
 accessState.blacklistSelection=accessOptions(E("blacklist-list"),blacklist,accessState.blacklistSelection,row=>displayName(row,accessId(row))+" · "+accessId(row));
 accessState.banSelection=accessOptions(E("ban-list"),bans,accessState.banSelection,row=>(row.active===true?"Active · ":row.active===false?"Inactive · ":"Unknown · ")+displayName(row,accessId(row))+" · "+accessId(row));
 renderAccessDetails();
}
function validBanDuration(){
 const v=E("ban-duration").value.trim();if(v==="")return null;
 if(!/^\d+$/.test(v))return undefined;
 const n=Number(v);return Number.isSafeInteger(n)&&n>=1?n:undefined;
}
function nextAccessOffset(kind){
 const value=kind==="whitelist"?accessState.snapshot?.next_whitelist_offset:kind==="blacklist"?accessState.snapshot?.next_blacklist_offset:accessState.snapshot?.next_ban_offset;
 return Number.isSafeInteger(value)&&value>0?value:null;
}
function mergeAccessRows(oldRows,newRows){
 const merged=new Map();
 for(const row of [...(Array.isArray(oldRows)?oldRows:[]),...(Array.isArray(newRows)?newRows:[])]){
  const id=accessId(row);if(id)merged.set(id,row);
 }
 return [...merged.values()];
}
function renderAccessActions(){
 const key=accessState.key,p=state.profiles[key],d=accessState.snapshot,ready=Boolean(p)&&d?.available===true&&!accessState.submitting;
 E("access-refresh").disabled=!p||accessState.reading;
 E("access-settings").disabled=!p;
 E("whitelist-enable").disabled=!ready||d?.whitelist_enabled!==false;
 E("whitelist-disable").disabled=!ready||d?.whitelist_enabled!==true;
 E("whitelist-add").disabled=!ready||!E("whitelist-target").value.trim();
 E("whitelist-remove").disabled=!ready||!accessSelection("whitelist");
 E("blacklist-add").disabled=!ready||!E("blacklist-target").value.trim();
 E("blacklist-remove").disabled=!ready||!accessSelection("blacklist");
 E("whitelist-list").disabled=!ready||!accessRows("whitelist").length;
 E("blacklist-list").disabled=!ready||!accessRows("blacklist").length;
 E("ban-list").disabled=!ready||!accessRows("bans").length;
 E("ban-submit").disabled=!ready||!E("ban-target").value.trim()||!E("ban-reason").value.trim()||validBanDuration()===undefined;
 E("ban-remove").disabled=!ready||accessSelection("bans")?.active!==true||!/^\d+$/.test(accessId(accessSelection("bans")));
 E("access-lookup-go").disabled=!p||accessState.reading||!E("access-lookup").value.trim();E("access-lookup-clear").disabled=!p||accessState.reading||!accessState.lookup;
 E("whitelist-more").disabled=!ready||accessState.reading||nextAccessOffset("whitelist")===null;
 E("blacklist-more").disabled=!ready||accessState.reading||nextAccessOffset("blacklist")===null;
 E("bans-more").disabled=!ready||accessState.reading||nextAccessOffset("bans")===null;
 for(const id of ["whitelist-target","blacklist-target","ban-target","ban-reason","ban-duration"])E(id).disabled=!ready;
}
async function readAccess(force=false,pageKind=null){
 if(state.activeView!=="access"||accessState.reading||(!force&&(accessState.paged||Date.now()-accessState.lastRead<4000)))return;
 const key=accessState.key,p=state.profiles[key];
 if(!p){clearAccess("Choose a saved server profile.");return}
 const offset=pageKind?nextAccessOffset(pageKind):null;if(pageKind&&offset===null)return;
 const n=++accessState.request,prior=accessState.snapshot;accessState.reading=true;accessState.lastRead=Date.now();renderAccessActions();
 try{
  const payload={key,limit:128};if(accessState.lookup)payload.target=accessState.lookup;
  if(pageKind==="whitelist")payload.whitelist_offset=offset;else if(pageKind==="blacklist")payload.blacklist_offset=offset;else if(pageKind==="bans")payload.ban_offset=offset;
  const result=await api("access_status",payload);
  if(n!==accessState.request||key!==accessState.key)return;
  if(result.available!==true){
   const reason=result.reason||"Native access-control adapter unavailable.";
   clearAccess(reason+(!p.admin_control?" Enable private local native administrator control in the profile settings and start a supported runtime to make this feature available.":""));
   return;
  }
  if(pageKind&&prior?.available===true){
   accessState.paged=true;
   const combined=Object.assign({},result);
   for(const group of ["whitelist","blacklist","bans"]){
    const nextField=group==="bans"?"next_ban_offset":"next_"+group+"_offset";
    const completeField=group+"_complete";
    if(group===pageKind)combined[group]=mergeAccessRows(prior[group],result[group]);
    else{combined[group]=prior[group];combined[completeField]=prior[completeField];combined[nextField]=prior[nextField]}
   }
   accessState.snapshot=combined;
  }else{accessState.snapshot=result;accessState.paged=false}
  renderAccessLists()
 }catch(error){if(n===accessState.request&&key===accessState.key)clearAccess(error.message)}
 finally{if(n===accessState.request){accessState.reading=false;renderAccessActions()}}
}
async function submitAccess(operation){
 if(accessState.submitting||accessState.snapshot?.available!==true)return;
 const key=accessState.key;
 let target="",reason="",duration_minutes=null;
 switch(operation){
  case "whitelist_add":target=E("whitelist-target").value.trim();if(!target)return;break;
  case "whitelist_remove":target=accessId(accessSelection("whitelist"));if(!target)return;break;
  case "blacklist_add":target=E("blacklist-target").value.trim();if(!target)return;break;
  case "blacklist_remove":target=accessId(accessSelection("blacklist"));if(!target)return;break;
  case "ban":
   target=E("ban-target").value.trim();reason=E("ban-reason").value.trim();duration_minutes=validBanDuration();
   if(!target||!reason||duration_minutes===undefined)return;break;
  case "unban":
   const row=accessSelection("bans");target=accessId(row);if(!/^\d+$/.test(target)||row.active!==true)return;break;
  case "whitelist_enable":if(accessState.snapshot.whitelist_enabled!==false)return;break;
  case "whitelist_disable":if(accessState.snapshot.whitelist_enabled!==true)return;break;
  default:return;
 }
 accessState.submitting=true;renderAccessActions();
 try{
  // The backend maps only the fixed operations above to the native adapter.
  const result=await api("access_action",{key,operation,target,reason,duration_minutes});
  notice(responseMessage(result,"Native access action submitted. Refreshing actual state."),"success");
  if(key===accessState.key){
   if(operation==="whitelist_add"||operation==="whitelist_remove"||operation==="blacklist_add"||operation==="blacklist_remove"||operation==="ban"){accessState.lookup=target;E("access-lookup").value=target}
   if(operation==="whitelist_add")E("whitelist-target").value="";
   if(operation==="blacklist_add")E("blacklist-target").value="";
   if(operation==="ban"){E("ban-target").value="";E("ban-reason").value="";E("ban-duration").value=""}
   accessState.request++;accessState.reading=false;await readAccess(true);
  }
 }catch(error){notice(error.message,"error")}
 finally{accessState.submitting=false;renderAccessActions()}
}
E("access-profile").addEventListener("change",()=>{accessProfiles();readAccess(true)});
E("access-refresh").addEventListener("click",()=>readAccess(true));
E("access-settings").addEventListener("click",()=>{if(accessState.key)selectProfile(accessState.key)});
E("access-lookup").addEventListener("input",renderAccessActions);
E("access-lookup-go").addEventListener("click",()=>{accessState.lookup=E("access-lookup").value.trim();accessState.request++;accessState.reading=false;readAccess(true)});
E("access-lookup-clear").addEventListener("click",()=>{accessState.lookup="";E("access-lookup").value="";accessState.request++;accessState.reading=false;readAccess(true)});
E("whitelist-list").addEventListener("change",()=>{accessState.whitelistSelection=E("whitelist-list").value;renderAccessDetails()});
E("blacklist-list").addEventListener("change",()=>{accessState.blacklistSelection=E("blacklist-list").value;renderAccessDetails()});
E("ban-list").addEventListener("change",()=>{accessState.banSelection=E("ban-list").value;renderAccessDetails()});
for(const id of ["whitelist-target","blacklist-target","ban-target","ban-reason","ban-duration"])E(id).addEventListener("input",renderAccessActions);
E("whitelist-add").addEventListener("click",()=>submitAccess("whitelist_add"));
E("whitelist-remove").addEventListener("click",()=>submitAccess("whitelist_remove"));
E("blacklist-add").addEventListener("click",()=>submitAccess("blacklist_add"));
E("blacklist-remove").addEventListener("click",()=>submitAccess("blacklist_remove"));
E("whitelist-enable").addEventListener("click",()=>submitAccess("whitelist_enable"));
E("whitelist-disable").addEventListener("click",()=>submitAccess("whitelist_disable"));
E("ban-submit").addEventListener("click",()=>submitAccess("ban"));
E("ban-remove").addEventListener("click",()=>submitAccess("unban"));
E("whitelist-more").addEventListener("click",()=>readAccess(true,"whitelist"));
E("blacklist-more").addEventListener("click",()=>readAccess(true,"blacklist"));
E("bans-more").addEventListener("click",()=>readAccess(true,"bans"));

// Statistics consume only actual sampled history. Every null remains a gap.
const statisticsState={key:null,range:900,request:0,reading:false,lastRead:0,history:null};
const statisticsExport={scope:"",pending:false,request:0};
const seriesSpecs=[
 {id:"graph-host-cpu",unit:"%",color:"#63d6b6",keys:["host.cpu","host.cpu_percent","host_cpu","host_cpu_percent","host_cpu_pct"]},
 {id:"graph-host-ram",unit:" MiB",color:"#8ac6ff",keys:["host.ram_used","host.ram_used_mib","host.memory_used_mib","host_ram_used","host_ram_used_mib","host_ram_mib","host.ram_used_mb","host_ram_used_mb","host_ram"]},
 {id:"graph-host-rx",unit:" KiB/s",color:"#75d8df",keys:["host.rx","host.rx_kib_s","host.download_kib_s","host_rx","host_rx_kib_s","host_download_kib_s"]},
 {id:"graph-host-tx",unit:" KiB/s",color:"#f5c16c",keys:["host.tx","host.tx_kib_s","host.upload_kib_s","host_tx","host_tx_kib_s","host_upload_kib_s"]},
 {id:"graph-host-disk",unit:" GiB",color:"#c0aeff",keys:["host.disk_free","host.disk_free_gib","host.free_disk_gib","host_disk_free","host_disk_free_gib","disk_free_gib"]},
 {id:"graph-instance-cpu",unit:"%",color:"#63d6b6",keys:["instance.cpu","instance.cpu_percent","instance_cpu","instance_cpu_percent","instance.cpu_pct","instance_cpu_pct","process_cpu"]},
 {id:"graph-instance-ram",unit:" MiB",color:"#8ac6ff",keys:["instance.ram","instance.ram_mib","instance.rss_mib","instance_ram","instance_ram_mib","instance.rss","instance_rss_mib","process_ram_mib"]},
 {id:"graph-instance-players",unit:" players",color:"#f5c16c",keys:["instance.players","instance.player_count","instance.status.players","instance_players","player_count","players"]},
 {id:"graph-instance-tick",unit:" Hz",color:"#75d8df",keys:["instance.tickrate","instance.tick_rate","instance.tick_rate_hz","instance.tickrate_hz","instance.status.tickrate","instance_tickrate","instance_tick_rate","instance_tick_rate_hz","tick_rate_hz","tickrate"]},
 {id:"graph-instance-uptime",unit:" s",color:"#c0aeff",keys:["instance.uptime","instance.uptime_seconds","instance.uptime_s","instance_uptime","instance_uptime_seconds","uptime_seconds","uptime_s"]}
];
function sampleTimestamp(value){
 if(typeof value==="number"&&Number.isFinite(value)){const ms=Math.abs(value)<1e12?value*1000:value;return Math.abs(ms)<=8640000000000000?ms:null}
 if(typeof value==="string"&&value.trim()){const n=Number(value);if(Number.isFinite(n)&&/^\d+(\.\d+)?$/.test(value.trim()))return sampleTimestamp(n);const ms=Date.parse(value);return Number.isFinite(ms)?ms:null}
 return null;
}
function metricValue(value){return typeof value==="number"&&Number.isFinite(value)&&value>=0?value:null}
function nestedValue(row,key){
 if(!row||typeof row!=="object")return undefined;
 if(own(row,key))return row[key];
 return key.split(".").reduce((value,part)=>value&&typeof value==="object"?value[part]:undefined,row);
}
function seriesKeys(spec,profileKey){
 const keys=spec.keys.slice();
 if(profileKey&&spec.id.startsWith("graph-instance-")){
  for(const alias of spec.keys){
   const suffix=alias.replace(/^instance[._]/,"").replace(/^process_/,"");
   keys.unshift("profile."+profileKey+"."+suffix);
  }
 }
 return [...new Set(keys)];
}
function arraySeries(series,spec,profileKey){
 const keys=seriesKeys(spec,profileKey);
 if(Array.isArray(series)){
  for(const key of keys){const found=series.find(row=>row&&(row.id===key||row.key===key||row.name===key));if(found&&Array.isArray(found.values||found.data||found.samples))return found.values||found.data||found.samples}
 }else if(series&&typeof series==="object"){
  for(const key of keys){const raw=nestedValue(series,key);if(Array.isArray(raw))return raw;if(raw&&Array.isArray(raw.values||raw.data||raw.samples))return raw.values||raw.data||raw.samples}
 }
 return null;
}
function normalizeHistory(response,profileKey=statisticsState.key){
 const history=response?.history&&typeof response.history==="object"?response.history:response;
 const series={};for(const spec of seriesSpecs)series[spec.id]=[];
 const points=Array.isArray(history?.points)&&!(history?.series&&typeof history.series==="object")?history.points:null;
 if(points){
  for(const row of points){
   const time=sampleTimestamp(row?.timestamp_utc??row?.timestamp??row?.time??row?.ts??row?.utc);
   if(time===null)continue;
   for(const spec of seriesSpecs){
    let value=null;
    for(const key of seriesKeys(spec,profileKey)){const raw=nestedValue(row,key);if(raw!==undefined){value=metricValue(raw);break}}
    series[spec.id].push({time,value});
   }
  }
 }else{
  const timestamps=Array.isArray(history?.timestamps)?history.timestamps:[],raw=history?.series;
  for(const spec of seriesSpecs){
   const values=arraySeries(raw,spec,profileKey)||[];
   // Native metrics history returns per-series point records with their own timestamp.
   if(values.some(point=>point&&typeof point==="object"&&!Array.isArray(point)&&(point.timestamp_utc!==undefined||point.timestamp!==undefined||point.time!==undefined))){
    for(const point of values){const time=sampleTimestamp(point?.timestamp_utc??point?.timestamp??point?.time);if(time!==null)series[spec.id].push({time,value:metricValue(point?.value)})}
    continue;
   }
   for(let i=0;i<timestamps.length;i++){
    const time=sampleTimestamp(timestamps[i]);if(time===null)continue;
    const entry=values[i],value=entry&&typeof entry==="object"&&!Array.isArray(entry)?entry.value:entry;
    series[spec.id].push({time,value:metricValue(value)});
   }
  }
 }
 for(const spec of seriesSpecs){
  // Timestamps remain the real sample times; repeated timestamps keep the last
  // observed sample at that instant. No interpolation or synthetic sample is added.
  const unique=new Map(series[spec.id].map(row=>[row.time,row]));
  series[spec.id]=[...unique.values()].sort((a,b)=>a.time-b.time);
 }
 return series;
}
function statsProfiles(reset=true){
 const select=E("stats-profile"),prior=statisticsState.key===null?(state.selected||""):select.value;
 const items=[["","Host only"],...Object.entries(state.profiles).map(([key,p])=>[key,displayName(p,key)])];
 const old=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(old)!==JSON.stringify(items))select.replaceChildren(...items.map(([key,label])=>new Option(label,key)));
 if(items.some(([key])=>key===prior))select.value=prior;
 if(select.value!==statisticsState.key){statisticsState.key=select.value;statisticsState.history=null;statisticsState.request++;statisticsState.reading=false;statisticsState.lastRead=0;renderStatisticsExport();renderSampleCoverage(null);if(reset)readMetrics(true)}
}
function graphValue(value,unit){
 if(value===null)return "—";
 if(unit===" s"&&value>=3600)return (value/3600).toFixed(1)+" h";
 if(unit===" players")return String(value)+" players";
 return (Number.isInteger(value)?String(value):value.toFixed(value<10?2:1))+unit;
}
function niceMaximum(value){
 if(!(value>0))return 1;
 const power=10**Math.floor(Math.log10(value));
 const n=value/power;
 return power*(n<=1?1:n<=2?2:n<=5?5:10);
}
function graphTime(ms){return new Date(ms).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})}
function drawStatChart(spec,points){
 const cv=E(spec.id),note=E(spec.id+"-note"),rect=cv.getBoundingClientRect(),width=Math.max(250,Math.floor(rect.width||330)),height=165;
 const ratio=Math.max(1,Math.min(2,window.devicePixelRatio||1));
 cv.width=Math.round(width*ratio);cv.height=Math.round(height*ratio);
 const ctx=cv.getContext("2d");ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,width,height);
 const values=points.filter(p=>p.value!==null),missing=points.length-values.length;
 if(!values.length){
  ctx.fillStyle="#a1b1c1";ctx.font="12px system-ui";ctx.textAlign="center";ctx.fillText("No measured samples",width/2,height/2,width-16);
  note.textContent=points.length?points.length+" sample(s), all missing.":"No samples reported for this range.";return;
 }
 const left=48,right=12,top=10,bottom=24,plotW=Math.max(20,width-left-right),plotH=height-top-bottom;
 const first=points[0].time,last=points[points.length-1].time,span=Math.max(1,last-first);
 let max=niceMaximum(values.reduce((max,row)=>Math.max(max,row.value),0));
 if(spec.unit==="%"&&spec.id==="graph-host-cpu")max=Math.max(100,max);
 const x=p=>left+(last===first?plotW/2:(p.time-first)/span*plotW),y=p=>top+plotH-(p.value/max)*plotH;
 ctx.font="10px system-ui";ctx.textAlign="right";ctx.lineWidth=1;
 for(let i=0;i<=4;i++){
  const py=top+plotH*i/4,value=max*(4-i)/4;
  ctx.strokeStyle="#2b3c4d";ctx.beginPath();ctx.moveTo(left,py);ctx.lineTo(width-right,py);ctx.stroke();
  ctx.fillStyle="#a1b1c1";ctx.fillText(value>=100?Math.round(value):Math.round(value*10)/10,left-5,py+3);
 }
 const stepIntervals=[];
 for(let i=1;i<points.length;i++)if(points[i].time>points[i-1].time)stepIntervals.push(points[i].time-points[i-1].time);
 stepIntervals.sort((a,b)=>a-b);const median=stepIntervals.length?stepIntervals[Math.floor(stepIntervals.length/2)]:Infinity;
 // A missing field or a large unsampled interval breaks the line, rather than
 // falsely reporting continuity across absent observations.
 ctx.strokeStyle=spec.color;ctx.fillStyle=spec.color;ctx.lineWidth=2;ctx.beginPath();let previous=null;
 for(const p of points){
  if(p.value===null){previous=null;continue}
  if(!previous||p.time-previous.time>median*3)ctx.moveTo(x(p),y(p));else ctx.lineTo(x(p),y(p));
  previous=p;
 }
 ctx.stroke();
 if(values.length<=500)for(const p of values){ctx.beginPath();ctx.arc(x(p),y(p),2,0,Math.PI*2);ctx.fill()}
 ctx.fillStyle="#a1b1c1";ctx.font="10px system-ui";ctx.textAlign="left";ctx.fillText(graphTime(first),left,height-7);
 if(last!==first){ctx.textAlign="right";ctx.fillText(graphTime(last),width-right,height-7)}
 const current=points[points.length-1];
 const lastMeasured=values[values.length-1];
 note.textContent=(current.value===null?"Latest sample missing; last measured "+graphValue(lastMeasured.value,spec.unit)+" at "+graphTime(lastMeasured.time):"Latest "+graphValue(current.value,spec.unit))+" · "+values.length+"/"+points.length+" measured"+(missing?" · "+missing+" missing":"");
}
function explicitStatisticsPath(raw){
 const value=String(raw||"").trim();
 if(!value.startsWith("/")||!value.endsWith(".csv")||value.length>4096||/[\u0000-\u001f\u007f]/.test(value)||value.split("/").some(part=>part===".."||part==="."))return "";
 const parts=value.split("/").filter(Boolean);
 return parts.length&&parts[parts.length-1]!==".csv"?"/"+parts.join("/"):"";
}
function statisticsScope(){
 const key=statisticsState.key,range=Number(E("stats-range").value),view=E("stats-export-view").value;
 if(key===null||!(key===""||own(state.profiles,key))||!Number.isSafeInteger(range)||range<60||range>86400||!["history","summary"].includes(view))return null;
 return {key,range_seconds:range,view};
}
function renderStatisticsExport(){
 const scope=statisticsScope(),sig=JSON.stringify(scope);
 if(sig!==statisticsExport.scope){
  statisticsExport.scope=sig;statisticsExport.request++;statisticsExport.pending=false;
  E("stats-export-result").replaceChildren();E("stats-export-coverage").replaceChildren();
 }
 E("stats-export").disabled=!scope||statisticsExport.pending||!explicitStatisticsPath(E("stats-export-destination").value);
 E("stats-export-destination").disabled=statisticsExport.pending;
 E("stats-export-view").disabled=statisticsExport.pending;E("stats-profile").disabled=statisticsExport.pending;E("stats-range").disabled=statisticsExport.pending;
 E("stats-export-scope").textContent=scope?(scope.key?displayName(state.profiles[scope.key],scope.key)+" and host":"Host only")+" · "+Math.round(scope.range_seconds/60)+" minutes · "+(scope.view==="history"?"History":"Summary"):"No selected scope.";
}
function renderSampleCoverage(history){
 const target=E("stats-sample-coverage");target.replaceChildren();
 if(!history){target.textContent="No sample coverage reported.";return}
 const bySeries=normalizeHistory(history),labels={"graph-host-cpu":"Host CPU","graph-host-ram":"Host RAM","graph-host-rx":"Network receive","graph-host-tx":"Network transmit","graph-host-disk":"Available disk","graph-instance-cpu":"Server CPU","graph-instance-ram":"Server RAM","graph-instance-players":"Player count","graph-instance-tick":"Tick rate","graph-instance-uptime":"Uptime"};
 const rows=seriesSpecs.filter(spec=>statisticsState.key||!spec.id.startsWith("graph-instance-")).map(spec=>{
  const points=bySeries[spec.id]||[],valid=points.filter(x=>x.value!==null).length,missing=points.length-valid;
  return labels[spec.id]+": "+valid+" observed / "+missing+" missing";
 });
 target.append(el("p","Graph sample coverage"+(history.downsampled===true?" (downsampled response)":"")+"; absent series have no samples, not invented zero."),el("p",rows.join(" · ")));
}
function exportCoverageRows(data,key){
 const raw=data?.aggregates;if(!raw||typeof raw!=="object"||Array.isArray(raw))return [];
 return Object.entries(raw).filter(([name,row])=>typeof name==="string"&&row&&typeof row==="object"&&(name.startsWith("host.")||key&&name.startsWith("profile."+key+"."))).map(([name,row])=>{
  const valid=row.observed_count;
  const missing=row.missing_count;
  const total=row.exported_rows;
  const safe=n=>Number.isSafeInteger(n)&&n>=0?n:null;
  return {name:name.startsWith("host.")?"Host "+name.slice(5):"Server "+name.slice(("profile."+key+".").length),valid:safe(valid),missing:safe(missing),nonfinite:safe(row.nonfinite_count),total:safe(total),coverage:row.coverage==="full_retained_range"?"Full retained range":row.coverage==="exported_observations_only"?"Exported observations only":"Coverage not reported"};
 });
}
function renderStatisticsReceipt(result,scope,destination){
 const wrap=E("stats-export-result"),coverage=E("stats-export-coverage");wrap.replaceChildren();coverage.replaceChildren();
 if(!result||typeof result!=="object"||result.view!==scope.view||explicitStatisticsPath(result.file)!==destination||typeof result.schema!=="string"||!Number.isSafeInteger(result.exported_rows)||result.exported_rows<0){
  wrap.append(el("p","No matching CSV export receipt was reported. Check the local destination before retrying.","warn"));return;
 }
 wrap.append(el("p","Local CSV export receipt reported.","ok"));
 const rows=[["File",result.file],["Format",result.view],["Schema",result.schema],["History sample rows",result.exported_rows],["CSV data rows",scope.view==="summary"?result.metric_count:result.exported_rows],["Metrics",result.metric_count],["Retained samples",result.retained_sample_count],["Downsampled",result.downsampled===true?"Yes":result.downsampled===false?"No":"Not reported"],["Aggregate scope",result.aggregate_scope]];
 for(const [label,value] of rows)if(typeof value==="string"||typeof value==="number"&&Number.isFinite(value)){const div=el("div",null,"stat");div.append(el("span",label),el("span",String(value)));wrap.append(div)}
 const data=exportCoverageRows(result,scope.key);
 if(data.length){
  coverage.append(el("h3","Reported aggregate sample coverage"));
  for(const row of data){const div=el("div",null,"stat");div.append(el("span",row.name),el("span",(row.valid===null?"—":row.valid)+" observed · "+(row.missing===null?"—":row.missing)+" missing · "+(row.nonfinite===null?"—":row.nonfinite)+" nonfinite"+(row.total===null?"":" · "+row.total+" sample rows")+" · "+row.coverage));coverage.append(div)}
 }else coverage.append(el("p","No per-metric aggregate coverage reported.","hint"));
}
async function exportStatistics(){
 const scope=statisticsScope(),destination=explicitStatisticsPath(E("stats-export-destination").value);
 if(!scope||!destination||statisticsExport.pending)return;
 const n=++statisticsExport.request;statisticsExport.pending=true;renderStatisticsExport();
 E("stats-export-result").textContent="Preparing local CSV report…";E("stats-export-coverage").replaceChildren();
 try{
  const result=await api("metrics_export",{...scope,destination});
  if(n!==statisticsExport.request||JSON.stringify(scope)!==statisticsExport.scope)return;
  renderStatisticsReceipt(result,scope,destination);
 }catch(error){if(n===statisticsExport.request)E("stats-export-result").textContent=error.message}
 finally{if(n===statisticsExport.request){statisticsExport.pending=false;renderStatisticsExport()}}
}
E("stats-export-view").addEventListener("change",renderStatisticsExport);
E("stats-export-destination").addEventListener("input",()=>{E("stats-export-result").replaceChildren();E("stats-export-coverage").replaceChildren();renderStatisticsExport()});
E("stats-export").addEventListener("click",exportStatistics);
function renderStatistics(){
 const history=statisticsState.history,series=history?normalizeHistory(history):{};
 for(const spec of seriesSpecs)drawStatChart(spec,series[spec.id]||[]);
 renderStatisticsExport();renderSampleCoverage(history);
}
async function readMetrics(force=false){
 if(state.activeView!=="stats"||statisticsState.reading||(!force&&Date.now()-statisticsState.lastRead<4000))return;
 const key=statisticsState.key,range_seconds=Number(E("stats-range").value);
 if(!Number.isSafeInteger(range_seconds)||range_seconds<60||range_seconds>86400)return;
 statisticsState.range=range_seconds;const n=++statisticsState.request;statisticsState.reading=true;statisticsState.lastRead=Date.now();E("stats-refresh").disabled=true;
 try{
  const result=await api("metrics",{key,range_seconds});
  if(n!==statisticsState.request||key!==statisticsState.key||range_seconds!==Number(E("stats-range").value))return;
  statisticsState.history=result;const persistence=result?.persistence;
  E("stats-persistence").textContent=persistence?.enabled===true?"Local history persistence enabled"+(persistence.last_saved_utc?" · Last saved "+String(persistence.last_saved_utc):" · Save not yet reported")+(persistence.last_error?" · Persistence needs attention":""):persistence?.enabled===false?"Local history persistence disabled.":"History persistence status not reported.";
  const points=normalizeHistory(result),total=Math.max(0,...seriesSpecs.map(s=>points[s.id].length));
  E("stats-status").textContent=total?"Sample history loaded":"No samples in range";E("stats-status").className="pill "+(total?"ok":"warn");
  E("stats-note").textContent=total?total+" recorded time points in selected range. Host and process measurements may have individual gaps.":"No samples have been recorded for this selection.";
  renderStatistics();
 }catch(error){
  if(n===statisticsState.request){statisticsState.history=null;E("stats-status").textContent="History unavailable";E("stats-status").className="pill warn";E("stats-note").textContent=error.message;E("stats-persistence").textContent="History persistence status unavailable.";renderStatistics()}
 }finally{if(n===statisticsState.request){statisticsState.reading=false;E("stats-refresh").disabled=false}}
}
E("stats-profile").addEventListener("change",()=>{statisticsState.key=E("stats-profile").value;statisticsState.request++;statisticsState.reading=false;statisticsState.history=null;statisticsState.lastRead=0;renderStatistics();readMetrics(true)});
E("stats-range").addEventListener("change",()=>{statisticsState.request++;statisticsState.reading=false;statisticsState.history=null;statisticsState.lastRead=0;renderStatistics();readMetrics(true)});
E("stats-refresh").addEventListener("click",()=>readMetrics(true));
window.addEventListener("resize",()=>{if(state.activeView==="stats")renderStatistics()});

// Common commands are catalogue-defined typed operations. Unknown descriptor
// types or unsupported native operations remain disabled; there is no raw input
// that can become a shell or unrestricted console command.
const commandState={key:"",commands:[],values:Object.create(null),reading:false,submitting:false,request:0,lastRead:0,signature:"",forks:[],openGroups:new Set()};
function commandProfiles(reset=true){
 const select=E("command-profile"),prior=select.value||commandState.key||state.selected;
 const items=Object.entries(state.profiles).map(([key,p])=>[key,displayName(p,key)]);
 const existing=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(existing)!==JSON.stringify(items))select.replaceChildren(...items.map(([key,label])=>new Option(label,key)));
 if(items.some(([key])=>key===prior))select.value=prior;
 select.disabled=!items.length;
 if(select.value!==commandState.key){commandState.key=select.value;commandState.commands=[];commandState.forks=[];commandState.signature="";commandState.request++;commandState.reading=false;commandState.lastRead=0;commandState.values=Object.create(null);E("command-result").textContent="No command submitted for this profile.";renderCommands();if(reset)readCommands(true)}
 E("command-refresh").disabled=!commandState.key||commandState.reading;
}
function commandId(command){return command?.id===undefined||command?.id===null?"":String(command.id)}
function commandForks(command){
 const legacy={byond_goon_start:"goonstation",byond_goon_map:"goonstation",byond_tg_config:"tgstation",byond_tg_data_backup:"tgstation"};
 const raw=command?.forks??command?.fork??command?.project_ids??command?.project_id??command?.fork_scope??command?.scope??legacy[command?.id];
 const entries=Array.isArray(raw)?raw:raw===undefined||raw===null?[]:[raw];
 const seen=new Set();
 return entries.flatMap(value=>{
  let key=typeof value==="object"&&value!==null?String(value.id??value.key??value.name??""):String(value);
  const label=typeof value==="object"&&value!==null?String(value.label??value.name??key):key;
  key=key.trim().toLowerCase();if(!key||seen.has(key))return [];seen.add(key);
  return [{key,label:typeof value==="string"?forkLabel(key):label.trim()||key}];
 });
}
function forkLabel(key){return ({tgstation:"/tg/station",paradise:"Paradise Station",goonstation:"Goonstation",baystation12:"Baystation 12",vgstation13:"/vg/station 13","ss14-persistence":"SS14 Persistence"})[key]||key;}
function refreshCommandForks(){
 const select=E("command-fork"),prior=select.value,scopes=new Map();
 const engine=state.profiles[commandState.key]?.engine;
 for(const fork of commandState.forks)if(typeof fork==="string"&&(engine==="ss14"?fork==="ss14-persistence":engine==="byond"?fork!=="ss14-persistence":false))scopes.set(fork,forkLabel(fork));
 for(const row of commandState.commands)for(const fork of commandForks(row))if(!scopes.has(fork.key))scopes.set(fork.key,fork.label);
 const opts=[["","All reported scopes"],...Array.from(scopes).sort((a,b)=>a[1].localeCompare(b[1])),["__unspecified__","Generic / no fork scope reported"]];
 const old=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(old)!==JSON.stringify(opts))select.replaceChildren(...opts.map(([v,l])=>new Option(l,v)));
 select.value=opts.some(([v])=>v===prior)?prior:"";
 select.disabled=!commandState.commands.length;
 E("command-fork-hint").textContent=scopes.size?"Filter reported fork/project scope; the selected runtime still determines actual executable support.":"No fork scope metadata was reported by this catalogue. Engine-specific and documented-only rows remain distinct.";
}
function commandCategory(command){
 const explicit=command.category||command.group;
 const kind=String(command.kind||"");
 let category=explicit||(!["","native","typed","command","operation"].includes(kind.toLowerCase())?kind:"");
 if(!category){
  const op=String(command.operation||command.id||"").toLowerCase().replace(/[-_.]/g," ");
  category=/\b(whitelist|blacklist|ban|unban|kick|access)\b/.test(op)?"Access control":/\b(backup|restore|checkpoint|recovery)\b/.test(op)?"Save and recovery":/\b(start|stop|restart|build|shutdown)\b/.test(op)?"Server lifecycle":/\b(status|diagnostics|info|players|metrics|announce|announcement)\b/.test(op)?"Server operations":"Other commands";
 }
 return String(category).replace(/[_-]+/g," ").replace(/\b\w/g,s=>s.toUpperCase());
}
function commandParams(command){
 const raw=command.parameters;
 if(raw===undefined||raw===null)return [];
 let params=[];
 if(Array.isArray(raw))params=raw.map(p=>typeof p==="object"&&p!==null?p:{name:"",type:""});
 else if(raw.type==="object"&&raw.properties&&typeof raw.properties==="object")params=Object.entries(raw.properties).map(([name,p])=>Object.assign({},p,{name,required:Array.isArray(raw.required)&&raw.required.includes(name),nullable:Array.isArray(p.type)&&p.type.includes("null"),type:Array.isArray(p.type)?p.type.find(t=>t!=="null"):p.type}));
 else if(typeof raw==="object")params=Object.entries(raw).map(([name,p])=>typeof p==="object"&&p!==null?Object.assign({name},p):{name,type:p});
 else return [{name:"",type:""}];
 return params.map(p=>{
  const name=String(p.name||p.id||p.key||""),type=String(p.type||p.kind||"").toLowerCase();
  return Object.assign({},p,{name,type});
 });
}
function parameterType(p){
 const allowed=["string","text","integer","int","number","float","boolean","bool","enum","select","choice"];
 if(!p.name||!allowed.includes(p.type)||!/^[-_A-Za-z0-9]{1,80}$/.test(p.name))return "";
 return p.type;
}
function parameterChoices(p){
 const choices=p.options||p.choices||p.values||p.enum;
 return Array.isArray(choices)?choices.map(x=>typeof x==="object"&&x!==null?{value:x.value??x.id,label:x.label??x.name??x.value??x.id}:{value:x,label:x}).filter(x=>x.value!==undefined&&x.value!==null):[];
}
function commandParameterValue(command,p){
 const values=commandState.values[commandId(command)]||{};
 return own(values,p.name)?values[p.name]:p.default??p.default_value??(p.type==="boolean"||p.type==="bool"?false:"");
}
function setCommandParameter(command,p,value){
 const id=commandId(command);if(!own(commandState.values,id))commandState.values[id]=Object.create(null);
 commandState.values[id][p.name]=value;
}
function commandPayload(command){
 const params=commandParams(command),result=Object.create(null),seen=new Set();
 for(const p of params){
  const type=parameterType(p);if(!type||seen.has(p.name))throw Error("Unsupported or duplicate parameter definition.");
  seen.add(p.name);const value=commandParameterValue(command,p),blank=value===undefined||value===null||value==="";
  if(type==="boolean"||type==="bool"){result[p.name]=value===true;continue}
  if(blank){if(p.required===true)throw Error("Enter "+(p.label||p.name)+".");if(p.nullable===true)result[p.name]=null;continue}
  if(["integer","int","number","float"].includes(type)){
   const n=typeof value==="number"?value:Number(String(value).trim());
   if(!Number.isFinite(n)||(["integer","int"].includes(type)&&!Number.isSafeInteger(n)))throw Error("Invalid number for "+(p.label||p.name)+".");
   const min=p.min??p.minimum,max=p.max??p.maximum;
   if(Number.isFinite(min)&&n<min||Number.isFinite(max)&&n>max)throw Error("Number outside the reported bounds for "+(p.label||p.name)+".");
   result[p.name]=n;continue;
  }
  if(["enum","select","choice"].includes(type)){
   const chosen=parameterChoices(p).find(x=>String(x.value)===String(value));
   if(!chosen)throw Error("Select a supported choice for "+(p.label||p.name)+".");
   result[p.name]=chosen.value;continue;
  }
  let text=String(value);const maxLength=p.max_length??p.maxLength;
  if(Number.isSafeInteger(maxLength)&&text.length>maxLength)throw Error("Text is too long: "+(p.label||p.name)+".");
  if(p.required===true&&!text.trim())throw Error("Enter "+(p.label||p.name)+".");
  result[p.name]=text;
 }
 return result;
}
function validCommand(command){
 const operation=String(command.operation||"").toLowerCase();
 if(command.supported!==true||!commandId(command)||!operation||/^(?:raw|shell|exec|console|raw_console|raw_command|run_command|shell_command|execute_command)$/.test(operation)||commandState.submitting||!commandState.key)return false;
 try{commandPayload(command);return true}catch(_){return false}
}
function makeParameter(command,p,button){
 const type=parameterType(p),label=el("label",p.label||p.name||"Unknown parameter");
 if(!type){label.append(el("div","Unsupported parameter definition.","warn"));return label}
 let input;
 if(["enum","select","choice"].includes(type)){
  input=el("select");if(p.required!==true)input.append(new Option("Not specified",""));
  for(const option of parameterChoices(p))input.append(new Option(String(option.label),String(option.value)));
 }else if(type==="text"&&p.multiline===true){input=el("textarea")}
 else{input=el("input");input.type=["boolean","bool"].includes(type)?"checkbox":["integer","int","number","float"].includes(type)?"number":"text";
  if(input.type==="number"){input.step=["integer","int"].includes(type)?"1":"any";if(Number.isFinite(p.min??p.minimum))input.min=p.min??p.minimum;if(Number.isFinite(p.max??p.maximum))input.max=p.max??p.maximum}
  if(input.type==="text"){input.autocomplete="off";if(Number.isSafeInteger(p.max_length??p.maxLength))input.maxLength=p.max_length??p.maxLength}
 }
 const value=commandParameterValue(command,p);
 if(input.type==="checkbox")input.checked=value===true;
 else input.value=value===null||value===undefined?"":String(value);
 input.disabled=command.supported!==true||commandState.submitting;
 input.required=p.required===true;
 input.addEventListener("input",()=>{setCommandParameter(command,p,input.type==="checkbox"?input.checked:input.value);button.disabled=!validCommand(command)});
 input.addEventListener("change",()=>{setCommandParameter(command,p,input.type==="checkbox"?input.checked:input.value);button.disabled=!validCommand(command)});
 label.append(input);if(p.description||p.help)label.append(el("small",p.description||p.help));
 return label;
}
function renderCommands(){
 refreshCommandForks();
 const query=E("command-filter").value.trim().toLowerCase(),scope=E("command-fork").value,groups=new Map();
 for(const command of commandState.commands){
  const category=commandCategory(command);
  const forks=commandForks(command);
  if(scope==="__unspecified__"?forks.length:scope&&forks.length&&!forks.some(f=>f.key===scope))continue;
  const searchable=[displayName(command),command.description,category,command.engine,command.operation,command.id,...forks.map(f=>f.label)].filter(Boolean).join(" ").toLowerCase();
  if(query&&!searchable.includes(query))continue;
  if(!groups.has(category))groups.set(category,[]);groups.get(category).push(command);
 }
 const output=[];
 for(const [category,commands] of groups){
  const section=el("details",null,"commandgroup");section.open=commandState.openGroups.has(category)||commandState.openGroups.size===0;
  const summary=el("summary",category+" · "+commands.length+" command(s)");section.append(summary);
  section.addEventListener("toggle",()=>{if(section.open)commandState.openGroups.add(category);else commandState.openGroups.delete(category)});
  for(const command of commands){
   const card=el("div",null,"commandcard"),bar=el("div",null,"banner");
   bar.append(el("h3",displayName(command,commandId(command)||"Command")),el("span",command.supported===true?"Supported":"Unavailable","pill "+(command.supported===true?"ok":"warn")));card.append(bar);
   if(command.description)card.append(el("p",command.description));
   const scopeLabels=commandForks(command).map(f=>f.label);
   const detail=[command.engine?labelEngine(command.engine):"",scopeLabels.length?"Scope: "+scopeLabels.join(", "):"Fork scope not reported",command.availability?"Availability: "+String(command.availability):"",command.operation?"Operation: "+command.operation:""].filter(Boolean).join(" · ");
   if(detail)card.append(el("small",detail));
   if(command.evidence||command.reason)card.append(el("small",typeof (command.evidence||command.reason)==="object"?JSON.stringify(command.evidence||command.reason):command.evidence||command.reason));
   const button=el("button",command.action_label||"Run typed command",command.supported===true?"primary":"minor");
   const params=commandParams(command),form=el("div",null,"grid");
   for(const parameter of params)form.append(makeParameter(command,parameter,button));
   if(params.length)card.append(form);
   button.disabled=!validCommand(command);button.addEventListener("click",()=>runCommand(command));
   card.append(button);section.append(card);
  }
  output.push(section);
 }
 E("command-groups").replaceChildren(...(output.length?output:[el("div",(query||scope)?"No matching commands.":"No typed command records reported.","empty")]));
 E("command-refresh").disabled=!commandState.key||commandState.reading;
}
async function readCommands(force=false){
 if(state.activeView!=="commands"||commandState.reading||(!force&&Date.now()-commandState.lastRead<10000))return;
 const key=commandState.key;if(!key||!own(state.profiles,key)){commandState.commands=[];E("command-status").textContent="Choose a profile";renderCommands();return}
 const n=++commandState.request;commandState.reading=true;commandState.lastRead=Date.now();E("command-refresh").disabled=true;
 try{
  const result=await api("commands",{key});
  if(n!==commandState.request||key!==commandState.key)return;
  const list=array(result.commands).filter(command=>commandId(command));
  const forks=Array.isArray(result.forks)?result.forks.filter(x=>typeof x==="string"):[];
  const signature=JSON.stringify([list,forks]);
  commandState.commands=list;commandState.forks=forks;E("command-status").textContent=list.length+" reported · "+list.filter(x=>x.supported===true).length+" supported";E("command-status").className="pill "+(list.some(x=>x.supported===true)?"ok":"warn");
  if(signature!==commandState.signature||force){commandState.signature=signature;renderCommands()}
 }catch(error){
  if(n===commandState.request){commandState.commands=[];commandState.forks=[];commandState.signature="";E("command-status").textContent="Catalogue unavailable";E("command-status").className="pill warn";E("command-result").textContent=error.message;renderCommands()}
 }finally{if(n===commandState.request){commandState.reading=false;E("command-refresh").disabled=false}}
}
async function runCommand(command){
 if(!validCommand(command))return;
 const key=commandState.key,id=commandId(command),parameters=commandPayload(command);
 // Verify the current catalogue still advertises this exact supported ID.
 if(!commandState.commands.some(row=>commandId(row)===id&&row.supported===true))return;
 commandState.submitting=true;renderCommands();E("command-result").textContent="Submitting "+displayName(command,id)+"…";
 try{
  const result=await api("command_action",{key,id,parameters});
  if(key===commandState.key)E("command-result").textContent=typeof result==="string"?result:JSON.stringify(result,null,2);
  notice(responseMessage(result,"Typed command submitted. See the reported result."),"success");
  refresh();if(key===commandState.key){commandState.lastRead=0;readCommands(true)}
 }catch(error){if(key===commandState.key)E("command-result").textContent=error.message;notice(error.message,"error")}
 finally{commandState.submitting=false;renderCommands()}
}
E("command-profile").addEventListener("change",()=>{commandProfiles();readCommands(true)});
E("command-filter").addEventListener("input",renderCommands);
E("command-fork").addEventListener("change",renderCommands);
E("command-refresh").addEventListener("click",()=>readCommands(true));

// Receipt display is deliberately allowlisted. Never render arbitrary event
// payloads, raw identifiers, error strings, game chat, commands or paths.
const activityState={key:"",events:[],summary:null,request:0,loading:false,lastRead:0,loaded:false};
const activityOperations=new Set("start stop restart save-profile remove-profile create-profile acquire build backup verify-backup restore pin-backup unpin-backup retention-preview retention-apply cleanup announce pause-lobby resume-lobby operator-announce operator-pause-lobby operator-resume-lobby operator-status connectivity-check launch-client install update map-select export-config import-config runtime-select native-request save delete-profile profile-save download install-release acquisition backup-verify backup-pin backup-retention retention-plan operator-request launch connect start-server stop-server restart-server".split(" "));
const activityStatuses=new Set("requested started succeeded failed held cancelled applied dispatched rejected error complete verified restored archived removed retained running stopped unavailable pending ok success done queued in_progress ready".split(" "));
const activityOrigins=new Set("manager native backup acquisition adapter retention installer".split(" "));
const activityDetails=new Set("completed not-available identity-mismatch port-in-use stale busy failed-verification permission-denied cancelled-by-owner not-qualified invalid-input held-by-native io-error unsupported partial no-change already-running not-running not-authorized pending unknown timed-out checksum-mismatch capacity-limit source-retained no-native-response".split(" "));
const activityMetrics=new Set("bytes bytes_freed files elapsed_seconds pid udp_port status_port items removed retained archived count attempt exit_code".split(" "));
function validReceipt(r){
 return r&&r.schema==="station-operator-activity.v1"&&Number.isSafeInteger(r.sequence)&&r.sequence>0&&typeof r.created_at_utc==="string"&&r.created_at_utc.length<=64&&Number.isFinite(Date.parse(r.created_at_utc))&&activityOperations.has(r.operation)&&activityStatuses.has(r.status)&&activityOrigins.has(r.origin);
}
function safeReceipt(r){
 if(!validReceipt(r))return null;
 const metric={};for(const [k,v] of Object.entries(r.metrics||{}))if(activityMetrics.has(k)&&typeof v==="number"&&Number.isFinite(v))metric[k]=v;
 const ref=v=>typeof v==="string"&&/^[a-f0-9]{64}$/.test(v)?v.slice(0,12):"";
 return {sequence:r.sequence,created_at_utc:r.created_at_utc,operation:r.operation,status:r.status,origin:r.origin,detail_code:activityDetails.has(r.detail_code)?r.detail_code:null,profile_ref:ref(r.profile_ref),correlation_ref:ref(r.correlation_ref),metrics:metric};
}
function activityProfiles(){
 const select=E("activity-profile"),prior=select.value;
 const items=[["","All managed profiles"],...Object.entries(state.profiles).map(([k,p])=>[k,displayName(p,k)])];
 const old=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(old)!==JSON.stringify(items))select.replaceChildren(...items.map(([k,v])=>new Option(v,k)));
 if(items.some(([k])=>k===prior))select.value=prior;
 if(select.value!==activityState.key){activityState.key=select.value;activityState.events=[];activityState.summary=null;activityState.request++;activityState.loading=false;activityState.loaded=false;activityState.lastRead=0;renderActivity();readActivity(true)}
}
function activityHuman(value){return String(value||"").replace(/[-_]+/g," ").replace(/\b\w/g,c=>c.toUpperCase())}
function activitySelect(id,rows,set){
 const select=E(id),prior=select.value,values=new Set(rows.filter(v=>set.has(v)));
 const items=[["","All "+(id==="activity-operation"?"operations":"outcomes")],...Array.from(values).sort().map(v=>[v,activityHuman(v)])];
 const old=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(old)!==JSON.stringify(items))select.replaceChildren(...items.map(([k,v])=>new Option(v,k)));
 select.value=items.some(([k])=>k===prior)?prior:"";
}
function renderActivity(){
 const s=activityState.summary,rows=activityState.events;
 const status=E("activity-status");status.textContent=activityState.loading?"Reading activity":activityState.loaded?"Local receipts":"Not available";status.className="pill "+(activityState.loaded?"ok":"warn");
 E("activity-refresh").disabled=activityState.loading;
 E("activity-summary").replaceChildren(...[["Retained receipts",Number.isSafeInteger(s?.retained_events)?String(s.retained_events):"—"],["History storage",byteLabel(s?.stored_bytes)],["Storage limit",byteLabel(s?.capacity_bytes)],["Retained segments",Number.isSafeInteger(s?.segments)?String(s.segments):"—"]].map(([name,val])=>{const div=el("div",null,"metric");div.append(el("small",name),el("strong",val));return div}));
 activitySelect("activity-operation",rows.map(r=>r.operation),activityOperations);activitySelect("activity-outcome",rows.map(r=>r.status),activityStatuses);
 const op=E("activity-operation").value,outcome=E("activity-outcome").value;
 const list=rows.filter(r=>(!op||r.operation===op)&&(!outcome||r.status===outcome));
 E("activity-scope-note").textContent=(activityState.loaded?list.length+" displayed of "+rows.length+" recent validated receipts. ":"")+"Counts describe retained records only, not all-time operation statistics. Profile and operation references are hashed.";
 const nodes=list.map(row=>{
  const card=el("div",null,"job"),header=el("div",null,"row"),success=/^(succeeded|complete|verified|restored|applied|ok|success|done|ready|archived|removed|retained|stopped)$/.test(row.status),failure=/^(failed|held|rejected|error|unavailable|cancelled)$/.test(row.status);
  header.append(el("strong",activityHuman(row.operation)),el("span",activityHuman(row.status),"pill "+(success?"ok":failure?"warn":"info")));card.append(header);
  card.append(el("small","Receipt "+row.sequence+" · "+new Date(row.created_at_utc).toLocaleString()+" · "+activityHuman(row.origin)));
  if(row.detail_code)card.append(el("p",activityHuman(row.detail_code)));
  const metrics=Object.entries(row.metrics);if(metrics.length){const details=el("div",null,"row");for(const [name,value] of metrics){const val=name==="bytes"||name==="bytes_freed"?byteLabel(value):name==="elapsed_seconds"?value+" s":String(value);details.append(el("span",activityHuman(name)+": "+val,"pill"))}card.append(details)}
  const refs=[row.profile_ref?"Profile ref "+row.profile_ref:"",row.correlation_ref?"Operation ref "+row.correlation_ref:""].filter(Boolean);if(refs.length)card.append(el("small",refs.join(" · ")));
  return card;
 });
 E("activity-events").replaceChildren(...(nodes.length?nodes:[el("div",activityState.loaded?"No matching retained receipts.":"Operator activity is not currently available.","empty")]));
}
async function readActivity(force=false){
 if(state.activeView!=="activity"||activityState.loading||(!force&&Date.now()-activityState.lastRead<5000))return;
 const key=activityState.key,limit=Number(E("activity-limit").value),n=++activityState.request;
 activityState.loading=true;activityState.lastRead=Date.now();renderActivity();
 try{
  const result=await api("activity",{key,limit});
  if(n!==activityState.request||key!==activityState.key)return;
  if(!Array.isArray(result?.events)||!result.summary||typeof result.summary!=="object")throw Error("Activity receipts unavailable.");
  activityState.events=result.events.map(safeReceipt).filter(Boolean).sort((a,b)=>b.sequence-a.sequence).slice(0,limit);
  activityState.summary=result.summary;activityState.loaded=true;renderActivity();
 }catch(_){
  if(n===activityState.request){activityState.events=[];activityState.summary=null;activityState.loaded=false;renderActivity()}
 }finally{if(n===activityState.request){activityState.loading=false;renderActivity()}}
}
E("activity-profile").addEventListener("change",activityProfiles);
E("activity-limit").addEventListener("change",()=>{activityState.request++;activityState.loading=false;readActivity(true)});
E("activity-operation").addEventListener("change",renderActivity);
E("activity-outcome").addEventListener("change",renderActivity);
E("activity-refresh").addEventListener("click",()=>readActivity(true));

const mapState={catalog:[],preview:null,zoom:1,request:0,profile:"",mode:"live",
 live:null,liveKey:"",liveRequest:0,liveBusy:false,liveMap:"",liveGrid:"",player:"",following:false,liveZoom:1};
function idText(id){return id===undefined||id===null?"":String(id)}
function mapProfiles(){
 const selector=E("map-profile"),old=selector.value||state.selected;
 selector.replaceChildren(...Object.entries(state.profiles).map(([k,p])=>new Option(displayName(p,k),k)));
 if(old&&state.profiles[old])selector.value=old;
 mapActive();
}
function mapActive(){
 const key=E("map-profile").value||state.selected,i=state.instances[key]||{},p=state.profiles[key],actual=i.status?.map??i.map;
 E("map-active").textContent=actual?"Active server map: "+actual+" (native status name)":isRunning(i)?"Server running; active map name unavailable.":"Server stopped or no active map reported."+(p?.map?" Configured next map: "+p.map:"");
}
function clearMapCanvas(message){
 const cv=E("map-canvas"),ctx=cv.getContext("2d");
 cv.width=Math.max(300,Math.min(1000,(E("map-scroll").clientWidth||700)-4));cv.height=280;
 ctx.fillStyle="#0c111a";ctx.fillRect(0,0,cv.width,cv.height);
 ctx.fillStyle="#a1b1c1";ctx.font="14px system-ui";ctx.textAlign="center";
 ctx.fillText(message,cv.width/2,cv.height/2,cv.width-20);
 E("map-legend").replaceChildren();
}
function resetLive(key){
 mapState.live=null;mapState.liveKey=key;mapState.liveRequest++;mapState.liveBusy=false;
 mapState.liveMap="";mapState.liveGrid="";mapState.player="";mapState.following=false;mapState.liveZoom=1;
 E("live-map-choice").replaceChildren();E("live-grid-choice").replaceChildren();E("live-player-list").replaceChildren();
 E("live-map-status").textContent="Waiting for live feed";E("live-map-status").className="pill";E("live-map-refresh").disabled=false;
 E("live-player-info").textContent="No tracked player selected.";
 updateLiveButtons();
}
function activateMapMode(explicit){
 const key=E("map-profile").value;
 mapState.mode=E("map-mode").value==="static"?"static":"live";
 const live=mapState.mode==="live";
 E("map-live-controls").hidden=!live;E("map-static-controls").hidden=live;
 E("map-caption").textContent=live?"Live terrain schematic and observed player locations. This is not native sprite art.":"Installed map file schematic only — not the current running world, player positions or live damage.";
 E("map-canvas").setAttribute("aria-label",live?"Live station and observed player overhead schematic":"Static installed map terrain schematic");
 if(live){
  // Never show an installed file or a previous profile's players as live data.
  if(mapState.liveKey!==key||explicit)resetLive(key);
  clearMapCanvas("Waiting for a fresh live map snapshot");
  E("map-info").textContent="Reading native live map feed…";
  pollLiveMap(true);
 }else{
  // Invalidate any response from the previous mode before starting the static preview.
  mapState.liveRequest++;mapState.liveBusy=false;mapState.live=null;
  if(mapState.profile!==key||!mapState.catalog.length){scanMapTab()}
  else if(mapState.preview){renderMapCanvas()}
  else{clearMapCanvas("Choose an installed map file");E("map-info").textContent="Select an installed map file to decode."}
 }
}
async function scanMapTab(){
 const key=E("map-profile").value,p=state.profiles[key];mapState.profile=key;mapState.preview=null;mapState.catalog=[];
 E("map-choice").replaceChildren();E("map-grid").replaceChildren();E("map-info").textContent="Scanning installed map files…";E("map-scan").disabled=true;
 clearMapCanvas("Scanning installed map files");
 const n=++mapState.request;
 try{
  if(!p)throw Error("Choose a saved server profile.");
  const result=await api("map_catalog",{profile:p});
  if(n!==mapState.request||mapState.mode!=="static"||E("map-profile").value!==key)return;
  mapState.catalog=result.maps||[];
  E("map-choice").replaceChildren(...mapState.catalog.map(m=>new Option((m.selectable?"":"[Preview only] ")+m.name,m.id)));
  const active=state.instances[key]?.status?.map;
  const pick=mapState.catalog.find(m=>m.id===active||m.name===active)||mapState.catalog.find(m=>m.id===p.map);
  if(pick)E("map-choice").value=pick.id;
  E("map-info").textContent=mapState.catalog.length+" actual local map files/registered maps.";
  E("map-use").disabled=!mapState.catalog.find(m=>String(m.id)===E("map-choice").value)?.selectable;
  if(mapState.catalog.length)await loadMapPreview();
  else clearMapCanvas("No installed maps reported");
 }catch(e){if(n===mapState.request&&mapState.mode==="static"){E("map-info").textContent=e.message;clearMapCanvas("Static preview unavailable")}}
 finally{E("map-scan").disabled=false}
}
async function loadMapPreview(){
 const key=E("map-profile").value,p=state.profiles[key],id=E("map-choice").value;
 if(!p||!id)return;
 const n=++mapState.request;mapState.preview=null;E("map-preview-load").disabled=true;E("map-info").textContent="Decoding local map geometry…";
 clearMapCanvas("Decoding installed map file");
 try{const d=await api("map_preview",{profile:p,map_id:id});
  if(n!==mapState.request||mapState.mode!=="static"||E("map-profile").value!==key)return;
  mapState.preview=d;mapState.zoom=1;
  E("map-grid").replaceChildren(...(d.grids||[]).map(g=>new Option(g.name+" · "+g.tiles+" terrain tiles",g.id)));
  renderMapCanvas();
 }catch(e){if(n===mapState.request&&mapState.mode==="static"){E("map-info").textContent=e.message;clearMapCanvas("Static preview unavailable")}}
 finally{E("map-preview-load").disabled=false;E("map-use").disabled=!mapState.catalog.find(m=>String(m.id)===id)?.selectable}
}
function renderMapCanvas(){
 if(mapState.mode==="live"){renderLiveCanvas();return}
 const d=mapState.preview,g=d?.grids?.find(x=>String(x.id)===E("map-grid").value);
 if(!g){clearMapCanvas("Select an installed map grid");return}
 const [x0,y0,x1,y1]=g.bounds,w=Math.max(1,x1-x0),h=Math.max(1,y1-y0);
 const holder=E("map-scroll"),cv=E("map-canvas"),fit=Math.min(Math.max(300,holder.clientWidth-16)/w,650/h,22);
 const scale=Math.max(.1,Math.min(64,fit*mapState.zoom,7000/w,7000/h));
 cv.width=Math.max(1,Math.ceil(w*scale));cv.height=Math.max(1,Math.ceil(h*scale));
 const ctx=cv.getContext("2d");ctx.fillStyle="#0c111a";ctx.fillRect(0,0,cv.width,cv.height);
 const used=new Set();
 for(const [y,left,right,tile] of g.runs){const style=d.legend[String(tile)];used.add(String(tile));ctx.fillStyle=style?.color||"#666";ctx.fillRect((left-x0)*scale,(y1-y-1)*scale,Math.max(1,(right-left)*scale),Math.max(1,scale))}
 for(const e of (g.markers||[])){
  const x=(e.x-x0)*scale,y=(y1-e.y)*scale;if(x<0||y<0||x>cv.width||y>cv.height)continue;
  const w2=e.kind==="wall"?Math.max(1,scale*.85):e.kind==="door"||e.kind==="window"?Math.max(1,scale*.65):Math.max(1,scale*.20);
  ctx.fillStyle=e.kind==="wall"?"#dbe0e6":e.kind==="door"?"#ffc86c":e.kind==="window"?"#75d8df":"#d1d9e0";
  ctx.fillRect(x-w2/2,y-w2/2,w2,w2);
 }
 E("map-info").textContent=d.map.name+" · "+g.name+" · "+w+" × "+h+" tiles · "+g.tiles+" non-space tiles. "+d.note;
 E("map-legend").replaceChildren(...[...used].slice(0,60).map(key=>{const data=d.legend[key];const span=el("span",data?.name||"Unknown tile","pill");span.style.borderLeft="7px solid "+(data?.color||"#666");return span}));
}
function useMap(){
 const key=E("map-profile").value,m=mapState.catalog.find(x=>String(x.id)===E("map-choice").value);
 if(mapState.mode!=="static"||!m?.selectable||!state.profiles[key])return;
 if(isRunning(state.instances[key]||{})){notice("Stop this instance before changing the next-start map.","error");return;}
 selectProfile(key);E("map").value=m.id;state.dirty=true;renderSelected();notice("Map selected for next start. Save profile to apply.");
}
function liveMaps(){return Array.isArray(mapState.live?.maps)?mapState.live.maps:[]}
function liveMap(){return liveMaps().find(m=>idText(m.id)===mapState.liveMap)}
const WORLD_OVERVIEW="__map_world_overview__";
function liveGrid(){return (liveMap()?.grids||[]).find(g=>idText(g.id)===mapState.liveGrid)}
function livePlayers(){
 // Keep every reported identity, including EVA and unplaced sessions.
 const result=[],seen=new Set();
 for(const p of (Array.isArray(mapState.live?.players)?mapState.live.players:[])){
  const id=idText(p.id);
  if(!id||seen.has(id))continue;
  seen.add(id);result.push(p);
 }
 return result;
}
function playerPlacement(p){
 if(!p)return {space:"unplaced",plot:false};
 const map=liveMaps().find(m=>idText(m.id)===idText(p.map_id));
 const grid=(map?.grids||[]).find(g=>idText(g.id)===idText(p.grid_id));
 const coordinates=p.position_available!==false&&Number.isFinite(p.x)&&Number.isFinite(p.y);
 const space=String(p.coordinate_space|| (grid&&coordinates?"grid":"unplaced")).toLowerCase();
 if(space==="grid"&&map&&grid&&coordinates){
  const tileSize=p.tile_size??grid.tile_size;
  if(Number.isFinite(tileSize)&&tileSize>0)return {space,map,grid,x:p.x/tileSize,y:p.y/tileSize,plot:true};
 }
 if(space==="map"&&map&&coordinates)return {space,map,grid,x:p.x,y:p.y,plot:true};
 return {space,map,grid,x:p.x,y:p.y,plot:false};
}
function gridTransform(g){
 const o=g?.origin,x=Array.isArray(o)?o[0]:o?.x,y=Array.isArray(o)?o[1]:o?.y;
 const rotation=g?.rotation??g?.rotation_radians??g?.rotation_rad,tile=g?.tile_size;
 if(![x,y,rotation,tile].every(Number.isFinite)||tile<=0)return null;
 return {x,y,tile,cos:Math.cos(rotation),sin:Math.sin(rotation)};
}
function worldPoint(t,x,y){
 return {x:t.x+t.tile*(t.cos*x-t.sin*y),y:t.y+t.tile*(t.sin*x+t.cos*y)};
}
function playerWorld(p,map){
 const place=playerPlacement(p);
 if(!place.plot||idText(place.map.id)!==idText(map.id))return null;
 if(place.space==="map")return {x:place.x,y:place.y};
 const transform=gridTransform(place.grid);
 return transform?worldPoint(transform,place.x,place.y):null;
}
function truncationNote(m,g){
 return [mapState.live,m,g].some(x=>x?.truncated===true||x?.tiles_truncated===true||x?.markers_truncated===true||x?.players_truncated===true||x?.positions_truncated===true||x?.grids_truncated===true||x?.maps_truncated===true)?" · Snapshot truncated; display is incomplete":"";
}
function selectedLivePlayer(){return livePlayers().find(p=>idText(p.id)===mapState.player)}
function chooseOptions(select,values,preferred,label){
 const ids=values.map(x=>idText(x.id));
 // Keep keyboard focus while the native snapshots arrive. Rebuild options only
 // when identities or names actually changed, then restore the exact choice.
 const items=values.map(x=>[idText(x.id),label(x)]);
 const existing=Array.from(select.options).map(o=>[o.value,o.textContent]);
 if(JSON.stringify(existing)!==JSON.stringify(items))select.replaceChildren(...items.map(([value,text])=>new Option(text,value)));
 select.value=ids.includes(idText(preferred))?idText(preferred):ids[0]||"";
 select.disabled=ids.length===0;
 return select.value;
}
function updateLiveButtons(){
 const p=selectedLivePlayer(),available=mapState.live?.available===true,players=livePlayers(),hasGrid=Boolean(liveMap());
 E("live-map-choice").disabled=!available||!liveMaps().length;
 E("live-grid-choice").disabled=!available||!liveMap();
 E("live-player-list").disabled=!available||!players.length;
 E("live-player-prev").disabled=!available||!players.length;
 E("live-player-next").disabled=!available||!players.length;
 E("live-follow").disabled=!available||!playerPlacement(p).plot;
 E("live-overview").disabled=!available||!hasGrid;
 E("live-follow").textContent=mapState.following?"Following selected player":"Follow selected player";
 E("live-follow").setAttribute("aria-pressed",String(mapState.following));
 E("live-overview").setAttribute("aria-pressed",String(!mapState.following));
}
function synchronizeLive(){
 const maps=liveMaps(),players=livePlayers();
 const previousPlayer=mapState.player,nextPlayer=players.find(p=>idText(p.id)===previousPlayer);
 // Never silently move the user's follow camera to another player.
 if(mapState.following&&!nextPlayer){mapState.following=false;mapState.player="";E("live-player-info").textContent="The followed player is no longer present in this snapshot."}
 if(mapState.following&&nextPlayer){
  const placement=playerPlacement(nextPlayer);
  if(placement.plot){mapState.liveMap=idText(placement.map.id);mapState.liveGrid=placement.space==="grid"?idText(placement.grid.id):WORLD_OVERVIEW}
  else mapState.following=false;
 }
 mapState.liveMap=chooseOptions(E("live-map-choice"),maps,mapState.liveMap,m=>displayName(m,idText(m.id)));
 const grids=liveMap()?[{id:WORLD_OVERVIEW,name:"All loaded grids / map-world overview"},...(liveMap().grids||[])]:[];
 mapState.liveGrid=chooseOptions(E("live-grid-choice"),grids,mapState.liveGrid,g=>g.id===WORLD_OVERVIEW?g.name:displayName(g,idText(g.id))+" · "+fmt(Array.isArray(g.tiles)?g.tiles.length:g.tiles)+" tiles");
 mapState.player=chooseOptions(E("live-player-list"),players,mapState.player,p=>{
  const m=maps.find(m=>idText(m.id)===idText(p.map_id));
  const g=m?.grids?.find(g=>idText(g.id)===idText(p.grid_id));
  const place=playerPlacement(p);
  const location=place.plot?displayName(m,idText(p.map_id))+(place.space==="grid"?" / "+displayName(g,idText(p.grid_id)):" / map-world"):"unplaced / no matching coordinates";
  return displayName(p,idText(p.id))+" · "+location;
 });
 if(!players.length)E("live-player-info").textContent="No tracked player positions in this snapshot.";
 else if(previousPlayer&&!nextPlayer)E("live-player-info").textContent="Previous player no longer reported. Choose a player to follow.";
 else playerInfo();
 updateLiveButtons();
 renderLiveCanvas();
}
function playerInfo(){
 const p=selectedLivePlayer();
 const place=playerPlacement(p);
 E("live-player-info").textContent=p?(mapState.following?"Following ":"Selected ")+displayName(p,idText(p.id))+(place.plot?" at "+place.x.toFixed(1)+", "+place.y.toFixed(1)+" ("+(place.space==="grid"?"grid tiles":"map-world units")+")":" · No plottable native position reported."):"No tracked player selected.";
}
function liveUnavailable(reason){
 mapState.live=null;mapState.following=false;mapState.player="";mapState.liveMap="";mapState.liveGrid="";
 for(const id of ["live-map-choice","live-grid-choice","live-player-list"])E(id).replaceChildren();
 E("live-map-status").textContent="Live feed unavailable";E("live-map-status").className="pill warn";
 E("live-player-info").textContent="No live positions available.";
 E("map-info").textContent=String(reason||"The native live map feed has not reported data. Select Installed map preview to inspect local files.");
 updateLiveButtons();clearMapCanvas("No fresh live map data");
}
async function pollLiveMap(manual=false){
 if(state.activeView!=="maps"||mapState.mode!=="live"||mapState.liveBusy)return;
 const key=E("map-profile").value;
 if(!key||!state.profiles[key]){liveUnavailable("Choose a saved server profile.");return}
 if(mapState.liveKey!==key)resetLive(key);
 const request=++mapState.liveRequest;mapState.liveBusy=true;
 E("live-map-refresh").disabled=true;
 try{
  const data=await api("live_map",{key});
  if(request!==mapState.liveRequest||state.activeView!=="maps"||mapState.mode!=="live"||E("map-profile").value!==key)return;
  if(data.available!==true){liveUnavailable(data.reason);return}
  mapState.live=data;
  const age=Number.isFinite(data.age_seconds)&&data.age_seconds>=0?data.age_seconds.toFixed(1)+" s ago":"Age not reported";
  E("live-map-status").textContent="Live snapshot · "+age+truncationNote();E("live-map-status").className="pill ok";
  synchronizeLive();
 }catch(e){
  if(request===mapState.liveRequest&&mapState.mode==="live"&&E("map-profile").value===key)liveUnavailable(e.message);
 }finally{
  if(request===mapState.liveRequest){mapState.liveBusy=false;E("live-map-refresh").disabled=false}
 }
}
function boundsOf(g){
 const b=g?.bounds;if(!b)return null;
 const values=Array.isArray(b)?b:[b.min_x,b.min_y,b.max_x,b.max_y];
 if(values.length!==4||!values.every(Number.isFinite)||values[2]<=values[0]||values[3]<=values[1])return null;
 return values;
}
function terrainRuns(g){
 if(Array.isArray(g.runs)&&g.runs.length)return g.runs.map(r=>Array.isArray(r)?r:[r.y,r.x,r.x+r.length,r.tile]);
 if(Array.isArray(g.tiles))return g.tiles.map(t=>Array.isArray(t)?[t[1],t[0],t[0]+1,t[2]]:[t.y,t.x,t.x+1,t.tile]);
 return [];
}
function tileColor(value,fallback="#69717c"){
 return typeof value==="string"&&/^#[0-9a-fA-F]{3,8}$/.test(value)?value:fallback;
}
function renderLiveCanvas(){
 if(mapState.mode!=="live"||!mapState.live?.available)return;
 let m=liveMap(),g=liveGrid(),target=mapState.following?selectedLivePlayer():null;
 if(m&&mapState.liveGrid===WORLD_OVERVIEW){renderWorldCanvas(m,target);return}
 if(!m||!g){E("map-info").textContent="The live snapshot contains no selected loaded grid.";clearMapCanvas("No loaded grid reported");return}
 const b=boundsOf(g);
 if(!b){E("map-info").textContent="Selected loaded grid has no valid terrain bounds.";clearMapCanvas("Grid terrain unavailable");return}
 let [x0,y0,x1,y1]=b;
 const w=x1-x0,h=y1-y0,holder=E("map-scroll"),cv=E("map-canvas"),viewWidth=Math.max(300,(holder.clientWidth||700)-12),viewHeight=650;
 let scale,ox=x0,top=y1,width,height;
 if(target){
  // Grid-local floating point coordinates from the live feed; camera is
  // centered even if the player is outside the known terrain bounds.
  scale=Math.max(2,Math.min(64,16*mapState.liveZoom));
  width=Math.min(1500,Math.floor(viewWidth));height=viewHeight;
  const focus=playerPlacement(target);ox=focus.x-width/(2*scale);top=focus.y+height/(2*scale);
 }else{
  const fit=Math.min(viewWidth/w,viewHeight/h,22);
  scale=Math.max(.01,Math.min(64,fit*mapState.liveZoom,3500/w,3500/h));
  width=Math.max(1,Math.ceil(w*scale));height=Math.max(1,Math.ceil(h*scale));
 }
 cv.width=width;cv.height=height;
 let ctx=cv.getContext("2d");ctx.fillStyle="#0c111a";ctx.fillRect(0,0,width,height);
 const legend=Object.assign({},mapState.live.legend||{},m.legend||{},g.legend||{}),used=new Set();
 for(const r of terrainRuns(g)){
  const [y,left,right,tile]=r;
  if(!Number.isFinite(y)||!Number.isFinite(left)||!Number.isFinite(right)||right<=left)continue;
  const x=(left-ox)*scale,py=(top-y-1)*scale,rw=(right-left)*scale;
  if(x+rw<0||x>width||py+scale<0||py>height)continue;
  let style=legend[idText(tile)];used.add(idText(tile));ctx.fillStyle=tileColor(typeof style==="string"?style:style?.color);
  ctx.fillRect(x,py,Math.max(1,rw),Math.max(1,scale));
 }
 for(const e of (Array.isArray(g.markers)?g.markers:[])){
  if(!Number.isFinite(e.x)||!Number.isFinite(e.y))continue;
  const x=(e.x-ox)*scale,y=(top-e.y)*scale;
  if(x<0||y<0||x>width||y>height)continue;
  const size=e.kind==="wall"?Math.max(1,scale*.85):e.kind==="door"||e.kind==="window"?Math.max(1,scale*.65):Math.max(1,scale*.20);
  ctx.fillStyle=e.kind==="wall"?"#dbe0e6":e.kind==="door"?"#ffc86c":e.kind==="window"?"#75d8df":"#d1d9e0";
  ctx.fillRect(x-size/2,y-size/2,size,size);
 }
 const here=livePlayers().filter(p=>{const place=playerPlacement(p);return place.plot&&place.space==="grid"&&idText(p.map_id)===mapState.liveMap&&idText(p.grid_id)===mapState.liveGrid});
 // Draw observed players only. No guessed position from a name or player count.
 for(const p of here){
  const place=playerPlacement(p),x=(place.x-ox)*scale,y=(top-place.y)*scale;
  if(x<0||y<0||x>width||y>height)continue;
  const focus=target&&idText(p.id)===idText(target.id);
  const radius=focus?7:5;
  ctx.fillStyle=focus?"#52dfb8":"#64a9ff";
  ctx.strokeStyle="#0c111a";ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,radius,0,Math.PI*2);ctx.fill();ctx.stroke();
  if(focus){ctx.strokeStyle="#52dfb8";ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(x,y,radius+4,0,Math.PI*2);ctx.stroke()}
  if(target||scale>=4){
   const label=displayName(p,idText(p.id)).slice(0,80);
   ctx.font="12px system-ui";ctx.textAlign="left";ctx.lineWidth=3;ctx.strokeStyle="#0c111a";ctx.fillStyle="#f1f7ff";
   const tx=Math.max(2,Math.min(width-10,x+radius+4)),ty=Math.max(12,Math.min(height-4,y-8));
   ctx.strokeText(label,tx,ty,Math.max(10,width-tx));ctx.fillText(label,tx,ty,Math.max(10,width-tx));
  }
 }
 E("map-info").textContent=displayName(m,idText(m.id))+" · "+displayName(g,idText(g.id))+" · "+w+" × "+h+" terrain bounds · "+fmt(Array.isArray(g.tiles)?g.tiles.length:g.tiles)+" reported tiles · "+here.length+" tracked player position(s) on this grid · "+(target?"Centered follow":"Grid overview")+truncationNote(m,g);
 const items=[...used].slice(0,60).map(key=>{const data=legend[key],span=el("span",typeof data==="string"?"Tile "+key:data?.name||"Tile "+key,"pill");span.style.borderLeft="7px solid "+tileColor(typeof data==="string"?data:data?.color);return span});
 if(here.length){const mark=el("span","Reported player","pill");mark.style.borderLeft="7px solid #64a9ff";items.push(mark)}
 if(target){const mark=el("span","Followed player","pill");mark.style.borderLeft="7px solid #52dfb8";items.push(mark)}
 E("map-legend").replaceChildren(...items);
}
function renderWorldCanvas(m,target){
 const grids=(Array.isArray(m.grids)?m.grids:[]).map(g=>({g,t:gridTransform(g),b:boundsOf(g)})).filter(o=>o.t&&o.b);
 const observed=livePlayers().map(p=>({p,position:playerWorld(p,m)})).filter(x=>x.position);
 const points=[];
 for(const {t,b} of grids)for(const x of [b[0],b[2]])for(const y of [b[1],b[3]])points.push(worldPoint(t,x,y));
 for(const {position} of observed)points.push(position);
 const camera=target?playerWorld(target,m):null;
 if(!points.length){E("map-info").textContent="No world-positioned grid geometry or player locations reported. Choose a loaded grid for its local schematic.";clearMapCanvas("Map-world geometry unavailable");return}
 let x0=Math.min(...points.map(p=>p.x)),y0=Math.min(...points.map(p=>p.y)),x1=Math.max(...points.map(p=>p.x)),y1=Math.max(...points.map(p=>p.y));
 x0-=1;y0-=1;x1+=1;y1+=1;
 const w=x1-x0,h=y1-y0,holder=E("map-scroll"),cv=E("map-canvas"),vw=Math.max(300,(holder.clientWidth||700)-12),vh=650;
 let scale,ox=x0,top=y1,width,height;
 if(camera){scale=Math.max(2,Math.min(64,16*mapState.liveZoom));width=Math.min(1500,Math.floor(vw));height=vh;ox=camera.x-width/(2*scale);top=camera.y+height/(2*scale)}
 else{const fit=Math.min(vw/w,vh/h,22);scale=Math.max(.01,Math.min(64,fit*mapState.liveZoom,3500/w,3500/h));width=Math.max(1,Math.ceil(w*scale));height=Math.max(1,Math.ceil(h*scale))}
 cv.width=width;cv.height=height;
 const ctx=cv.getContext("2d"),used=new Map();
 ctx.fillStyle="#0c111a";ctx.fillRect(0,0,width,height);
 for(const {g,t} of grids){
  const legend=Object.assign({},mapState.live.legend||{},m.legend||{},g.legend||{});
  // Local grid tile units -> actual map-world coordinates -> screen pixels.
  const factor=scale*t.tile;
  ctx.setTransform(factor*t.cos,-factor*t.sin,-factor*t.sin,-factor*t.cos,(t.x-ox)*scale,(top-t.y)*scale);
  for(const r of terrainRuns(g)){
   const [y,left,right,tile]=r;if(![y,left,right].every(Number.isFinite)||right<=left)continue;
   const style=legend[idText(tile)],color=tileColor(typeof style==="string"?style:style?.color);
   used.set(idText(tile),[typeof style==="object"?style?.name||"Tile "+idText(tile):"Tile "+idText(tile),color]);
   ctx.fillStyle=color;ctx.fillRect(left,y,right-left,1);
  }
  for(const e of (Array.isArray(g.markers)?g.markers:[])){
   if(!Number.isFinite(e.x)||!Number.isFinite(e.y))continue;
   const size=e.kind==="wall"?.85:e.kind==="door"||e.kind==="window"?.65:.20;
   ctx.fillStyle=e.kind==="wall"?"#dbe0e6":e.kind==="door"?"#ffc86c":e.kind==="window"?"#75d8df":"#d1d9e0";
   ctx.fillRect(e.x-size/2,e.y-size/2,size,size);
  }
 }
 ctx.setTransform(1,0,0,1,0,0);
 for(const {p,position} of observed){
  const x=(position.x-ox)*scale,y=(top-position.y)*scale;
  if(x<0||y<0||x>width||y>height)continue;
  const focused=target&&idText(p.id)===idText(target.id),radius=focused?7:5;
  ctx.fillStyle=focused?"#52dfb8":"#64a9ff";ctx.strokeStyle="#0c111a";ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,radius,0,Math.PI*2);ctx.fill();ctx.stroke();
  if(focused){ctx.strokeStyle="#52dfb8";ctx.beginPath();ctx.arc(x,y,radius+4,0,Math.PI*2);ctx.stroke()}
  if(camera||scale>=4){
   const label=displayName(p,idText(p.id)).slice(0,80);ctx.font="12px system-ui";ctx.textAlign="left";ctx.lineWidth=3;ctx.strokeStyle="#0c111a";ctx.fillStyle="#f1f7ff";
   const tx=Math.max(2,Math.min(width-10,x+radius+4)),ty=Math.max(12,Math.min(height-4,y-8));ctx.strokeText(label,tx,ty,Math.max(10,width-tx));ctx.fillText(label,tx,ty,Math.max(10,width-tx));
  }
 }
 const total=(m.grids||[]).length;
 E("map-info").textContent=displayName(m,idText(m.id))+" · Map-world "+(camera?"centered follow":"overview")+" · "+grids.length+"/"+total+" grids with reported transforms · "+observed.length+" world-positioned players"+(grids.length<total?" · Other grids are omitted because their native transforms are unavailable.":"")+truncationNote(m);
 const items=[...used.values()].slice(0,60).map(([name,color])=>{const span=el("span",name,"pill");span.style.borderLeft="7px solid "+color;return span});
 if(observed.length){const mark=el("span","Reported player","pill");mark.style.borderLeft="7px solid #64a9ff";items.push(mark)}
 if(camera){const mark=el("span","Followed player","pill");mark.style.borderLeft="7px solid #52dfb8";items.push(mark)}
 E("map-legend").replaceChildren(...items);
}
function chooseLiveMap(){
 mapState.liveMap=E("live-map-choice").value;mapState.liveGrid="";mapState.following=false;mapState.liveZoom=1;
 synchronizeLive();
}
function chooseLiveGrid(){
 mapState.liveGrid=E("live-grid-choice").value;mapState.following=false;mapState.liveZoom=1;
 updateLiveButtons();playerInfo();renderLiveCanvas();
}
function chooseLivePlayer(){
 mapState.player=E("live-player-list").value;playerInfo();
 if(mapState.following){mapState.liveZoom=1;synchronizeLive()}
 else updateLiveButtons();
}
function startFollowing(){
 const p=selectedLivePlayer();if(!p)return;
 if(!playerPlacement(p).plot){mapState.following=false;playerInfo();updateLiveButtons();renderLiveCanvas();return}
 mapState.following=true;mapState.liveZoom=1;synchronizeLive();
}
function stepPlayer(direction){
 const players=livePlayers();if(!players.length)return;
 const at=players.findIndex(p=>idText(p.id)===mapState.player);
 const next=at<0?(direction>0?0:players.length-1):(at+direction+players.length)%players.length;
 mapState.player=idText(players[next].id);startFollowing();
}
E("map-profile").addEventListener("change",()=>{mapState.request++;activateMapMode(true);mapActive()});
E("map-mode").addEventListener("change",()=>{mapState.request++;activateMapMode(true)});
E("map-scan").onclick=scanMapTab;E("map-preview-load").onclick=loadMapPreview;E("map-choice").onchange=loadMapPreview;E("map-grid").onchange=renderMapCanvas;E("map-use").onclick=useMap;
E("live-map-refresh").onclick=()=>pollLiveMap(true);E("live-map-choice").onchange=chooseLiveMap;E("live-grid-choice").onchange=chooseLiveGrid;
E("live-player-list").onchange=chooseLivePlayer;E("live-player-list").ondblclick=startFollowing;
E("live-player-list").addEventListener("keydown",event=>{if(event.key==="Enter"){event.preventDefault();startFollowing()}});
E("live-follow").onclick=startFollowing;
E("live-overview").onclick=()=>{mapState.following=false;mapState.liveZoom=1;playerInfo();updateLiveButtons();renderLiveCanvas()};
E("live-player-prev").onclick=()=>stepPlayer(-1);E("live-player-next").onclick=()=>stepPlayer(1);
E("map-plus").onclick=()=>{if(mapState.mode==="live")mapState.liveZoom=Math.min(16,mapState.liveZoom*1.4);else mapState.zoom=Math.min(16,mapState.zoom*1.4);renderMapCanvas()};
E("map-minus").onclick=()=>{if(mapState.mode==="live")mapState.liveZoom=Math.max(.2,mapState.liveZoom/1.4);else mapState.zoom=Math.max(.2,mapState.zoom/1.4);renderMapCanvas()};
E("map-fit").onclick=()=>{mapState.zoom=1;mapState.liveZoom=1;renderMapCanvas()};
setInterval(()=>{if(state.activeView==="maps"&&mapState.mode==="live")pollLiveMap()},2500);
for(const button of document.querySelectorAll("[data-view]"))button.addEventListener("click",()=>showView(button.dataset.view));
E("profile-form").addEventListener("submit",event=>event.preventDefault());
for(const k of [...strFields,...numberFields,...boolFields,"engine","args"]){
 E(k).addEventListener("input",()=>{state.dirty=true;renderSelected();if(state.draft)renderProfiles()});
}
E("engine").addEventListener("change",()=>{updateEngineFields();if(E("engine").value==="ss14")readMaps(false)});
E("runtime").addEventListener("change",()=>{if(E("engine").value==="ss14")readMaps(false)});
E("runtimes").addEventListener("change",updateEngineFields);
E("new-profile").addEventListener("click",newProfile);
E("load-runtime").addEventListener("click",useRuntime);
E("scan-runtimes").addEventListener("click",discover);
E("scan-maps").addEventListener("click",()=>readMaps());
E("refresh").addEventListener("click",()=>{refresh();engineStatus()});
E("refresh-engines").addEventListener("click",engineStatus);
E("refresh-catalog").addEventListener("click",refreshCatalog);
E("refresh-choices").addEventListener("click",()=>{if(state.selectedProject)chooseProject(state.selectedProject)});
E("choice-select").addEventListener("change",describeChoice);
E("acquire").addEventListener("click",acquire);
E("to-operations").addEventListener("click",()=>showView("operations"));
E("cleanup").addEventListener("click",cleanup);
E("copy-address").addEventListener("click",()=>copy(E("copy-address").dataset.address));
E("copy-log").addEventListener("click",()=>copy(displayedLog()));
E("download-log").addEventListener("click",downloadLog);
E("diagnostics").addEventListener("click",runDiagnostics);
E("logs").addEventListener("click",fetchProfileLog);
E("log-filter").addEventListener("input",updateLogFilter);
E("log-severity").addEventListener("change",updateLogFilter);
E("log-clear-filter").addEventListener("click",()=>{E("log-filter").value="";E("log-severity").value="all";updateLogFilter()});
for(const action of ["save","start","stop","restart","build"])E(action).addEventListener("click",()=>profileAction(action));
(async()=>{
 renderSelected();showProfileLog("");notice("Loading the local console…");
 await Promise.allSettled([refresh(),discover(),engineStatus()]);
 if(E("notice").textContent==="Loading the local console…")notice("Select an existing profile, or acquire a project and create a profile.");
 if(!state.selected&&state.runtimes.length&&!Object.keys(state.profiles).length){
  newProfile();const runtime=state.runtimes[0].runtime||state.runtimes[0].path||state.runtimes[0].directory;
  if(runtime){E("runtimes").value=runtime;useRuntime()}
 }
 setInterval(refresh,4000);
})();
</script>
</body>
</html>
"""
