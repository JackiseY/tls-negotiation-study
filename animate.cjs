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
const ink = '#30231e', red = '#982545', muted = '#67564a';
const paper = '#fff9ec', grid = '#dacebb', ochre = '#975610';
const num = n => n.toLocaleString('en-US');
const pct = (x, d=1) => (x * 100).toFixed(d) + '%';
const ratio = r => num(r.classical) + ' / ' + num(r.eligible);
const frames = [], delay = [];

function text(value,x,y,size,color=ink,align='left',weight=400,serif=false) {
  g.font = weight+' '+size+'px '+(serif ? '"Liberation Serif", Times, serif' : '"Liberation Sans", Arial, sans-serif');
  g.textAlign=align;
  g.fillStyle=color;
  g.fillText(value,x,y);
}
function line(x,y,u,v,color=grid,w=2) {
  g.beginPath();
  g.moveTo(x,y);
  g.lineTo(u,v);
  g.lineWidth=w;
  g.strokeStyle=color;
  g.stroke();
}
function dot(x,y,r,color) {
  g.fillStyle=color;
  g.beginPath();
  g.arc(x,y,r,0,2*Math.PI);
  g.fill();
}
function page(title,caption) {
  g.fillStyle=paper;
  g.fillRect(0,0,width,height);
  text('TLS 1.3    /    HTTPS over TCP',39,52,27,red,'left',700);
  text('TAIWAN     ·     NOV 2026',921,52,24,muted,'right',700);
  line(39,75,921,75,ink,3);
  text(title,39,146,57,ink,'left',700,true);
  line(39,555,921,555,ink);
  text(caption,39,608,29,muted);
}
function ease(t) {
  t = Math.max(0,Math.min(1,t));
  return t*t*(3-2*t);
}

// The two sites use the same starting list. Their eligible sets can overlap.
function sample(t) {
  page('One list, two networks','Eligibility required a completed hybrid handshake at that site.');
  text('Tranco top',39,320,39,muted);
  text(num(sites[0].end),35,399,82,ink,'left',700,true);
  text('Eligible domains',921,216,30,muted,'right');
  for (const [i,r] of sites.entries()) {
    const y = 293+160*i, color=i?ochre:red;
    const a=310, b=375, end=452;
    line(a,373,b,373,ink,3);
    line(b,373,b,y,ink,3);
    line(b,y,end,y,ink,3);
    const f=ease(t)*222;
    dot(a+Math.min(65,f)+Math.max(0,f-145),373+(i?1:-1)*Math.min(80,Math.max(0,f-65)),10,color);
    text(r.site,478,y+13,38,ink,'left',700,true);
    text(num(r.eligible),921,y+17,55,color,'right',700);
  }
  line(478,373,921,373);
}

function estimate(x,y,r,color,t) {
  const mean=x(r.rate), [lo,hi]=r.interval.map(x);
  // Only the emphasis changes. Interval endpoints and point estimates are fixed.
  g.globalAlpha=.4+.6*ease(t);
  line(lo,y,hi,y,color,6);
  for (const edge of [lo,hi]) line(edge,y-13,edge,y+13,color,3);
  dot(mean,y,Math.min(11,(hi-lo) * 0.38),color);
  g.globalAlpha=1;
}
function sitesPlot(t) {
  page('Classical handshake share','Classical / eligible domains     ·     95% Wilson intervals');
  const x=r=>317+(r-.088)*49000;
  for (const tick of [8.8,9.1,9.4,9.7]) {
    line(x(tick/100),241,x(tick/100),521);
    text(tick.toFixed(1)+'%',x(tick/100),217,29,muted,'center');
  }
  sites.forEach((r,i)=>{
    const y=308+146*i,color=i?ochre:red;
    text(r.site,39,y-3,41,ink,'left',700,true);
    text(ratio(r),39,y+40,30,muted);
    estimate(x,y,r,color,2*t-i);
    text(pct(r.rate,3),921,y+14,37,color,'right',700);
  });
}

// Separate rank bands and cumulative samples share the same linear scale.
function ranks(t,cumulative) {
  const rows=cumulative?pooled:bands;
  page(cumulative?'Expanding the campus sample':'Campus share by rank band',
    cumulative?'Cumulative counts     ·     Classical / eligible domains':
               'Classical share    ·    95% Wilson intervals    ·    Overall '+pct(sites[0].rate));
  const x=r=>332+1470*r;
  text(cumulative?'Tranco cutoff':'Tranco rank',39,212,30,muted,'left',700);
  for (const tick of [0,10,20,30]) {
    const u=x(tick/100);
    text(tick+'%',u,212,28,muted,'center');
    line(u,235,u,530);
  }
  if (!cumulative) {
    const u=x(sites[0].rate);
    g.setLineDash([9,7]);
    line(u,235,u,530,ochre,3);
    g.setLineDash([]);
  }
  for (const [i,r] of rows.entries()) {
    const y=268+i*77,f=ease(4*t-i),u=x(r.rate);
    if (cumulative) {
      text('Top '+num(r.end),39,y,32,ink,'left',700);
      text(ratio(r),39,y+30,25,muted);
      if (i) {
        const prev=x(rows[i-1].rate);
        line(prev,y-77,u,y,grid,4);
        line(prev,y-77,prev+(u-prev)*f,y-77+77*f,red,5);
        dot(prev,y-77,11,red);
      }
      dot(u,y,11,f===1?red:ochre);
    } else {
      text(num(r.start)+'–'+num(r.end),39,y+11,32,ink,'left',700);
      line(x(0),y,u,y,'#eac4c3',15);
      estimate(x,y,r,red,f);
    }
    text(pct(r.rate),921,y+14,41,red,'right',700);
  }
}

async function render() {
  if (sites.some(r=>r.interval[0]<.088 || r.interval[1]>.097) ||
      bands.some(r=>r.interval[1]>.30)) throw new RangeError('Data exceed plot bounds.');
  for (const draw of [sample,sitesPlot,t=>ranks(t,false),t=>ranks(t,true)]) {
    for (let k=0;k<=20;k++) {
      draw(k/20);
      frames.push(Buffer.from(canvas.data()));
      delay.push(k===20 ? (draw===sample ? 2100 : 3500) : 90);
    }
  }
  await sharp(Buffer.concat(frames), {
    raw:{width,height:height*frames.length,pageHeight:height,channels:4}
  }).gif({delay,loop:0,colours:128,dither:0,effort:5})
    .toFile(path.join(__dirname,'figures/overview.gif'));
}
render().catch(e=>{console.error(e);process.exitCode=1;});
