"use strict";
const $ = selector => document.querySelector(selector);
const groups = [
  ["03 · Root finding", ["bisection","fixed"]],
  ["05 · Interpolation", ["linear","cubic"]],
  ["06 · Backward difference", ["backward","player"]],
  ["07 · Bullet motion", ["euler","rk4"]],
  ["07 · Implicit Euler", ["recovery","drag"]],
  ["08 · Integration", ["trapezoid","simpson","richardson"]],
  ["Other mechanics", ["pressure","bank"]]
];
// Name, game context, shared input, A/B rules, source location and replay guidance.
const methods = {
  bisection:["Bisection","Vesper locks its seven-shot volley onto Vega. Compare direct aim with a predicted intercept.","Pilot movement","Current position","12-step intercept","game.py#L106","The crosshair marks the lock point. Vega holds one direction through the 0.65 s warning and the volley. Movement stops at the arena wall."],
  fixed:["Fixed-point iteration","Lead Computer tracks a Bastion moving at a constant vertical speed.","Weapon & target speed","Direct aim","4 lead updates","game.py#L403","The target follows a scripted path. Both runs receive the same speed. The firing angle is measured from horizontal, positive downward."],
  backward:["Enemy velocity","Lead Computer estimates enemy velocity from two consecutive positions before firing one Pulse shot.","Enemy","Assume stationary","Backward difference","game.py#L565","Both pilots use the same lead calculation. The enemy moves under its own AI. A measured velocity can still miss a turning target."],
  player:["Pilot velocity","Vesper uses Vega’s last movement to predict the pilot’s position at impact.","Pilot movement","Assume stationary","Backward difference","game.py#L451","Both runs use bisection. Only the velocity estimate changes. The pilot keeps moving until the arena wall."],
  trapezoid:["Trapezoidal rule","Release the gravity well against a 98.28 HP Ram. Each joule deals three points of damage.","Charge & intervals","Flat 16 J/s","Trapezoidal rule","numeric.py#L4","Each point is a separate release at that time. Integral Guard and Flux Shards also use this energy. The outcome counts the initial blast only."],
  simpson:["Simpson’s 1/3 rule","Release the same gravity well using weighted samples of its changing power.","Charge & intervals","Flat 16 J/s","Simpson’s 1/3","numeric.py#L4","Each point is a separate release. Both interval counts integrate the quadratic power exactly. At full charge the flat rate also gives 32 J."],
  euler:["Explicit Euler","Follow a bullet for one second inside the well. Its starting position is 50 px right of center.","Initial speed & steps","Straight flight","Euler steps","numeric.py#L39","The chart tracks horizontal position relative to the center. The pilot is outside the path so the bullet can finish its flight."],
  rk4:["Runge–Kutta 4 (RK4)","Follow the same bullet using four slope evaluations per step inside the well.","Initial speed & steps","Straight flight","RK4 steps","numeric.py#L45","Positions are relative to the center and sampled every frame. The pilot stays clear. The 120-step setting runs twice per frame."],
  recovery:["Recovery Loop","How much health does Vega recover in one second at different starting HP levels?","Starting HP & stacks","Fixed healing","Implicit Euler","game.py#L424","Normal restores 1.1 HP/s per stack. Implicit Euler reduces the missing health each frame. Both stop at 110 HP."],
  drag:["Drag Field","Compare a bullet in a gravity well with and without velocity damping.","Initial speed & steps","Gravity only","Implicit Euler","game.py#L618","Both runs use RK4 for gravity. The Drag Field applies damping after each substep. Negative velocity means motion to the left."],
  linear:["Linear interpolation","Longshot increases Pulse damage as the distance between Vega and a Bastion grows.","Impact distance","Three bonus tiers","Linear bonus","game.py#L580","Each point is a separate impact. Normal rounds the bonus to the nearest tier, with ties upward. Numerical scales it continuously up to 500 px."],
  cubic:["Cubic interpolation","Spline Armor reduces an incoming 20-point hit as Vega loses health.","Starting health","Three armor tiers","Cubic protection","game.py#L341","Each point is an independent hit at the indicated starting health. The smooth cubic reaches the same protection as the middle tier at half health."],
  richardson:["Richardson extrapolation","Richardson Coil uses energy estimates at two resolutions to shorten the next cooldown.","Charge & intervals","Fixed cooldown","Energy refund","numeric.py#L13","Each point is a separate release. Both blasts use Simpson’s rule. Only the time until the next well changes."],
  pressure:["Quadratic falloff","Core Pressure changes the damage of a 30-point blast with distance from the center.","Distance from center","Two blast zones","Quadratic bonus","game.py#L332","Each point is a separate blast. Normal gives the full bonus inside half the radius. Numerical gradually reduces the bonus to zero at 175 px."],
  bank:["Wall reflection","Bank Shot lets a friendly bullet survive its first wall crossing.","Boundary","Remove on exit","Mirror overshoot","game.py#L625","The tracer follows the same shot for 30 frames before and after contact. The reading below is the velocity at the wall. A corner reverses both components."]
};
// Module numbers follow the course index. The project template swaps 05 and 08.
const course="https://kyeiki.github.io/komputasi-numerik-2026/";
const roots=course+"modul/modul-03-persamaan-nirlanjar.html";
const interpolation=course+"modul/modul-05-interpolasi-polinom.html";
const differences=course+"modul/modul-06-turunan-numerik.html";
const fnc="https://fncbook.com/";
const backwardCheck=["Direct match · Module 06, task I",
  "The backward difference runs once per axis at 60 Hz. The panel shows the length of the velocity vector, so a negative component can still produce a positive speed.",
  differences+"#iii-3-task-i-beda-maju-mundur-dan-titik-tengah"];
const integrationCheck=["Topic only · Project template 05",
  "The course index lists integration under Module 08. The detailed lesson is pending. The weights follow the composite rule in the math reference. The power curve and damage multiplier belong to the game.",
  course+"#daftar-modul",fnc+"integration/"];
const implicitCheck=["Extension · Module 07",
  "The Kepler-X chapter 7 worksheet covers explicit Euler and RK4. Here backward Euler evaluates decay at the end of the step. Solving z′ = −kz gives the factor 1/(1 + kh).",
  course+"#daftar-modul",fnc+"multistep/"];
// C source, scope of the match, explanation, course section, optional external reference.
const alignment={
  bisection:["game.h#L294","Adapted · Module 03, task I",
    "The intercept starts with a positive residual at 0 s and a negative one at 4 s. Each midpoint halves the bracket. Vesper uses its upper end after 12 steps instead of a tolerance test.",
    roots+"#iii-3-task-i-metode-bisection"],
  fixed:["game.h#L240","Adapted · Module 03, task IV",
    "The next estimate uses the previous one, as in x = g(x). Lead Computer stops after four updates. It does not test convergence. The target moves at constant speed in these presets.",
    roots+"#iii-6-task-iv-fixed-point-dan-perbandingan-konvergensi"],
  linear:["game.h#L430","Direct match · Project template 08",
    "Module 05, task I connects two data points with a line. Longshot uses (0 px, 15 HP) and (500 px, 22.5 HP). Beyond 500 px the game caps the bonus.",
    interpolation+"#iii-3-task-i-interpolasi-linier-dan-kuadratik"],
  cubic:["game.h#L191","Extension · Project template 08",
    "Module 05 covers polynomial interpolation. This is one cubic Hermite segment with values 0 and 1 and zero slopes at both ends. It extends the lesson beyond its Lagrange and Newton exercises.",
    interpolation+"#iii-1-teori-singkat-interpolasi-polinom","https://dccg.upc.edu/wp-content/uploads/2024/05/3.2-Hermite-interpolation.pdf#page=38"],
  backward:["game.h#L389",...backwardCheck],
  player:["game.h#L273",...backwardCheck],
  euler:["numeric.h#L34","Worksheet match · Chapter 7",
    "The Kepler-X worksheet uses the starting position and velocity for both updates. The same explicit step applies here with a spring force in place of thrust, weight and drag. The online lesson is pending.",
    course+"#daftar-modul",fnc+"euler/"],
  rk4:["numeric.h#L34","Worksheet match · Chapter 7",
    "The Kepler-X worksheet uses four slopes with weights 1, 2, 2, 1. Gravity Breaker evaluates a spring force at each trial position. The online lesson is pending.",
    course+"#daftar-modul",fnc+"rk/"],
  recovery:["game.h#L254",...implicitCheck],
  drag:["game.h#L413",...implicitCheck],
  trapezoid:["numeric.h#L45",...integrationCheck],
  simpson:["numeric.h#L45",...integrationCheck],
  richardson:["numeric.h#L56","Adapted · Modules 06 and 08",
    "Module 06 applies Richardson extrapolation to derivatives. The game cancels the same second-order error using two trapezoidal integrals. The project template lists integration as topic 05. Only the cooldown uses this correction.",
    differences,fnc+"integration/"],
  pressure:["game.h#L183","Game mechanic",
    "Core Pressure evaluates a chosen quadratic curve directly. It does not fit a regression or estimate a derivative."],
  bank:["game.h#L415","Game mechanic",
    "Bank Shot mirrors the overshoot on each crossed axis. This boundary rule runs after the motion update and does not solve a new differential equation."]
};
const icons = [
 "M3 4h14M3 16h14M10 2v16M5 14l10-8","M16 7a7 7 0 1 0 0 7M16 2v5h-5",
 "M3 16 17 4M3 13v3h3M14 4h3v3","M2 16c12 0 4-12 16-12M2 4h1m14 12h1",
 "M2 9h12l-4-4m4 4-4 4M3 16h6","M3 16 10 3l7 13-7-3z",
 "M2 16h5v-4h5V8h5V4","M2 16Q4 3 10 7t8-4M6 10l3 3m3-5 3 3",
 "M3 10h14M10 3v14M5 5l1 1m8 8 1 1","M3 5h14M5 10h10M7 15h6",
 "M2 16h16M4 16V8l12-5v13M10 6v10","M2 16h16M3 15Q12 15 16 3v13M11 12v4",
 "M2 16 9 9l4 3 5-9M12 3h6v6","M2 4Q15 4 17 16H2","M2 4l13 6-13 6M17 2v16"
];
const tablist = $("#methods");
let tabs = [], current, data, replay, raf = 0, progress = 0, duration, lastTime;
const articles = [...document.querySelectorAll("article")];
const narrow = matchMedia("(max-width:510px)");
const stacked = matchMedia("(max-width:930px)");
const chartColor = ["#ffac71","#5ef9e1"];
const fmt = n => String(Number(n.toFixed(3)));
const signed = n => (n > 0 ? "+" : "") + fmt(n);
function populate() {
  for(const [group,keys] of groups) {
    const label = document.createElement("div");
    label.className = "group";
    label.textContent = group;
    tablist.append(label);
    for(const key of keys) {
      const btn = document.createElement("button");
      btn.type="button";
      btn.setAttribute("role","tab");
      btn.setAttribute("aria-controls","experiment");
      btn.id="tab-"+key;
      btn.dataset.key=key;
      btn.dataset.group=group;
      btn.innerHTML='<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="'+icons[tabs.length]+'"/></svg>'+methods[key][0];
      btn.onclick=()=>choose(key);
      tabs.push(btn);
      tablist.append(btn);
    }
  }
  tablist.onkeydown=e=>{
    const move={ArrowUp:-1,ArrowDown:1,ArrowLeft:-1,ArrowRight:1}[e.key];
    if(!move && !["Home","End"].includes(e.key))return;
    e.preventDefault();
    const i=e.key==="Home"?0:e.key==="End"?tabs.length-1:(tabs.indexOf(e.target)+move+tabs.length)%tabs.length;
    tabs[i].focus();
    tabs[i].click();
  };
}
const charge=()=>["trapezoid","simpson","richardson"].includes(current);
const motion=()=>["euler","rk4","drag"].includes(current);
let flight=true;
function showFlight(enabled){
  flight=enabled;
  $("#flight").setAttribute("aria-pressed",enabled);
  $("#graph").setAttribute("aria-pressed",!enabled);
  updateNote();
  draw();
}
$("#flight").onclick=()=>showFlight(true);
$("#graph").onclick=()=>showFlight(false);
function choose(key) {
  stop();
  current=key;
  $("#views").hidden=!(motion()||charge()||sweep()||current==="recovery");
  flight=true;
  $("#flight").textContent=motion()?"Flight":"Gameplay";
  $("#flight").setAttribute("aria-pressed",true);
  $("#graph").setAttribute("aria-pressed",false);
  const selected=$("#tab-"+key);
  for(const btn of tabs){
    btn.setAttribute("aria-selected",btn===selected);
    btn.tabIndex=btn===selected?0:-1;
  }
  if(stacked.matches)tablist.scrollLeft=selected.offsetLeft-tablist.offsetLeft-8;
  $("#experiment").setAttribute("aria-labelledby",selected.id);
  const [title,desc,parameter,,,source]=methods[key];
  $("#title").textContent=title;
  $("#module").textContent=selected.dataset.group.includes("·")?"Module "+selected.dataset.group.slice(0,2):"Mechanics";
  $("#description").textContent=desc;
  $("#parameter").textContent=parameter;
  updateNote();
  const [cSource,basis,mapping,lesson,reference]=alignment[key];
  const code="https://github.com/Dyooooou/Gravity-Breaker/blob/2a0bf997339166ec65c766a5d20f368d5420ba02/";
  $("#source").href=code+"py/"+source;
  $("#c-source").href=code+"c/"+cSource;
  $("#basis").textContent=basis;
  $("#mapping").textContent=mapping;
  $("#lesson").hidden=!lesson;
  $("#lesson").href=lesson||"";
  $("#lesson").textContent=lesson===course+"#daftar-modul"?"Course index ↗":"Course lesson ↗";
  $("#theory").hidden=!reference;
  $("#theory").href=reference||"";
  const prior=new URLSearchParams(location.search);
  const index=prior.has("preset")&&prior.get("method")===key?Number(prior.get("preset")):null;
  const defaults={bisection:3,player:3,fixed:2,backward:1,trapezoid:3,simpson:3,richardson:3,linear:8,cubic:7,pressure:8,recovery:3};
  if(replay)load(index??defaults[key]??0);
}
function updateNote(){
  const notes={
    trapezoid:"Watch the Ram’s health after release. Each spoke marks a shard fired by the well. Only the first blast counts toward the result.",
    simpson:"The ring fills as the well charges. A full two-second charge produces the same blast in both panels. Try a shorter charge to compare.",
    richardson:"Both blasts use Simpson’s rule. Watch the cooldown after release to see when Vega can deploy another well.",
    linear:"Vega fires one Pulse shot. The reading uses the distance at impact. At zero range, the test starts with the shot already touching the target.",
    pressure:"The blast starts at Vega. The dotted ring marks half the 175 px radius. Compare the damage to the Bastion at the selected distance.",
    cubic:"Vega takes one 20-point hit. The armor ring shows how much damage the equipped card blocks, and the hull bar shows the remaining HP."
  };
  const hint=flight&&motion()?"Vega holds position. The arrow shows velocity and the bracket measures the gap to the bullet. ":"";
  $("#note").textContent=hint+(flight&&notes[current]||methods[current][6])+(!flight&&sweep()?" The white ring marks your selected preset. Graph playback steps through independent impacts.":"");
}
function fail(error){
  stop();
  console.error(error);
  $("#lab").hidden=true;
  $("#error").hidden=false;
  $("#runtime").textContent="Lab unavailable";
  $("#runtime").className="";
  $("#experiment").setAttribute("aria-busy",false);
}
function load(index){
  progress=0;
  stop();
  try {
    if(!Number.isSafeInteger(index)||index<0||index>15)index=0;
    try {data=JSON.parse(replay(current,index));}
    catch(e){if(index===0)throw e; index=0;data=JSON.parse(replay(current,0));}
    history.replaceState(null,"","?method="+current+"&preset="+index);
    $("#preset").replaceChildren(...data.rows.map((row,i)=>new Option(row[0],i)));
    $("#preset").value=index;
    $("#seed").textContent="Seed "+data.seed;
    $("#jump").hidden=false;
    $("#equation-preset").textContent=data.rows[index][0];
    for(const id of ["model","baseline","formula","worked"]){
      $("#"+id).textContent=data.equations[id];
    }
    $("#speed").value=["fixed","backward"].includes(current)?".25":motion()||sweep()||["recovery","bank"].includes(current)?".5":"1";
    $("#lab").hidden=false;
    $("#error").hidden=true;
    $("#experiment").setAttribute("aria-busy",false);
    articles.forEach((el,i)=>{
      const p=data.panels[i];
      el.querySelector(".cap span").textContent=methods[current][3+i];
      el.querySelector("small").textContent=data.metric;
      el.querySelector("strong").textContent=fmt(p.value)+" "+data.unit;
      $(".rules ."+el.className+" strong").textContent=data.metric+" ≈ "+String(Number(p.value.toFixed(6)))+" "+data.unit;
      el.querySelector(".metrics span").textContent=p.effect;
    });
    $("#delta").textContent=signed(data.difference)+" "+data.unit;
    $("#effect").textContent=data.effect;
    $("#all").textContent="All "+data.rows.length+" presets · "+data.metric.toLowerCase()+" ("+data.unit+")";
    const body=$("tbody");
    body.replaceChildren();
    data.rows.forEach((row,i)=>{
      const tr=body.insertRow();
      if(i===index)tr.className="active";
      row.forEach((x,j)=>tr.insertCell().textContent=typeof x==="number"?(j===3?signed(x):fmt(x)):x);
    });
    duration=data.last/60;
    draw();
  }catch(e){fail(e);}
}
function sweep(){return ["linear","pressure","cubic"].includes(current);}
function stop(){
  cancelAnimationFrame(raf);
  raf=0;
  $("#play span").textContent=progress===1?"Replay":"Play";
  $("#play path").setAttribute("d","M3 1 15 8 3 15Z");
}
function step(now){
  progress=Math.min(1,progress+Math.max(0,now-lastTime)*Number($("#speed").value)/(duration*1000));
  lastTime=now;
  draw();
  if(progress===1)stop();
  else raf=requestAnimationFrame(step);
}
$("#play").onclick=()=>{
  if(raf){stop();return;}
  if(progress===1)progress=0;
  $("#play span").textContent="Pause";
  $("#play path").setAttribute("d","M2 1h4v14H2zM10 1h4v14h-4z");
  lastTime=performance.now();
  raf=requestAnimationFrame(step);
};
$("#timeline").oninput=e=>{progress=e.target.value/1000;stop();draw();};
$("#reset").onclick=()=>{progress=0;stop();draw();};
$("#preset").onchange=e=>load(Number(e.target.value));
$("#retry").onclick=()=>location.reload();
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();});
window.addEventListener("resize",()=>{
  tablist.setAttribute("aria-orientation",stacked.matches?"horizontal":"vertical");
  if(data)draw();
});
async function init(){
  populate();
  tablist.setAttribute("aria-orientation",stacked.matches?"horizontal":"vertical");
  const key=new URLSearchParams(location.search).get("method");
  choose(Object.hasOwn(methods,key)?key:"bisection");
  async function file(url,type){
    const response=await fetch(url);
    if(!response.ok)throw Error("Cannot load "+url);
    return response[type]();
  }
  const [py,archive,source]=await Promise.all([loadPyodide(),file("python.zip","arrayBuffer"),file("compare.py?v=3","text")]);
  py.unpackArchive(archive,"zip");
  py.FS.writeFile("compare.py",source);
  replay=py.runPython("from compare import Lab\nlab = Lab()\nlab.replay");
  $("#runtime").textContent="Python ready";
  $("#runtime").className="ready";
  choose(current);
}

// The renderer only maps saved Python frames and values onto shared axes.
const ship=new Image();
ship.onload=()=>{if(data)draw();};
ship.src="ship.svg";
function draw(){
  const frame=Math.round(data.last*progress);
  $("#timeline").value=progress*1000;
  const final=data.last/60;
  const sweepCount=sweep()&&!flight?data.rows.length:0;
  const graphFrame=sweepCount?Math.round((sweepCount-1)*progress):Math.min(frame,data.panels[0].samples.length-1);
  const time=sweepCount?"Test "+(graphFrame+1)+" / "+sweepCount:(frame/60).toFixed(2)+" / "+final.toFixed(2)+" s";
  $("#time").textContent=time;
  $("#timeline").setAttribute("aria-valuetext",time);
  articles.forEach((el,i)=>{
    const canvas=el.querySelector("canvas"), ctx=canvas.getContext("2d");
    const compact=narrow.matches;
    const W=compact?310:500,H=compact?270:280;
    if(canvas.width!==2*W){canvas.width=2*W;canvas.height=2*H;}
    ctx.setTransform(2,0,0,2,0,0);
    ctx.clearRect(0,0,W,H);
    const color=chartColor[i],panel=data.panels[i],r=panel.result;
    ctx.lineJoin="round";ctx.lineCap="round";
    function text(x,y,s,fill="#afc5dc",align="left",size=13){
      if(compact)size=Math.max(15,size+3);
      ctx.font="600 "+size+"px Consolas, monospace";
      ctx.fillStyle=fill;ctx.textAlign=align;ctx.fillText(s,x,y);
    }
    function line(points,stroke,width=1,dash=[]){
      ctx.beginPath();ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.setLineDash(dash);
      for(const [x,y] of points)ctx.lineTo(x,y);
      ctx.stroke();ctx.setLineDash([]);
    }
    function dot(x,y,radius,fill,ring=0){
      ctx.beginPath();ctx.arc(x,y,radius,0,2*Math.PI);
      if(ring){ctx.lineWidth=ring;ctx.strokeStyle=fill;ctx.stroke();}
      else{ctx.fillStyle=fill;ctx.fill();}
    }
    function glow(x,y,radius,fill){
      const gradient=ctx.createRadialGradient(x,y,0,x,y,radius);
      gradient.addColorStop(0,fill+"66");gradient.addColorStop(1,fill+"00");
      dot(x,y,radius,gradient);
    }
    if(panel.samples.length && !flight){
      const samples=panel.samples;
      const extent={
        euler:[-160,80,"Time (s)"],rk4:[-160,80,"Time (s)"],drag:[-320,320,"Time (s)"],
        recovery:[0,4,"Time (s)"],linear:[0,24,"Range (px)"],cubic:[0,100,"Starting HP (%)"],
        pressure:[0,52,"Radius (px)"],richardson:[0,4,"Charge (s)"],trapezoid:[0,36,"Charge (s)"],simpson:[0,36,"Charge (s)"]
      };
      const [lo,hi,xLabel]=extent[current],max=samples.at(-1)[0];
      const left=49,right=W-25,top=49,bottom=H-49;
      const X=x=>left+(right-left)*x/max,Y=y=>bottom-(bottom-top)*(y-lo)/(hi-lo);
      const [x,y]=samples[graphFrame];
      const live=data.metric.replace("Final ","").replace("released","").trim();
      text(13,23,live[0].toUpperCase()+live.slice(1)+" ("+data.unit+")","#b5c7dd","left",12);
      text(W-13,23,fmt(y)+(compact?"":" "+data.unit),color,"right",15);
      for(let j=0;j<=4;j++){
        const tick=lo+(hi-lo)*j/4,xtick=max*j/4;
        line([[left,Y(tick)],[right,Y(tick)]],tick===0?"#526587":"#223249");
        text(left-8,Y(tick)+4,fmt(tick),"#a1b5ce","right",12);
        line([[X(xtick),top],[X(xtick),bottom]],"#223249");
        if(!compact||j%2===0)text(X(xtick),bottom+18,fmt(xtick),"#a1b5ce","center",12);
      }
      text((left+right)/2,H-8,xLabel,"#c5d8ec","center",12);
      const points=samples.map(([a,b])=>[X(a),Y(b)]);
      line(points,color+"85",2,[4,4]);
      if(sweep()){
        points.forEach(([a,b])=>dot(a,b,3,color));
        const [ax,ay]=points[data.case[1]-Number(current==="cubic")];
        dot(ax,ay,9,"white",1.5);
      }
      const path=points.slice(0,graphFrame+1);
      const gradient=ctx.createLinearGradient(0,top,0,bottom);
      gradient.addColorStop(0,color+"44");gradient.addColorStop(1,color+"03");
      ctx.beginPath();ctx.moveTo(points[0][0],bottom);
      path.forEach(([a,b])=>ctx.lineTo(a,b));
      ctx.lineTo(X(x),bottom);ctx.fillStyle=gradient;ctx.fill();
      line(path,color,2.7);
      line([[X(x),top],[X(x),bottom]],color+"66",1,[2,4]);
      glow(X(x),Y(y),20,color);dot(X(x),Y(y),5,color);dot(X(x),Y(y),2,"white");
      return;
    }
    const bg=ctx.createLinearGradient(0,0,W,H);
    bg.addColorStop(0,"#0e1831");bg.addColorStop(1,"#060c19");
    ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
    for(let j=0;j<128;j++)dot((j*169.7)%W,(j*j*31.391+20)%H,j%7?.6:1,j%7?"#8eacd755":"#bedcff88");
    for(let j=0;j<W;j+=32)line([[j,0],[j,H]],"#3b60872c");
    for(let j=0;j<H;j+=32)line([[0,j],[W,j]],"#3b60872c");
    const frames=panel.frames, f=frames[Math.min(frame,frames.length-1)];
    const mint="#5ef9e1", violet="#ad96ff", red="#ff758c", t=frame/60;
    function craft(x,y,angle,size=1,shield=false){
      ctx.save();ctx.translate(x,y);ctx.scale(size,size);
      glow(0,0,48,mint);
      if(shield){
        dot(0,0,32,"#66f8e037",1.25);
        for(let j=0;j<3;j++){
          const a=t*2.3+j*Math.PI*2/3;
          ctx.beginPath();ctx.arc(0,0,32,a,a+.82);
          ctx.lineWidth=2;ctx.strokeStyle="#6dfae5a0";ctx.stroke();
        }
      }
      ctx.rotate(angle);
      for(const side of [-1,1]){
        const y=side*8,tail=41+6*Math.sin(frame*.87+side);
        line([[-15,y],[-tail,y]],"#56ccff45",6);
        line([[-15,y],[-tail+6,y]],mint,2);
      }
      if(ship.naturalWidth)ctx.drawImage(ship,-30,-22.5,60,45);
      else dot(0,0,7,mint);
      ctx.restore();
    }
    function enemyShip(x,y,spikes,ink,size=19){
      glow(x,y,51,ink);
      ctx.save();ctx.translate(x,y);ctx.rotate(t*.75);
      for(let k=0;k<spikes;k++){
        ctx.rotate(Math.PI*2/spikes);
        line([[size*.5,-6],[size*1.2,0],[size*.5,6]],ink,2.4);
      }
      dot(0,0,size*.63,"#190f27");dot(0,0,size*.63,ink,2);dot(0,0,size*.32,ink);
      ctx.restore();
    }
    function hit(x,y,age,ink){
      if(age<0||age>=32)return;
      const u=age/32;
      ctx.save();ctx.globalAlpha=1-u;
      glow(x,y,64,ink);dot(x,y,12+u*64,ink,2);
      for(let i=0;i<18;i++){
        const a=i*2.4,d=12+u*(35+i%5*11);
        line([[x+d*Math.cos(a),y+d*Math.sin(a)],[x+(d+7)*Math.cos(a),y+(d+7)*Math.sin(a)]],ink,2);
      }
      ctx.restore();
    }
    function gauge(label,reading,fraction,ink){
      const y=H-19,w=W-36;
      text(18,y-12,label,"#c4d6ed","left",13);
      text(W-18,y-12,reading,ink,"right",14);
      ctx.fillStyle="#293951";ctx.fillRect(18,y,w,6);
      ctx.fillStyle=ink;ctx.fillRect(18,y,w*Math.max(0,Math.min(1,fraction)),6);
    }
    function bolt(x,y,ink){
      glow(x,y,16,ink);dot(x,y,5,ink);dot(x,y,2.5,"#fff");
    }
    function well(cx,cy,R){
      glow(cx,cy,R*1.15,"#7039df");
      dot(cx,cy,R,"#9b88fb86",1.5);
      ctx.save();
      ctx.translate(cx,cy);
      for(let j=0;j<4;j++){
        ctx.rotate(t*.43+.39);
        ctx.beginPath();
        ctx.ellipse(0,0,R*(.45+j*.15),R*(.18+j*.09),0,0,Math.PI*2);
        ctx.strokeStyle="#c4adff42";ctx.lineWidth=1;ctx.stroke();
      }
      for(let j=0;j<32;j++){
        const a=j*Math.PI/16;
        const inner=R-(j%4===0?8:3);
        line([[R*Math.cos(a),R*Math.sin(a)],[inner*Math.cos(a),inner*Math.sin(a)]],violet);
      }
      for(let j=0;j<36;j++){
        const a=j*2.4+t*(.7+j%4),radius=R*(.23+.75*((j*17)%36)/36);
        dot(radius*Math.cos(a),radius*Math.sin(a),j%3===0?1.7:1,"#d4c5ffab");
      }
      ctx.restore();
      glow(cx,cy,24,violet);
      dot(cx,cy,10,"#0d0923");dot(cx,cy,10,violet,1.4);
      line([[cx-R,cy],[cx+R,cy]],"#bda6ff66",1,[2,5]);
    }
    if(charge()){
      const release=data.case[1],age=frame-release,detonated=age>=0;
      const before=frames[0],after=frames[1],last=frames[Math.min(Math.max(0,age+1),frames.length-1)];
      const coil=current==="richardson",y=H*.46;
      const scale=Math.min((W-90)/(before.radius+before.p[0]-before.e[0]),(H-112)/(2*before.radius));
      const R=before.radius*scale,cx=W*.36,px=cx+(before.p[0]-before.e[0])*scale;
      const live=panel.samples[Math.min(frame,release)][1];
      const hp=detonated?Math.max(0,after.target):before.target;
      if(!detonated){
        well(cx,y,R);
        ctx.beginPath();ctx.arc(cx,y,R+4,-Math.PI/2,2*Math.PI*frame/release-Math.PI/2);
        ctx.strokeStyle=color;ctx.lineWidth=3;ctx.stroke();
        line([[cx+21,y],[px-30,y]],"#b89cff77",1.5,[3,5]);
      }else{
        hit(cx,y,age,color);
        if(age<31)dot(cx,y,R*Math.min(1,(age+1)/14),color+"80",2);
        for(const [vx,vy] of after.shards){
          const length=R*(.58+.42*Math.min(1,age/20));
          const dx=vx/Math.hypot(vx,vy),dy=vy/Math.hypot(vx,vy);
          line([[cx+dx*length*.75,y+dy*length*.75],[cx+dx*length,y+dy*length]],color,2.5);
        }
      }
      if(hp)enemyShip(cx,y,5,red);
      else text(cx,y+5,"KILL",red,"center",16);
      craft(px,y,Math.PI,.92,detonated&&r.shield>0);
      text(cx,y-37,"RAM",red,"center");
      text(px,y-40,"VEGA",mint,"center");
      text(16,25,!detonated?"CHARGING":coil?"RECHARGE":"BLAST","#d9dfff");
      text(W-16,25,coil?(!detonated?live.toFixed(2)+" s if released":last.cooldown>0?last.cooldown.toFixed(2)+" s left":"WELL READY"):fmt(live)+" J",color,"right",15);
      if(detonated){
        text(cx,y+46,"−"+fmt(r.damage)+" HP","#fff","center");
        text(px,y+46,coil?(last.cooldown>0?"Waiting":"Ready"):"+"+fmt(r.shield)+" shield",mint,"center");
      }
      if(coil&&detonated)gauge("Well cooldown",last.cooldown>0?last.cooldown.toFixed(2)+" s":"Ready",last.cooldown/3.6,color);
      else gauge(detonated&&!coil?"Ram · "+r.shards+" shards":"Ram hull",hp.toFixed(2)+" HP",hp/before.target,red);
      return;
    }
    if(current==="recovery"||current==="cubic"){
      const heal=current==="recovery",x=heal?W*.5:W*.27,y=H*.46;
      const age=frame-frames.length+1,restored=f.hp-frames[0].hp;
      text(16,25,heal?"RECOVERY":"SPLINE ARMOR","#d9dfff");
      text(W-16,25,heal?signed(restored)+" HP":age<0?"20 incoming":fmt(20+r.change)+" blocked",color,"right",14);
      if(heal){
        for(let j=0;j<7;j++){
          const u=(j/7+t)%1;
          const dx=(j%2?-1:1)*(51+j*6),dy=45-u*90;
          ctx.globalAlpha=Math.sin(u*Math.PI);
          if(restored>0)text(x+dx,y+dy,"+",mint,"center",21);
        }
        ctx.globalAlpha=1;
        dot(x,y,58,"#283d58",4);
        ctx.beginPath();ctx.arc(x,y,58,-Math.PI/2,2*Math.PI*f.hp/110-Math.PI/2);
        ctx.strokeStyle=mint;ctx.lineWidth=4;ctx.stroke();
        text(x,y+86,"VEGA",mint,"center");
      }else{
        const scale=(W*.60)/240;
        const trail=frames.slice(Math.max(0,frame-8),frame+1).filter(z=>z.shots[0]).map(z=>[x+(z.shots[0][0]-z.p[0])*scale,y]);
        if(age<0&&trail.length){line(trail,red+"99",4);bolt(...trail.at(-1),red);}
        hit(x+30,y,age,red);
        text(x,y+66,"VEGA",mint,"center");
        dot(x,y,47,"#394965",4);
        const protection=(20+r.change)/20;
        if(protection>0){
          ctx.beginPath();ctx.arc(x,y,47,-Math.PI*protection,Math.PI*protection);
          ctx.strokeStyle=color;ctx.lineWidth=5;ctx.stroke();
        }
        text(W*.72,y-33,(protection*100).toFixed(2)+"% armor",color,"center",14);
        if(age>=0)text(W*.72,y+10,fmt(r.change)+" HP",red,"center",17);
      }
      craft(x,y,0,1.25);
      gauge("Vega hull",f.hp.toFixed(3)+" / 110 HP",f.hp/110,mint);
      return;
    }
    if(current==="pressure"||current==="linear"){
      const radial=current==="pressure",initial=frames[0],distance=initial.e[0]-initial.p[0];
      const age=frame-frames.length+1,impact=age>=0,y=H*.46;
      const scale=radial?Math.min(.5,(W-112)/350):(W-122)/500;
      const px=radial?W*.5:61,ex=px+distance*scale;
      const overlap=ex-px<57;
      // Near contact, use a callout so the two markers retain their measured x positions.
      const targetY=overlap?y-47:y;
      if(overlap){
        line([[ex,targetY+20],[ex,y]],red,1.5,[3,3]);
        dot(ex,y,4,red);
      }
      text(16,25,radial?"CORE PRESSURE":"LONGSHOT","#d9dfff");
      text(W-16,25,fmt(distance)+" px",color,"right",15);
      if(radial){
        const radius=initial.radius*scale;
        dot(px,y,radius,"#a083f518");dot(px,y,radius,"#ac92ff95",1.5);
        ctx.setLineDash([4,5]);dot(px,y,radius/2,violet,1.5);ctx.setLineDash([]);
        dot(px,y,radius*Math.min(1,frame/14),color+"aa",2);
      }else{
        line([[px,y],[ex,y]],"#abbfda99",1.3,[4,5]);
        if(f.shots[0]){
          const bx=px+(f.shots[0][0]-initial.p[0])*scale;
          line([[Math.max(px,bx-35),y],[bx,y]],color+"aa",3);
          bolt(bx,y,color);
        }
      }
      craft(px,y,0,.88);
      enemyShip(ex,targetY,6,red);
      text(px,y+42,"VEGA",mint,"center");
      text(ex,targetY-32,"BASTION",red,"center");
      hit(ex,y,age,color);
      if(impact)text(overlap?ex+27:ex,overlap?y+64:targetY+46,"−"+fmt(r.damage)+" HP",color,"center",15);
      gauge("Bastion hull",fmt(f.target)+" / 95 HP",f.target/initial.target,red);
      return;
    }
    if(motion()){
      // The game supplies each frame in well-relative coordinates. Scale both axes equally.
      const scale=Math.min((W-92)/(f.radius+f.pilot[0]),(H-68)/(2*f.radius));
      const R=f.radius*scale, cx=(W-52-(f.pilot[0]-f.radius)*scale)/2, cy=H/2;
      const px=cx+f.pilot[0]*scale, py=cy+f.pilot[1]*scale;
      const bx=cx+f.x*scale;
      well(cx,cy,R);
      text(cx,cy+R+20,"GRAVITY WELL",violet,"center",12);
      // Reference markers, fading trail and velocity arrow all follow the Python samples.
      const startX=cx+frames[0].x*scale;
      dot(startX,cy,6,color+"aa",1.5);
      for(let j=Math.max(1,frame-13);j<=frame;j++){
        const fading=1-(frame-j)/14;
        ctx.globalAlpha=fading*.8;
        line([[cx+frames[j-1].x*scale,cy],[cx+frames[j].x*scale,cy]],color,1+fading*5);
      }
      ctx.globalAlpha=1;
      glow(bx,cy,18,color);dot(bx,cy,6,color);dot(bx,cy,3,"white");
      if(Math.abs(f.vx)>1){
        const dir=Math.sign(f.vx), tip=bx+dir*(13+Math.abs(f.vx)*.10);
        line([[bx,cy+19],[tip,cy+19]],color,2);
        line([[tip-dir*6,cy+14],[tip,cy+19],[tip-dir*6,cy+24]],color,2);
      }
      const dY=cy-49;
      line([[bx,cy-12],[bx,dY],[px,dY],[px,py-37]],"#a9c6e4a0",1,[3,4]);
      dot(bx,dY,2,"#b9d5ed");dot(px,dY,2,"#b9d5ed");
      text((px+bx)/2,dY-8,f.distance.toFixed(1)+" px","#e6f3ff","center",14);
      craft(px,py,Math.atan2(cy-py,bx-px),1,true);
      text(px,py+52,"VEGA",mint,"center",13);
      text(px,py+70,f.hp+" HP","#dfeefa","center",12);
      text(14,23,"x "+signed(f.x)+" px",color,"left",14);
      text(W-14,23,"v "+signed(f.vx)+" px/s",color,"right",14);
      return;
    }
    if(current==="bank"){
      const corner=data.case[1]!==0,age=frame-31;
      const X=x=>W-39+(x-1260)*Math.min((W-106)/190,corner?.88:1.7);
      const Y=y=>H-51+(y-665)*Math.min((W-106)/190,corner?.88:1.7);
      const wall=X(1260),floor=Y(665);
      ctx.fillStyle="#22344e99";ctx.fillRect(wall,0,W,H);ctx.fillRect(0,floor,wall,H);
      line([[wall,0],[wall,floor],[0,floor]],"#a2b6d3",2);
      const path=frames.slice(0,frame+1).filter(z=>z.shots[0]).map(z=>[X(z.shots[0][0]),Y(z.shots[0][1])]);
      const [x,y]=path.at(-1);
      const ink=age<0?"#c9daec":r.active?color:red;
      line(path.slice(0,31),"#98afcf80",2,[4,4]);
      if(age>=0){
        hit(wall,Y(663),age,ink);
        if(r.active)line(path.slice(30),color,2.8);
        else for(const d of [-1,1])line([[wall-8,floor-10-8*d],[wall+8,floor-10+8*d]],red,3);
      }
      if(f.shots[0]){
        line(path.slice(-5),ink+"aa",5);bolt(x,y,ink);
        const angle=Math.atan2(age<0?data.case[1]:r.vy,age<0?360:r.vx);
        ctx.save();ctx.translate(x,y);ctx.rotate(angle);
        line([[-18,-6],[-9,0],[-18,6]],ink,2);
        ctx.restore();
      }
      text(14,24,corner?"CORNER":"RIGHT WALL");
      text(14,51,age<0?"Approach":r.active?"Reflected":"Removed",ink,"left",19);
      text(14,H-17,age<0?"Incoming · 360 px/s":panel.effect,ink);
      return;
    }
    const volley=["bisection","player"].includes(current);
    const zoom=volley?W/1280:W/600;
    // Preserve the same spatial scale on both axes, with room for labels at the walls.
    const scale=volley?Math.min(zoom,(H-88)/546):zoom;
    const pos=([x,y])=>[W/2+(x-(volley?640:800))*scale,H/2+(y-368)*scale];
    const pilot=pos(f.p),enemy=pos(f.e),aim=pos([r.aim_x,r.aim_y]);
    const origin=pos(volley?frames[0].e:frames[0].p);
    const trace=frames.map(t=>pos(volley?t.p:t.e));
    line(trace,"#a9cfee99",1.5,[3,5]);
    if(volley){
      for(let j=0;j<7;j++){
        const path=frames.filter(t=>t.shots[j]).map(t=>pos(t.shots[j]));
        line([origin,...path],j===3?color+"aa":"#b6a4ff57",j===3?1.8:1,[5,5]);
      }
    }
    line([origin,aim],color,1.6,[6,4]);
    f.shots.forEach((point,j)=>{
      if(!point)return;
      const [x,y]=pos(point);
      const trail=frames.slice(Math.max(0,frame-6),frame+1).filter(t=>t.shots[j]).map(t=>pos(t.shots[j]));
      line(trail,color+"b0",2.7);glow(x,y,13,color);dot(x,y,3.3,color);dot(x,y,1.4,"white");
    });
    const [ex,ey]=enemy,[px,py]=pilot,[ax,ay]=aim;
    enemyShip(ex,ey,volley?8:6,volley?violet:red,volley?18:15);
    const initial=frames[0].p;
    craft(px,py,volley?Math.atan2(data.case[4],data.case[3]):Math.atan2(r.aim_y-initial[1],r.aim_x-initial[0]),.68);
    const rad=volley&&frame<39?15+(39-frame)*.22:15;
    dot(ax,ay,rad,color,1.5);
    for(let k=0;k<4;k++){
      const dx=Math.cos(k*Math.PI/2),dy=Math.sin(k*Math.PI/2);
      line([[ax+dx*(rad-4),ay+dy*(rad-4)],[ax+dx*(rad+6),ay+dy*(rad+6)]],color,2);
    }
    text(ex,!volley && ay<ey && ey-ay<60?ey+38:ey-31,volley?"VESPER":current==="fixed"?"BASTION":data.rows[$("#preset").selectedIndex][0].toUpperCase(),"#cfbbff","center",12);
    text(Math.max(24,Math.min(W-24,px)),py+(py<H/2?-30:35),"VEGA","#82fdea","center",12);
    const impact=frames.findIndex(s=>s.hp<frames[0].hp||s.target<frames[0].target);
    const damaged=impact>=0&&frame>=impact;
    const hp=volley?f.hp:f.target,full=volley?frames[0].hp:frames[0].target;
    if(damaged)hit(...(volley?pilot:enemy),frame-impact,red);
    ctx.fillStyle="#32445d";ctx.fillRect(W-92,H-8,78,4);
    ctx.fillStyle=damaged?red:mint;ctx.fillRect(W-92,H-8,78*hp/full,4);
    if(damaged||frame===data.last)text(W-14,22,damaged?"HIT  −"+fmt(full-hp)+" HP":"MISS",damaged?red:mint,"right",14);
    text(14,22,volley?(frame<39?"TARGET LOCK":"VOLLEY"):"AUTO-FIRE","#a6bad4","left",12);
    text(14,H-14,"Aim ("+Math.round(r.aim_x)+", "+Math.round(r.aim_y)+") px",color,"left",13);
    text(W-14,H-14,(volley?f.hp:f.target).toFixed(0)+" HP","#d3e2f8","right",13);
  });
}
init().catch(fail);
