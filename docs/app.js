"use strict";
const {weeks, change, delta, updated} = window.report;
const w = weeks.at(-1), m = w.mix;
const el = id => document.getElementById(id);
const fmt = x => x.toLocaleString("en-GB",{minimumFractionDigits:1, maximumFractionDigits:1});
const signed = x => (x > 0 ? "+" : "") + fmt(x);
const date = x => new Date(x).toLocaleDateString("en-GB",{day:"numeric",month:"short",timeZone:"UTC"});
const today = new Date(new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Brussels"}));
const age = Math.round((today - new Date(w.end))/86400000);
el("dates").textContent = date(w.start)+" – "+date(w.end)+" "+w.end.slice(0,4);
el("updated").textContent = "Last refresh · "+updated.slice(0,16).replace("T"," ")+" UTC";
const coverage = x => (100*x.readings/x.rows).toFixed(2)+"%";
el("status").innerHTML = "<b>"+(age>7?"Delayed":"Closed week")+" · ended "+age+"d ago</b>"+
  "<span>Intervals 100% &nbsp; / &nbsp; Readings "+coverage(w)+"</span>"+
  (w.readings<w.rows?"<b>Partial readings · full total unknown</b>":"All readings present");
const wow = signed(change)+"% vs prior week";
const cards = [["Observed total",w.total,wow],["Nuclear",m.Nuclear,"GWh"],
  ["Natural gas",m["Natural Gas"],"GWh"],["Wind",w.wind,"Onshore + offshore"],
  ["Solar",m.Solar,"GWh"],["Wind + solar",w.share,"Of observed output"]];
el("cards").innerHTML = cards.map(([name,value,note],i)=>
  '<article><p>'+name+'</p><strong>'+fmt(value)+(i===5?"%":' <span>GWh</span>')+
  '</strong><span>'+(note==="GWh"?signed(value-weeks.at(-2).mix[name==="Natural gas"?"Natural Gas":name])+" GWh vs prior":note)+'</span></article>').join("");
const entries = Object.entries(m).sort((a,b)=>b[1]-a[1]);
const [leader,amount] = entries[0];
el("insights").innerHTML = [
  "Observed generation changed by "+signed(change)+"% from "+fmt(weeks.at(-2).total)+" GWh the previous week.",
  leader+" led the published categories with "+fmt(amount)+" GWh ("+fmt(100*amount/w.total)+"%).",
  "Combined wind and solar reached "+fmt(w.wind+m.Solar)+" GWh, a change of "+signed(delta)+" GWh week over week."
].map(x=>"<article>"+x+"</article>").join("");
el("quality").textContent = w.readings+" of "+w.rows+" readings available. Missing quarters: "+
  w.gaps["Wind Offshore"]+" offshore wind and "+w.gaps["Hydro Pumped Storage"]+" pumped hydro out of "+
  w.intervals+" each. The ten fully measured series contributed "+fmt(w.core)+" GWh. Earlier trend weeks require at least one reading per sparse series per week. Hover or tap for coverage.";
const teal="#2DD4BF", blue="#60A5FA";
const axis={fixedrange:true,gridcolor:"#30415b",zeroline:false,automargin:true};
function chart(id,data,height,x,y){
  Plotly.newPlot(id,data,{height,margin:{l:4,r:12,t:18,b:12},
    paper_bgcolor:"transparent",plot_bgcolor:"transparent",showlegend:false,
    font:{color:"#c8d6ea",family:"Segoe UI, sans-serif",size:12},
    xaxis:{...axis,...x},yaxis:{...axis,...y},bargap:.32,
    hoverlabel:{bgcolor:"#0B1426",font:{color:"white"}}},
    {responsive:true,displayModeBar:false,scrollZoom:false});
}
const colors=[teal,blue,"#c4a0ff","#fbbf67","#fb8c99","#65dbff","#a3df85","#ee98e2","#90a4bf","#ffd985"];
chart("mix",[{type:"bar",orientation:"h",x:entries.map(e=>e[1]),y:entries.map(e=>e[0]),
  marker:{color:colors},text:entries.map(e=>fmt(e[1])),textposition:"outside",cliponaxis:false,
  hovertemplate:"%{y} · %{x:,.2f} GWh<extra></extra>"}],310,
  {range:[0,amount*1.36],showticklabels:false,showgrid:false},{autorange:"reversed",showgrid:false});
chart("daily",[{type:"bar",x:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],y:w.daily,
  marker:{color:w.daily.map(x=>x===Math.max(...w.daily)?teal:blue)},
  hovertemplate:"%{x} · %{y:,.2f} GWh<extra></extra>"}],310,{showgrid:false},{rangemode:"tozero"});
el("caption").textContent=weeks.length+" weeks · GWh per week starting Monday · observed readings";
chart("trend",[{type:"scatter",mode:"lines+markers",x:weeks.map(x=>x.start),y:weeks.map(x=>x.total),
  line:{color:teal,width:3},marker:{size:8},fill:"tozeroy",fillcolor:"rgba(45,212,191,.08)",
  customdata:weeks.map(coverage),hovertemplate:"%{x|%d %b} · %{y:,.2f} GWh<br>Readings %{customdata}<extra></extra>"}],
  235,{tickformat:"%d %b",tick0:weeks[0].start,dtick:604800000*(innerWidth<700?3:1),showgrid:false,
       range:[new Date(Date.parse(weeks[0].start)-172800000),new Date(Date.parse(w.start)+172800000)]},
  {range:[Math.min(...weeks.map(x=>x.total))*.94,Math.max(...weeks.map(x=>x.total))*1.05]});
