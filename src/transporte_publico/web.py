"""Trilingual page for ARA 1066 (EN default, PT, ES)."""
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 1066 — Public Transport Guide</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:radial-gradient(900px 500px at 8% -10%,#0d3b26,transparent),radial-gradient(800px 500px at 112% 112%,#083a33,transparent),#04120b;color:#ecfdf3}
.wrap{max-width:1120px;margin:auto;padding:22px}header{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}
.pill{display:inline-flex;flex-wrap:wrap;gap:6px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-radius:999px;padding:6px;backdrop-filter:blur(12px)}
.pill button{border:0;border-radius:999px;padding:8px 16px;background:transparent;color:#bbf7d0;font-weight:700;cursor:pointer}
.pill button.on{background:linear-gradient(90deg,#52e39a,#2dd4bf);color:#04120b}
h1{font-size:clamp(30px,5vw,52px);margin:18px 0 4px}.sub{color:#a7d7bc;max-width:740px;line-height:1.55}
.card{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:26px;padding:22px;backdrop-filter:blur(14px);margin-top:18px}
.planner{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.field{flex:1 1 200px;min-width:min(200px,100%)}.field label{display:block;font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:#8fe8bb;margin-bottom:6px}
select,textarea{width:100%;border-radius:16px;border:1px solid rgba(255,255,255,.22);background:#062015;color:#ecfdf3;padding:13px;font-size:16px}
textarea{min-height:110px;font-family:monospace;font-size:13px}
.swap{border:1px solid rgba(82,227,154,.6);background:rgba(82,227,154,.14);color:#52e39a;border-radius:999px;width:48px;height:48px;font-size:20px;cursor:pointer;flex:0 0 auto}
.btn{border:0;border-radius:999px;padding:13px 26px;font-weight:800;background:linear-gradient(90deg,#52e39a,#2dd4bf);color:#04120b;cursor:pointer;font-size:16px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(150px,100%),1fr));gap:14px;margin-top:18px}
.kpi{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:20px;padding:16px}
.kpi b{font-size:34px;display:block;color:#52e39a}.kpi span{color:#a7d7bc;font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.steps{margin-top:8px}.step{display:flex;gap:14px;flex-wrap:wrap;padding:14px 4px;border-bottom:1px dashed rgba(255,255,255,.16)}
.dot{flex:0 0 auto;width:18px;height:18px;border-radius:50%;background:#52e39a;border:3px solid #fff;margin-top:4px;box-shadow:0 0 14px #52e39a}
.step .grow{flex:1 1 220px;min-width:min(220px,100%)}.line{display:inline-block;background:rgba(82,227,154,.18);border:1px solid #52e39a;color:#a7f3cd;border-radius:999px;padding:2px 12px;font-weight:800;margin-bottom:5px}
.meta{color:#a7d7bc;line-height:1.55}.note{color:#8fbca4;font-size:14px;line-height:1.55;margin-top:16px}
details{margin-top:16px}summary{cursor:pointer;color:#8fe8bb;font-weight:700}
.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:18px}@media(max-width:860px){.grid{grid-template-columns:1fr}}
</style></head><body><div class="wrap">
<header><div class="pill"><strong style="padding:8px 10px">ARA 1066</strong></div>
<nav class="pill"><button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button></nav></header>
<h1 data-i18n="title"></h1><p class="sub" data-i18n="subtitle"></p>
<section class="card"><h2 data-i18n="planner"></h2>
<div class="planner">
<div class="field"><label for="origin" data-i18n="origin"></label><select id="origin"></select></div>
<button class="swap" id="swap" aria-label="swap">⇄</button>
<div class="field"><label for="dest" data-i18n="destination"></label><select id="dest"></select></div>
<button class="btn" id="run" data-i18n="plan"></button>
</div>
<div class="kpis">
<div class="kpi"><span data-i18n="totalTime"></span><b id="k-time">–</b></div>
<div class="kpi"><span data-i18n="totalFare"></span><b id="k-fare">–</b></div>
<div class="kpi"><span data-i18n="transfers"></span><b id="k-transfers">–</b></div>
<div class="kpi"><span data-i18n="waiting"></span><b id="k-wait">–</b></div>
</div>
<h2 data-i18n="itinerary"></h2><div class="steps" id="steps"></div><p id="msg" class="note"></p>
<details><summary data-i18n="ownNetwork"></summary><p class="note" data-i18n="ownHint"></p>
<textarea id="input"></textarea><br><button class="btn" id="runOwn" data-i18n="planOwn"></button></details>
</section>
<p class="note" data-i18n="limits"></p></div>
<script>
const I18N={
en:{title:"Public Transport Guide",subtitle:"Plan a trip across the network you provide: fastest route by estimated time — ride, expected wait (headway ÷ 2) and a transfer penalty — with step-by-step transfers and fare. Private and offline.",planner:"Origin → destination planner",origin:"Origin",destination:"Destination",plan:"Plan route",totalTime:"Estimated total (min)",totalFare:"Estimated fare",transfers:"Transfers",waiting:"Waiting (min)",itinerary:"Step by step",ownNetwork:"Use your own network (JSON)",ownHint:"Paste {\\"legs\\":[{\\"from\\":...,\\"to\\":...,\\"line\\":...,\\"minutes\\":...,\\"fare\\":...,\\"headway_min\\":...}],\\"origin\\":...,\\"destination\\":...} and plan locally.",planOwn:"Plan with my network",limits:"Honest limits: estimates computed only from the data you provide (wait = headway/2, 5-minute transfer penalty, flat fare per boarding). It does not replace official operator information, timetables or service alerts.",board:"Board",ride:"ride",wait:"expected wait",fare:"fare",min:"min",via:"via",noroute:"No route found in this network.",ok:"Route updated.",same:"You are already there: 0 min, no fare."},
pt:{title:"Guia de Transporte Público",subtitle:"Planeje a viagem pela rede que você informar: rota mais rápida pelo tempo estimado — viagem, espera esperada (intervalo ÷ 2) e penalidade de baldeação — com passo a passo e tarifa. Privado e offline.",planner:"Planejador origem → destino",origin:"Origem",destination:"Destino",plan:"Planejar rota",totalTime:"Total estimado (min)",totalFare:"Tarifa estimada",transfers:"Baldeações",waiting:"Espera (min)",itinerary:"Passo a passo",ownNetwork:"Usar sua própria rede (JSON)",ownHint:"Cole {\\"legs\\":[{\\"from\\":...,\\"to\\":...,\\"line\\":...,\\"minutes\\":...,\\"fare\\":...,\\"headway_min\\":...}],\\"origin\\":...,\\"destination\\":...} e planeje localmente.",planOwn:"Planejar com minha rede",limits:"Limites honestos: estimativas calculadas só a partir dos dados que você fornece (espera = intervalo/2, penalidade de baldeação de 5 minutos, tarifa fixa por embarque). Não substitui a informação oficial da operadora, horários nem alertas de serviço.",board:"Embarque",ride:"viagem",wait:"espera esperada",fare:"tarifa",min:"min",via:"via",noroute:"Nenhuma rota encontrada nesta rede.",ok:"Rota atualizada.",same:"Você já está lá: 0 min, sem tarifa."},
es:{title:"Guía de Transporte Público",subtitle:"Planifica el viaje por la red que aportes: ruta más rápida por tiempo estimado — viaje, espera esperada (intervalo ÷ 2) y penalización por transbordo — con paso a paso y tarifa. Privado y sin conexión.",planner:"Planificador origen → destino",origin:"Origen",destination:"Destino",plan:"Planificar ruta",totalTime:"Total estimado (min)",totalFare:"Tarifa estimada",transfers:"Transbordos",waiting:"Espera (min)",itinerary:"Paso a paso",ownNetwork:"Usar tu propia red (JSON)",ownHint:"Pega {\\"legs\\":[{\\"from\\":...,\\"to\\":...,\\"line\\":...,\\"minutes\\":...,\\"fare\\":...,\\"headway_min\\":...}],\\"origin\\":...,\\"destination\\":...} y planifica localmente.",planOwn:"Planificar con mi red",limits:"Límites honestos: estimaciones calculadas solo con los datos que aportas (espera = intervalo/2, penalización por transbordo de 5 minutos, tarifa fija por embarque). No sustituye la información oficial del operador, horarios ni alertas de servicio.",board:"Embarca",ride:"viaje",wait:"espera esperada",fare:"tarifa",min:"min",via:"vía",noroute:"No se encontró ruta en esta red.",ok:"Ruta actualizada.",same:"Ya estás allí: 0 min, sin tarifa."}};
let lang=localStorage.getItem("ara1066-lang")||"en"; if(!I18N[lang])lang="en";
let data=null;
function apply(){document.documentElement.lang=lang==="pt"?"pt-BR":lang;
 document.querySelectorAll("[data-i18n]").forEach(e=>e.textContent=I18N[lang][e.dataset.i18n]);
 document.querySelectorAll("[data-lang]").forEach(b=>b.classList.toggle("on",b.dataset.lang===lang));
 if(data)render();}
function fillStops(stops,origin,dest){for(const [id,val] of [["origin",origin],["dest",dest]]){
 const sel=document.getElementById(id); sel.innerHTML=stops.map(s=>'<option'+(s===val?" selected":"")+'>'+s+'</option>').join("");}}
function render(){const d=data,t=I18N[lang];
 document.getElementById("k-time").textContent=d.total_minutes;
 document.getElementById("k-fare").textContent=Number(d.total_fare).toFixed(2);
 document.getElementById("k-transfers").textContent=d.transfers;
 document.getElementById("k-wait").textContent=d.wait_minutes;
 document.getElementById("steps").innerHTML=d.steps.length?d.steps.map(s=>
  '<div class="step"><div class="dot"></div><div class="grow"><span class="line">'+s.line+'</span><br><strong>'+t.board+': '+s.from+' → '+s.to+'</strong><div class="meta">'+t.via+' '+s.stops.join(" → ")+'<br>'+t.wait+' '+s.wait_min+' '+t.min+' · '+t.ride+' '+s.minutes+' '+t.min+' · '+t.fare+' '+Number(s.fare).toFixed(2)+'</div></div></div>').join("")
  :'<p class="meta">'+t.same+'</p>';}
async function post(body){const r=await fetch("/api/plan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
 if(!r.ok)throw 0; return r.json();}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>{lang=b.dataset.lang;localStorage.setItem("ara1066-lang",lang);apply();});
document.getElementById("swap").onclick=()=>{const o=document.getElementById("origin"),d=document.getElementById("dest");[o.value,d.value]=[d.value,o.value];};
document.getElementById("run").onclick=async()=>{try{data=await post({origin:document.getElementById("origin").value,destination:document.getElementById("dest").value});render();document.getElementById("msg").textContent=I18N[lang].ok;}catch(e){document.getElementById("msg").textContent=I18N[lang].noroute;}};
document.getElementById("runOwn").onclick=async()=>{try{const body=JSON.parse(document.getElementById("input").value);data=await post(body);fillStops(data.stops,data.origin,data.destination);render();document.getElementById("msg").textContent=I18N[lang].ok;}catch(e){document.getElementById("msg").textContent=I18N[lang].noroute;}};
fetch("/api/demo").then(r=>r.json()).then(d=>{data=d;fillStops(d.stops,d.origin,d.destination);
 document.getElementById("input").value=JSON.stringify(d.network,null,2);apply();});
apply();
</script></body></html>
"""
