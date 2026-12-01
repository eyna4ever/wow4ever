import { chromium } from "playwright-core";
import fs from "fs";
import path from "path";

const OUT = "/workspace/elite-refonte/captures-etape04";
const MOCK = "/workspace/kit-elite/maquettes/01-dashboard.png";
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

async function shot(page, name){
  await page.screenshot({path:path.join(OUT,name),fullPage:false});
}

const viewports=[
  {w:1648,h:928,name:"1648x928"},
  {w:1440,h:900,name:"1440x900"},
  {w:768,h:1024,name:"768x1024"},
  {w:390,h:844,name:"390x844"},
  {w:3840,h:2160,name:"3840x2160"},
];

const report={overflow:{},cols:{},contrast:[],keyboard:{},search:{},links:[],perf:{},zoom:{}};

async function openPage(w,h, url=BASE+"/fr/"){
  const ctx=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,locale:"fr-FR"});
  const page=await ctx.newPage();
  await page.addInitScript(()=>{
    window.__lcp=null;
    try{
      const po=new PerformanceObserver((list)=>{
        const e=list.getEntries();
        if(e.length) window.__lcp=e[e.length-1].startTime;
      });
      po.observe({type:"largest-contentful-paint", buffered:true});
    }catch(e){}
  });
  await page.goto(url,{waitUntil:"networkidle",timeout:60000});
  await page.waitForTimeout(700);
  return {ctx,page};
}

// --- captures + layout
for (const vp of viewports){
  const {ctx,page}=await openPage(vp.w, vp.h);
  const metrics=await page.evaluate(()=>{
    const doc=document.documentElement;
    const dash=document.querySelector(".wk-ds-dashboard");
    const st=dash?getComputedStyle(dash):null;
    const cols=st?st.gridTemplateColumns:null;
    const colEls=[...document.querySelectorAll("[data-wk-dash-col]")];
    const tiles=document.querySelector(".wk-ds-catgrid");
    const tileCols=tiles?getComputedStyle(tiles).gridTemplateColumns:null;
    const header=document.querySelector(".wk-header, header.wk-site, .wk-top");
    return {
      scrollWidth:doc.scrollWidth, clientWidth:doc.clientWidth,
      overflow: doc.scrollWidth>doc.clientWidth+1,
      cols, colCount: cols?cols.split(" ").filter(Boolean).length:0,
      tileCols, tileColCount: tileCols?tileCols.split(" ").filter(Boolean).length:0,
      hasSearchMount: !!document.querySelector("#wk-home-search[data-wk-search-mount]"),
      inlineSearch: !!document.querySelector("#wk-home-search input, #wk-home-search [role=search], .wk-search-inline"),
      h1: document.querySelector("#hero-title")?.textContent?.trim(),
      title: document.title,
    };
  });
  report.overflow[vp.name]=metrics;
  report.cols[vp.name]={cols:metrics.cols, count:metrics.colCount, tiles:metrics.tileCols, tileCount:metrics.tileColCount};
  await shot(page, `accueil-${vp.name}.png`);
  if(vp.name==="1648x928"){
    // header crop
    const box=await page.evaluate(()=>{
      const h=document.querySelector("header, .wk-header, .wk-topbar, .wk-masthead") || document.querySelector("[class*=header]");
      const el=document.querySelector(".wk-header") || document.querySelector("body > header") || document.body.firstElementChild;
      const r=el.getBoundingClientRect();
      return {y:0, height:Math.min(Math.max(r.height, 72), 280), width:innerWidth};
    });
    await page.screenshot({path:path.join(OUT,"header-1648x928.png"), clip:{x:0,y:0,width:vp.w,height:Math.ceil(box.height)}});
  }
  await ctx.close();
}

// EN home one shot
{
  const {ctx,page}=await openPage(1648,928, BASE+"/en/");
  await shot(page, "accueil-en-1648x928.png");
  await ctx.close();
}

// Zoom 200%
{
  const {ctx,page}=await openPage(1648,928);
  await page.evaluate(()=>{ document.body.style.zoom="2"; });
  await page.waitForTimeout(300);
  const ov=await page.evaluate(()=>({
    scrollWidth:document.documentElement.scrollWidth,
    clientWidth:document.documentElement.clientWidth
  }));
  report.zoom={"200pct":ov};
  await shot(page, "accueil-1648x928-zoom200.png");
  await ctx.close();
}

// Keyboard + contrast + search + lang + login
{
  const {ctx,page}=await openPage(1648,928);
  // contrast samples
  const contrastSamples=await page.evaluate(()=>{
    const pick=(sel)=>{
      const el=document.querySelector(sel);
      if(!el) return null;
      const cs=getComputedStyle(el);
      let bg=cs.backgroundColor;
      let p=el;
      while(p && (bg==="rgba(0, 0, 0, 0)" || bg==="transparent")){
        p=p.parentElement; if(!p) break;
        bg=getComputedStyle(p).backgroundColor;
      }
      return {sel, color:cs.color, bg, fontSize:cs.fontSize, fontWeight:cs.fontWeight, text:(el.textContent||"").trim().slice(0,40)};
    };
    return [
      pick(".wk-home-line"),
      pick(".wk-ds-box-title"),
      pick(".wk-ds-note"),
      pick(".wk-ds-tile-name"),
      pick(".wk-ds-tile-counts"),
      pick(".wk-ds-news-title"),
      pick(".wk-ds-cat"),
    ];
  });
  for(const s of contrastSamples){
    if(!s) continue;
    const c=parseRgb(s.color), b=parseRgb(s.bg);
    const ratio=c&&b?contrast(c,b):null;
    const size=parseFloat(s.fontSize);
    const bold=parseInt(s.fontWeight,10)>=600;
    const aa = ratio==null?null: (size>=18 || (size>=14 && bold) ? ratio>=3 : ratio>=4.5);
    report.contrast.push({...s, ratio, aa});
  }

  // keyboard tab through header/search
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  const focused=await page.evaluate(()=>{
    const el=document.activeElement;
    const cs=el?getComputedStyle(el):null;
    return {
      tag:el?.tagName, id:el?.id, className:el?.className, href:el?.getAttribute?.("href"),
      outline:cs?`${cs.outlineStyle} ${cs.outlineWidth} ${cs.outlineColor}`:null,
      outlineWidth:cs?.outlineWidth
    };
  });
  // Tab until search or 20 times, record focus-visible
  let foundSearch=false, outlines=0, last=null;
  for(let i=0;i<25;i++){
    await page.keyboard.press("Tab");
    const info=await page.evaluate(()=>{
      const el=document.activeElement;
      const cs=el?getComputedStyle(el):null;
      return {
        id:el?.id, className:String(el?.className||""), tag:el?.tagName,
        outlineStyle:cs?.outlineStyle, outlineWidth:cs?.outlineWidth,
        href:el?.getAttribute?.("href")
      };
    });
    last=info;
    if(info.outlineStyle && info.outlineStyle!=="none" && parseFloat(info.outlineWidth||0)>=2) outlines++;
    if((info.id||"").includes("search") || (info.className||"").includes("search")) foundSearch=true;
  }
  report.keyboard={firstTabs:focused, foundSearch, outlines, last};

  // click header search icon — should focus inline home search, not overlay
  const searchIcon=page.locator("[data-wk-search], .wk-search-toggle, button[aria-label*='echercher'], button[aria-label*='earch']").first();
  if(await searchIcon.count()){
    await searchIcon.click();
    await page.waitForTimeout(400);
  }
  report.search=await page.evaluate(()=>{
    const overlay=document.querySelector("#wk-search");
    const mount=document.querySelector("#wk-home-search");
    const input=document.querySelector("#wk-home-search input, .wk-search-inline input, input[type=search]");
    const ovHidden=overlay? (overlay.hasAttribute("hidden") || getComputedStyle(overlay).display==="none" || overlay.getAttribute("aria-hidden")==="true") : true;
    return {
      overlayHidden: ovHidden,
      mountExists: !!mount,
      inputPresent: !!input,
      activeIsInput: document.activeElement && (document.activeElement.tagName==="INPUT" || document.activeElement.getAttribute("role")==="combobox"),
    };
  });

  // language switch
  const lang=page.locator("a[hreflang='en'], a[href$='/en/'], a[href*='/en/']").first();
  report.lang={count: await page.locator("a[href*='/en/']").count()};

  // login link present
  report.login=await page.evaluate(()=>{
    const a=[...document.querySelectorAll('a[href="/account/"]')];
    return {count:a.length, texts:a.slice(0,4).map(x=>x.textContent.trim())};
  });

  await ctx.close();
}

// Functional search on a non-home page (overlay) + home inline type
{
  const {ctx,page}=await openPage(1648,928, BASE+"/fr/actualites/");
  const icon=page.locator("[data-wk-search], .wk-search-toggle, button[aria-label*='echercher']").first();
  if(await icon.count()){
    await icon.click();
    await page.waitForTimeout(500);
  }
  const overlay=await page.evaluate(()=>{
    const o=document.querySelector("#wk-search");
    return {exists:!!o, hidden:o?o.hasAttribute("hidden")||getComputedStyle(o).display==="none":null};
  });
  // type Gamon if input
  const input=page.locator("#wk-search input, input[type=search], [data-wk-search-input]").first();
  let hits=null;
  if(await input.count()){
    await input.fill("Gamon");
    await page.waitForTimeout(800);
    hits=await page.evaluate(()=>document.querySelectorAll(".wk-result, [data-wk-result], .wk-search-hit").length);
  }
  report.searchOverlay={overlay, hits};
  await page.screenshot({path:path.join(OUT,"actualites-recherche-gamon-1648x928.png")});
  await ctx.close();
}

// Home search type
{
  const {ctx,page}=await openPage(1648,928);
  const input=page.locator("#wk-home-search input, .wk-search-inline input, input[type=search]").first();
  if(await input.count()){
    await input.fill("Gamon");
    await page.waitForTimeout(800);
    const n=await page.evaluate(()=>document.querySelectorAll(".wk-result, [data-wk-result], .wk-search-hit").length);
    report.searchHome={hits:n};
    await shot(page, "accueil-recherche-gamon-1648x928.png");
  }
  await ctx.close();
}

// Perf after (same method as before + LCP hook)
{
  const ctx=await browser.newContext({viewport:{width:1648,height:928},deviceScaleFactor:1,locale:"fr-FR"});
  const page=await ctx.newPage();
  await page.addInitScript(()=>{
    window.__lcp=null;
    try{
      const po=new PerformanceObserver((list)=>{
        const e=list.getEntries();
        if(e.length) window.__lcp=e[e.length-1].startTime;
      });
      po.observe({type:"largest-contentful-paint", buffered:true});
    }catch(e){}
  });
  const sizes={};
  page.on("response", async r=>{
    try{
      const buf=await r.body().catch(()=>null);
      sizes[r.url()]={status:r.status(), bytes:buf?buf.length:0, type:r.request().resourceType()};
    }catch(e){}
  });
  await page.goto(BASE+"/fr/",{waitUntil:"networkidle",timeout:60000});
  await page.waitForTimeout(1500);
  const perf=await page.evaluate(()=>{
    const nav=performance.getEntriesByType("navigation")[0];
    const paints=performance.getEntriesByType("paint").map(p=>({name:p.name,start:p.startTime}));
    return {
      transfer: nav && nav.transferSize,
      encodedBody: nav && nav.encodedBodySize,
      decodedBody: nav && nav.decodedBodySize,
      domContentLoaded: nav && nav.domContentLoadedEventEnd,
      load: nav && nav.loadEventEnd,
      lcpMs: window.__lcp,
      paints,
      title: document.title
    };
  });
  const total=Object.values(sizes).reduce((s,u)=>s+u.bytes,0);
  const byType={};
  for(const u of Object.values(sizes)) byType[u.type]=(byType[u.type]||0)+u.bytes;
  const html=sizes[BASE+"/fr/"]||sizes[BASE+"/fr"];
  report.perf={when:"after",perf,requests:Object.keys(sizes).length,totalBytes:total,byType,htmlBytes:html&&html.bytes};
  fs.writeFileSync(path.join(OUT,"perf-apres.json"), JSON.stringify(report.perf,null,2));
  await ctx.close();
}

// Side-by-side composed afterwards with Pillow.

fs.writeFileSync(path.join(OUT,"rapport-etape04.json"), JSON.stringify(report,null,2));
console.log(JSON.stringify(report,null,2));
await browser.close();
