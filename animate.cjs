// Optional renderer. The Python analysis supplies all counts and intervals.
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const { createCanvas } = require('@napi-rs/canvas');
const sharp = require('sharp');

const data = JSON.parse(execFileSync(process.env.PYTHON || 'python3',
  [path.join(__dirname, 'analyze.py'), '--json'], { encoding: 'utf8' }));
const { sites, bands, pooled } = data;
const width = 960, height = 640;
const canvas = createCanvas(width, height);
const g = canvas.getContext('2d');
const ink = '#102c44', teal = '#006f75', orange = '#c45413', grid = '#ccdade';
const muted = '#435d70', paper = '#fcfbf7', mint = '#81e3d7', white = '#ffffff';
const num = n => n.toLocaleString('en-US');
const pct = (x, d=1) => (x * 100).toFixed(d) + '%';
const ratio = r => num(r.classical) + ' / ' + num(r.eligible);
const frames = [], delay = [];
const clamp = t => Math.min(1, Math.max(0, t));
function ease(t) {
  t = clamp(t);
  return t * t * (3 - 2*t);
}

function text(s, x, y, size, color=ink, align='center', max=900, weight=700) {
  g.textAlign = align;
  g.fillStyle = color;
  g.font = weight + ' ' + size + 'px "Liberation Sans", Arial, sans-serif';
  g.fillText(s, x, y, max);
}
function rect(x, y, w, h, color) {
  g.fillStyle = color;
  g.fillRect(x, y, w, h);
}
function line(x, y, x2, y2, color=grid, w=2) {
  g.strokeStyle = color;
  g.lineWidth = w;
  g.beginPath();
  g.moveTo(x,y);
  g.lineTo(x2,y2);
  g.stroke();
}
function dot(x, y, radius, color) {
  g.beginPath();
  g.arc(x, y, radius, 0, Math.PI*2);
  g.fillStyle = color;
  g.fill();
}
function panel(index, heading, footer) {
  rect(0,0,width,height,paper);
  rect(0,0,width,78,ink);
  text(index < 2 ? 'TLS 1.3   /   HTTPS over TCP' : 'TLS 1.3   /   Classical handshakes',38,52,35,white,'left',705);
  for (let i=0; i<4; i++) rect(756+i*44,33,33,11,i===index?mint:'#567184');
  text(heading,38,151,49,ink,'left',885);
  line(38,555,922,555);
  text(footer,480,609,33,muted,'center',880,400);
}

// The branches denote two observation sites, not disjoint sets.
function sample(t) {
  panel(0,'One list, two networks','Eligible domains completed a hybrid handshake.');
  text('Tranco top ' + num(sites[0].end),480,250,59);
  line(480,277,480,319,muted,4);
  for (const [i,r] of sites.entries()) {
    const x = i===0 ? 250 : 710;
    line(480,319,x,319,muted,4);
    line(x,319,x,369,muted,4);
    const p = ease(t) * 322;
    dot(480+Math.sign(x-480)*Math.min(230,Math.max(0,p-42)),
        277+Math.min(p,42)+Math.max(0,p-272),10,orange);
    text(r.site,x,427,41,muted);
    text(num(r.eligible),x,510,74,teal);
  }
}

// Both sites use the same percentage axis. Reveal intervals at their actual locations.
function sitesPlot(t) {
  panel(1,'Classical handshakes','Classical / eligible domains   ·   95% Wilson intervals');
  const axis = r => 345 + (r - 0.088)*56000;
  for (const v of [8.8,9.1,9.4,9.7]) {
    const x = axis(v/100);
    line(x,238,x,517);
    text(v.toFixed(1)+'%',x,220,30,muted);
  }
  sites.forEach((r,i)=>{
    const y = 304+i*155, x = axis(r.rate);
    const f = ease(2*t-i);
    text(r.site,40,y-4,38,ink,'left',276);
    text(ratio(r),40,y+42,33,muted,'left',280,400);
    const [a,b] = r.interval.map(axis);
    line(a,y,b,y,teal,6);
    for (const pos of [a,b]) line(pos,y-15,pos,y+15,teal,4);
    dot(x,y,12,orange);
    if (f>0 && f<1) {
      g.globalAlpha=1-f;
      dot(x,y,12+25*f,orange);
      g.globalAlpha=1;
    }
    text(pct(r.rate,3),x,y-27,39,orange);
  });
}

function rankPlot(t, cumulative) {
  const rows = cumulative ? pooled : bands;
  panel(cumulative?3:2, cumulative?'Campus share as the list grows':'Campus share by rank band',
    cumulative?'Cumulative counts   ·   Classical / eligible':'Tranco rank bands   ·   95% Wilson intervals');
  const xpos = i => 199+i*207;
  const ypos = p => 439-850*p;
  for (const tick of [0,10,20,30]) {
    const y=ypos(tick/100);
    line(102,y,923,y);
    text(tick+'%',86,y+10,28,muted,'right');
  }
  for(const [i,r] of rows.entries()) {
    const x=xpos(i), y=ypos(r.rate);
    const f = ease(4*t-i);
    const [lo,hi] = r.interval.map(ypos);
    if (cumulative) {
      if(i>0) {
        const prev=ypos(rows[i-1].rate);
        line(xpos(i-1),prev,x,y,grid,5);
        line(xpos(i-1),prev,xpos(i-1)+207*f,prev+(y-prev)*f,teal,5);
      }
      dot(x,y,13,f===1?orange:ink);
      text(pct(r.rate),x,y-25,43,ink);
      text('Top '+num(r.end),x,488,32,ink,'center',194);
      text(ratio(r),x,532,30,teal,'center',191,400);
    } else {
      rect(x-52,y,104,439-y,teal);
      g.globalAlpha = f;
      rect(x-52,y,104,439-y,orange);
      g.globalAlpha = 1;
      line(x,lo,x,hi,ink,4);
      for(const edge of [lo,hi]) line(x-15,edge,x+15,edge,ink,4);
      rect(x-72,hi-53,144,43,paper);
      text(pct(r.rate),x,hi-17,41,ink);
      text(num(r.start)+'–',x,485,32);
      text(num(r.end),x,524,32);
    }
  }
}

function frame(draw,t,ms) {
  draw(t);
  frames.push(Buffer.from(canvas.data()));
  delay.push(ms);
}

async function render() {
  if (sites.some(r => r.interval[0] < 0.088 || r.interval[1] > 0.097)
      || bands.some(r => r.interval[1] > 0.30)) {
    throw new RangeError('The new data exceed the axes for this study.');
  }
  for (const scene of [sample,sitesPlot,t=>rankPlot(t,false),t=>rankPlot(t,true)]) {
    frame(scene,0,650);
    for (let k=1;k<20;k++) frame(scene,k/20,80);
    frame(scene,1,scene===sample?1800:3150);
  }
  await sharp(Buffer.concat(frames), {
    raw:{width,height:height*frames.length,pageHeight:height,channels:4}
  }).gif({ delay, loop:0, colours:128, dither:0, effort:5 })
    .toFile(path.join(__dirname,'figures/overview.gif'));
}
render().catch(e=>{console.error(e);process.exitCode=1;});
