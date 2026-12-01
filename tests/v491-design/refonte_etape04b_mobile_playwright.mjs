import { chromium } from "playwright-core";
import fs from "fs";
import path from "path";

const OUT = "/workspace/elite-refonte/captures-mobile";
const BEFORE = "/workspace/elite-refonte/captures-etape04";
const BASE = "http://127.0.0.1:8765";
fs.mkdirSync(OUT, { recursive: true });

function relLum(r,g,b){
  const f=v=>{v/=255;return v<=0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
  return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b);
}
function contrast(a,b){
  const L1=relLum(...a), L2=relLum(...b);
  const hi=Math.max(L1,L2), lo=Math.min(L1,L2);
  return (hi+0.05)/(lo+0.05);
}
function parseRgb(s){
  const m=String(s).match(/(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/);
  return m?[+m[1],+m[2],+m[3]]:null;
}

const browser=await chromium.launch({executablePath:"/usr/bin/google-chrome",args:["--no-sandbox","--disable-dev-shm-usage"],headless:true});
const report={};

async function openPage(w,h, extra={}){
  const ctx=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,locale:"fr-FR", ...extra});
  const page=await ctx.newPage();
  await page.goto(BASE+"/fr/",{waitUntil:"networkidle",timeout:60000});
  await page.waitForTimeout(700);
  return {ctx,page};
}

function metricsFn(){
  const header=document.querySelector(".wk-header");
  const search=document.querySelector("#wk-home-search");
  const input=document.querySelector("#wk-home-search input, .wk-search-inline input, #wk-search-input");
  const tiles=document.querySelector(".wk-ds-catgrid");
  const tile=document.querySelector(".wk-ds-tile");
  const wm=document.querySelector(".wk-wordmark");
  const h1=document.querySelector("#hero-title");
  const news=document.querySelector(".wk-ds-news");
  const order=[...document.querySelectorAll("#wk-home-search, [data-wk-widget]")].map(el=>{
    const r=el.getBoundingClientRect();
    return {id: el.id||el.getAttribute("data-wk-widget"), y: Math.round(r.top), h: Math.round(r.height)};
  }).sort((a,b)=>a.y-b.y);
  const hdr=header?header.getBoundingClientRect():null;
  const sr=search?search.getBoundingClientRect():null;
  const ir=input?input.getBoundingClientRect():null;
  const tr=tile?tile.getBoundingClientRect():null;
  const wr=wm?wm.getBoundingClientRect():null;
  return {
    overflow: document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    headerH: hdr&&+hdr.height.toFixed(1),
    searchY: sr&&+sr.top.toFixed(1),
    searchBelowHeader: sr&&hdr? +(sr.top-hdr.bottom).toFixed(1):null,
    searchW: sr&&+sr.width.toFixed(1),
    inputH: ir&&+ir.height.toFixed(1),
    inputFs: input&&getComputedStyle(input).fontSize,
    inputW: ir&&+ir.width.toFixed(1),
    tileH: tr&&+tr.height.toFixed(1),
    tileW: tr&&+tr.width.toFixed(1),
    tileCols: tiles?getComputedStyle(tiles).gridTemplateColumns.split(" ").filter(Boolean).length:0,
    wordmark: wm&&wm.textContent.trim(),
    wordmarkClipped: wm? (wm.scrollWidth>wm.clientWidth+1 || wr.right>innerWidth-2 || wr.left<0):null,
    h1Fs: h1&&getComputedStyle(h1).fontSize,
    newsCols: news?getComputedStyle(news).gridTemplateColumns.split(" ").filter(Boolean).length:0,
    order,
    folds: [...document.querySelectorAll(".wk-dash-fold-btn")].map(b=>({t:b.textContent.trim().slice(0,40), exp:b.getAttribute("aria-expanded")})),
    topLink: !!document.getElementById("wk-dash-top"),
  };
}

const phones=[
  {w:360,h:800,name:"360x800", mobile:true},
  {w:390,h:844,name:"390x844", mobile:true},
  {w:412,h:915,name:"412x915", mobile:true},
  {w:768,h:1024,name:"768x1024", mobile:false},
];
report.mobile={};
for (const vp of phones){
  const {ctx,page}=await openPage(vp.w,vp.h, vp.mobile?{isMobile:true,hasTouch:true}:{});
  const m=await page.evaluate(metricsFn);
  report.mobile[vp.name]=m;
  await page.screenshot({path:path.join(OUT,`apres-${vp.name}.png`)});
  if(vp.name==="390x844"){
    await page.evaluate(()=>{ document.body.style.zoom="2"; });
    await page.waitForTimeout(250);
    report.zoom200=await page.evaluate(()=>({
      overflow: document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
      scrollWidth:document.documentElement.scrollWidth,
      clientWidth:document.documentElement.clientWidth
    }));
    await page.screenshot({path:path.join(OUT,"apres-390x844-zoom200.png")});
  }
  await ctx.close();
}

// contrast + keyboard on 390
{
  const {ctx,page}=await openPage(390,844,{isMobile:true,hasTouch:true});
  const samples=await page.evaluate(()=>{
    const pick=(sel)=>{
      const el=document.querySelector(sel);
      if(!el) return null;
      const cs=getComputedStyle(el);
      let bg=cs.backgroundColor, p=el;
      while(p && (bg==="rgba(0, 0, 0, 0)" || bg==="transparent")){
        p=p.parentElement; if(!p) break;
        bg=getComputedStyle(p).backgroundColor;
      }
      return {sel, color:cs.color, bg, fontSize:cs.fontSize, fontWeight:cs.fontWeight, text:(el.textContent||"").trim().slice(0,40)};
    };
    return [pick(".wk-home-line"), pick(".wk-ds-box-title"), pick(".wk-ds-tile-name"), pick(".wk-ds-tile-counts strong"), pick(".wk-ds-news-title"), pick(".wk-dash-fold-btn")];
  });
  report.contrast=samples.filter(Boolean).map(s=>{
    const c=parseRgb(s.color), b=parseRgb(s.bg);
    const ratio=c&&b?Math.round(contrast(c,b)*100)/100:null;
    const size=parseFloat(s.fontSize);
    const bold=parseInt(s.fontWeight,10)>=600;
    const large=size>=18 || (size>=14 && bold);
    return {...s, ratio, large, aa: ratio==null?null:(large?ratio>=3:ratio>=4.5)};
  });
  let outlines=0, foundSearch=false;
  for(let i=0;i<20;i++){
    await page.keyboard.press("Tab");
    const info=await page.evaluate(()=>{
      const el=document.activeElement;
      const cs=el?getComputedStyle(el):null;
      return {id:el?.id, tag:el?.tagName, className:String(el?.className||"").slice(0,60), outlineStyle:cs?.outlineStyle, outlineWidth:cs?.outlineWidth};
    });
    if(info.outlineStyle && info.outlineStyle!=="none" && parseFloat(info.outlineWidth||0)>=2) outlines++;
    if((info.id||"").includes("search") || (info.className||"").includes("search")) foundSearch=true;
  }
  report.keyboard={outlines, foundSearch};
  // search type
  const input=page.locator("#wk-search-input, #wk-home-search input");
  if(await input.count()){
    await input.first().fill("Gamon");
    await page.waitForTimeout(800);
    report.searchHits=await page.evaluate(()=>document.querySelectorAll(".wk-result, .wk-search-results li, [data-wk-result]").length);
    await page.screenshot({path:path.join(OUT,"apres-390-recherche-gamon.png")});
  }
  await ctx.close();
}

// Desktop identity
report.desktop={};
for (const vp of [{w:1648,h:928,name:"1648x928"},{w:1440,h:900,name:"1440x900"}]){
  const {ctx,page}=await openPage(vp.w,vp.h);
  const dest=path.join(OUT,`controle-desktop-${vp.name}.png`);
  await page.screenshot({path:dest, fullPage:false});
  // also confirm media query not applied
  const applied=await page.evaluate(()=>{
    const dash=document.querySelector(".wk-home-dash");
    const tiles=document.querySelector(".wk-ds-catgrid");
    return {
      display: dash&&getComputedStyle(dash).display,
      cols: document.querySelector(".wk-ds-dashboard")&&getComputedStyle(document.querySelector(".wk-ds-dashboard")).gridTemplateColumns,
      tileCols: tiles&&getComputedStyle(tiles).gridTemplateColumns.split(" ").filter(Boolean).length,
      foldBtns: document.querySelectorAll(".wk-dash-fold-btn").length,
      topVisible: (()=>{ const a=document.getElementById("wk-dash-top"); return a && !a.hidden && getComputedStyle(a).display!=="none"; })()
    };
  });
  report.desktop[vp.name]=applied;
  await ctx.close();
}

fs.writeFileSync(path.join(OUT,"rapport-mobile.json"), JSON.stringify(report,null,2));
console.log(JSON.stringify(report,null,2));
await browser.close();
