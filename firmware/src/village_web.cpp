#include "village_web.h"

#include "village_config.h"
#include "village_layout.h"

#include <Arduino.h>
#include <ESPmDNS.h>
#include <WebServer.h>
#include <WiFi.h>

namespace village::web {
namespace {
constexpr uint32_t kTestTimeoutMs = 30 * 60 * 1000;
constexpr size_t kHouseCount = 24;
constexpr const char* kChainNames[] = {"A", "B", "C", "D"};
constexpr const char* kChainPins[] = {"D0", "D1", "D2", "D3"};

WebServer server(80);
bool started = false;
bool announced = false;
bool testActive = false;
uint32_t lastRequest = 0;
TestMode modes[kHouseCount + 1]{};  // Indexed by house ID; slot 0 unused.
LightingTime shown{};
bool clockSynced = false;

const char kPage[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nordic Advent Village</title>
<style>
:root{--ink:#1c2e39;--muted:#5a6b75;--paper:#f4f6f5;--line:#c9d4d6;--on:#b3462c}
*{box-sizing:border-box}body{margin:0;font:15px system-ui,sans-serif;color:var(--ink);background:var(--paper)}
header{padding:16px 18px;background:#22313c;color:#fbf5eb}
h1{margin:0;font-size:20px}#status{margin-top:4px;color:#cfd8dc;font-size:13px}
main{padding:14px 18px;max-width:980px}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:14px}
button,select{font:inherit;padding:7px 12px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink)}
button.primary{background:var(--on);border-color:var(--on);color:#fff}
.chain{margin:16px 0 6px;font-weight:700}.chain span{color:var(--muted);font-weight:400}
.houses{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px}
.house{min-width:0;background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px}
.house b{display:block}.house small{color:var(--muted)}.house select{width:100%;min-width:0;margin-top:6px}
.house.forced{border-color:var(--on);box-shadow:0 0 0 1px var(--on)}
.off main .houses{opacity:.55}
</style></head><body>
<header><h1>Nordic Advent Village</h1><div id="status">Connecting…</div></header>
<main>
<div class="bar">
<button id="toggle" class="primary">Start test mode</button>
<select id="all" aria-label="All houses"><option value="">Set all houses…</option></select>
<button id="identify">Identify all</button>
</div>
<div id="chains"></div>
<p><small>Test mode ends by itself after 30 minutes without changes, and the village goes back to the calendar.</small></p>
</main>
<script>
const labels={calendar:"Calendar",off:"Off",white:"Warm white",red:"Red",green:"Green",blue:"Blue",
reveal:"Reveal cycle",ember:"Ember glow",finale:"Finale",identify:"Identify"};
let state=null,busy=false;
const $=id=>document.getElementById(id);
function options(sel,value){if(!sel.dataset.filled){sel.dataset.filled=1;for(const m of state.modes){const o=document.createElement("option");o.value=m;o.textContent=labels[m]||m;sel.append(o)}}if(value!==undefined)sel.value=value}
async function post(path){busy=true;try{await fetch(path,{method:"POST"});}finally{busy=false}refresh()}
function render(){
 document.body.classList.toggle("off",!state.test);
 const clock=state.synced?(state.finale?"Christmas finale":state.day?`Calendar: December ${state.day}`:"Calendar: before December 1"):"Clock not synchronized yet";
 $("status").textContent=state.test?`Test mode · ends in ${Math.ceil(state.remaining/60)} min · ${clock}`:clock;
 $("toggle").textContent=state.test?"End test mode":"Start test mode";
 options($("all"),"");
 const root=$("chains");
 if(!root.childElementCount){
  for(const chain of state.chains){
   const head=document.createElement("div");head.className="chain";
   head.innerHTML=`Chain ${chain.name} <span>· ${chain.pin} · ${chain.houses.length} houses</span>`;
   const grid=document.createElement("div");grid.className="houses";
   for(const h of chain.houses){
    const card=document.createElement("div");card.className="house";card.id="h"+h.id;
    card.innerHTML=`<b>House ${String(h.id).padStart(2,"0")}</b><small>Opens December ${h.day}</small>`;
    const sel=document.createElement("select");sel.onchange=()=>post(`/mode?house=${h.id}&mode=${sel.value}`);
    card.append(sel);grid.append(card)}
   root.append(head,grid)}}
 for(const chain of state.chains)for(const h of chain.houses){
  const card=$("h"+h.id),sel=card.querySelector("select");
  options(sel);if(document.activeElement!==sel)sel.value=h.mode;
  card.classList.toggle("forced",state.test&&h.mode!=="calendar")}
}
async function refresh(){if(busy)return;try{state=await (await fetch("/state")).json();render()}catch(e){$("status").textContent="Village not reachable"}}
$("toggle").onclick=()=>post(`/test?on=${state&&state.test?0:1}`);
$("all").onchange=e=>{if(e.target.value)post(`/mode?house=all&mode=${e.target.value}`);e.target.value=""};
$("identify").onclick=()=>post("/mode?house=all&mode=identify");
refresh();setInterval(refresh,2000);
</script></body></html>)HTML";

void touch() {
  lastRequest = millis();
}

bool parseMode(const String& name, TestMode& mode) {
  for (uint8_t i = 0; i < static_cast<uint8_t>(TestMode::kCount); ++i) {
    if (name == testModeName(static_cast<TestMode>(i))) {
      mode = static_cast<TestMode>(i);
      return true;
    }
  }
  return false;
}

void endTest() {
  testActive = false;
  for (auto& mode : modes) mode = TestMode::kCalendar;
}

void sendState() {
  String body;
  body.reserve(2400);
  const uint32_t elapsed = millis() - lastRequest;
  const uint32_t remaining = testActive && elapsed < kTestTimeoutMs ? (kTestTimeoutMs - elapsed) / 1000 : 0;
  body += "{\"test\":";
  body += testActive ? "true" : "false";
  body += ",\"remaining\":" + String(remaining);
  body += ",\"synced\":";
  body += clockSynced ? "true" : "false";
  body += ",\"day\":" + String(shown.day);
  body += ",\"finale\":";
  body += shown.finale ? "true" : "false";
  body += ",\"modes\":[";
  for (uint8_t i = 0; i < static_cast<uint8_t>(TestMode::kCount); ++i) {
    if (i) body += ',';
    body += '"';
    body += testModeName(static_cast<TestMode>(i));
    body += '"';
  }
  body += "],\"chains\":[";
  bool firstChain = true;
  for (size_t chain = 0; chain < 4; ++chain) {
    if (kChains[chain][0] == 0) continue;
    if (!firstChain) body += ',';
    firstChain = false;
    body += "{\"name\":\"";
    body += kChainNames[chain];
    body += "\",\"pin\":\"";
    body += kChainPins[chain];
    body += "\",\"houses\":[";
    for (size_t slot = 0; slot < kMaxChainHouses && kChains[chain][slot]; ++slot) {
      const auto id = kChains[chain][slot];
      if (slot) body += ',';
      body += "{\"id\":" + String(id) + ",\"day\":" + String(kHouses[id - 1].revealDay) +
              ",\"mode\":\"" + testModeName(modes[id]) + "\"}";
    }
    body += "]}";
  }
  body += "]}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", body);
}

void handleTest() {
  touch();
  const bool on = server.arg("on") == "1";
  if (on) {
    testActive = true;
    Serial.println("Test mode started from the web page.");
  } else {
    endTest();
    Serial.println("Test mode ended from the web page.");
  }
  sendState();
}

void handleMode() {
  touch();
  TestMode mode;
  if (!parseMode(server.arg("mode"), mode)) {
    server.send(400, "text/plain", "Unknown mode");
    return;
  }
  const String house = server.arg("house");
  if (house == "all") {
    for (size_t id = 1; id <= kHouseCount; ++id) modes[id] = mode;
  } else {
    const long id = house.toInt();
    if (id < 1 || id > static_cast<long>(kHouseCount)) {
      server.send(400, "text/plain", "Unknown house");
      return;
    }
    modes[id] = mode;
  }
  testActive = true;
  sendState();
}
}  // namespace

void start() {
  if (started) return;
  server.on("/", HTTP_GET, [] { server.send_P(200, "text/html", kPage); });
  server.on("/state", HTTP_GET, sendState);
  server.on("/test", HTTP_POST, handleTest);
  server.on("/mode", HTTP_POST, handleMode);
  server.onNotFound([] { server.send(404, "text/plain", "Not found"); });
  server.begin();
  started = true;
}

void announce() {
  if (announced) return;
  announced = true;
  if (MDNS.begin("village")) MDNS.addService("http", "tcp", 80);
  const IPAddress address = WiFi.getMode() == WIFI_AP ? WiFi.softAPIP() : WiFi.localIP();
  Serial.printf("Test page: http://village.local/ or http://%s/\n", address.toString().c_str());
}

void serve() {
  if (!started) return;
  server.handleClient();
  // Read the clock after handleClient(): a request just handled sets lastRequest,
  // and a time taken before it would make the unsigned difference wrap around.
  if (testActive && millis() - lastRequest >= kTestTimeoutMs) {
    endTest();
    Serial.println("Test mode timed out; back to the calendar.");
  }
}

void report(const LightingTime& time, bool synced) {
  shown = time;
  clockSynced = synced;
}

bool testing() {
  return testActive;
}

TestMode houseMode(int houseId) {
  return testActive && houseId >= 1 && houseId <= static_cast<int>(kHouseCount) ? modes[houseId]
                                                                                 : TestMode::kCalendar;
}
}  // namespace village::web
