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
  <button id="nav-operations" data-view="operations">Operations &amp; jobs</button>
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
          <button id="save" class="minor">Save profile</button>
          <a id="connect-link" hidden>Connect</a>
          <button id="copy-address" class="minor" hidden>Copy address</button>
        </div>
        <div id="live" class="metrics" aria-live="polite"></div>
        <div class="hint" id="profile-hint">Build and Host act on the saved profile. Status is observed independently of the command result.</div>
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
          <small>Port listening and recorded server status are local observations. The console does not configure your router, change firewall rules or prove Internet reachability.</small>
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
      <section class="panel">
        <div class="banner"><h2>Selected server log</h2><div class="row"><button id="logs" class="minor">Refresh log</button><button id="copy-log" class="minor">Copy</button></div></div>
        <pre id="log">Select a profile and refresh its log.</pre>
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
    <section id="view-operations" hidden>
      <section class="panel"><h2>Background jobs</h2><div class="hint">Acquisition, build and cleanup status is polled here without blocking the rest of the console.</div><div id="jobs"><div class="empty">No recorded jobs.</div></div></section>
      <section class="panel"><h2>Local services</h2><div id="services"></div></section>
      <section class="panel"><h2>Listening ports</h2><pre id="listeners">No data received.</pre></section>
      <section class="panel"><h2>Detected game processes</h2><pre id="processes">No data received.</pre></section>
      <section class="panel"><h2>Storage housekeeping</h2><p id="cleanup-policy" class="hint">Cleanup applies only the console's defined cleanup policy. It is a separate action and never runs automatically from this page.</p><button id="cleanup" class="danger">Run cleanup policy</button></section>
    </section>
  </article>
</main>
<script>
"use strict";
const E=id=>document.getElementById(id);
const state={profiles:{},instances:{},snapshot:{},runtimes:[],projects:[],choices:[],selected:"",selectedProject:"",choiceId:"",draft:false,dirty:false,formBase:{},profileBusy:false,acquireBusy:false,polling:false,activeView:"servers",engineBusy:false,catalogBusy:false,choiceRequest:0};
const strFields=["name","runtime","data","entry","executable","bind","map","preset","connect"];
const numberFields=["port","status_port","cpus","memory","auth"];
const boolFields=["whitelist","advertise","persistence","autosave","pause","rotation"];
const defaultProfile={name:"",engine:"ss14",runtime:"",data:"",entry:"",executable:"",args:[],port:12143,status_port:12143,bind:"127.0.0.1",map:"",preset:"",auth:1,whitelist:true,advertise:false,persistence:false,autosave:false,pause:false,rotation:false,connect:"",cpus:0,memory:0};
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
 for(const name of ["servers","projects","maps","operations"]){E("view-"+name).hidden=name!==view;E("nav-"+name).classList.toggle("active",view===name)}
 if(view==="projects"&&!state.projects.length&&!state.catalogBusy)refreshCatalog();
 if(view==="operations")refresh();
 if(view==="maps"){mapProfiles();activateMapMode(false)}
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
 E("log").textContent="Refresh the selected server's log.";
 renderProfiles();renderSelected();showView("servers");
 if(engineKey(state.profiles[key].engine)==="ss14")readMaps(false);
}
function newProfile(){
 state.selected="instance-"+Date.now().toString(36);state.draft=true;
 const p=Object.assign({},defaultProfile);
 p.name="New server";fillForm(p);state.dirty=true;
 E("log").textContent="Save this profile before reading logs.";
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
 E("logs").disabled=!available;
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
 const gameServices=services.filter(([name])=>!/(^|[-_. ])lci(?:[-_. ]|$)/i.test(String(name)));
 stats("services",gameServices.length?gameServices:[["Services","No observations"]]);
 const listeners=state.snapshot.listeners;
 E("listeners").textContent=Array.isArray(listeners)?listeners.map(l=>typeof l==="string"?l:JSON.stringify(l)).join("\n")||"No listening ports reported.":typeof listeners==="string"?listeners:"No data received.";
 const processes=array(state.snapshot.processes).filter(p=>!/(^|[-_. ])lci(?:[-_. ]|$)/i.test(typeof p==="string"?p.split(/\s+/)[0]:String(p.name||p.engine||"")));
 E("processes").textContent=processes.length?processes.map(p=>typeof p==="string"?p:[fmt(p.pid),labelEngine(p.engine),p.name||p.entry||p.dll||"",p.data||p.runtime||"",p.port?"game :"+p.port:"",p.status_port?"status :"+p.status_port:""].filter(Boolean).join("  ")).join("\n"):"No matching game process reported.";
 if(filled(state.snapshot.cleanup_policy))E("cleanup-policy").textContent=typeof state.snapshot.cleanup_policy==="string"?state.snapshot.cleanup_policy:JSON.stringify(state.snapshot.cleanup_policy);
}
function jobStatus(j){return String(j.status||j.state||"unknown")}
function jobClass(s){s=s.toLowerCase();return ["completed","complete","success","succeeded","done"].includes(s)?"ok":["failed","error","cancelled","held"].includes(s)?"bad":["active","running","queued","pending","in_progress","downloading","building"].includes(s)?"warn":""}
function jobNodes(){
 const jobs=array(state.snapshot.jobs);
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
function renderJobs(){E("jobs").replaceChildren(...jobNodes());E("project-jobs").replaceChildren(...jobNodes())}
async function refresh(){
 if(state.polling)return;state.polling=true;
 try{
  const snapshot=await api("snapshot");
  state.snapshot=snapshot;state.profiles=object(snapshot.profiles);state.instances=object(snapshot.instances);
  const status=E("dashboard-status");status.textContent="Local console connected";status.className="pill ok";
  if(!state.selected&&!state.draft&&Object.keys(state.profiles).length){selectProfile(Object.keys(state.profiles).find(k=>isRunning(state.instances[k]||{}))||Object.keys(state.profiles)[0])}
  renderProfiles();renderSelected();renderHost();renderJobs();if(state.activeView==="maps")mapActive();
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
E("copy-log").addEventListener("click",()=>copy(E("log").textContent));
for(const action of ["save","start","stop","restart","build","logs"])E(action).addEventListener("click",()=>profileAction(action));
(async()=>{
 renderSelected();notice("Loading the local console…");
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
