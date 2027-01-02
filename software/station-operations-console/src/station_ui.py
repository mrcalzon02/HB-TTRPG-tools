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
 for(const name of ["servers","projects","operations"]){E("view-"+name).hidden=name!==view;E("nav-"+name).classList.toggle("active",view===name)}
 if(view==="projects"&&!state.projects.length&&!state.catalogBusy)refreshCatalog();
 if(view==="operations")refresh();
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
  renderProfiles();renderSelected();renderHost();renderJobs();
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
