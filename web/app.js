import arrivals from './arrivals.js';
import followSummary from './followSummary.js';
import networkScores from './networkScores.js';
import historyScores from './history.js';
import experiments from './experiments.js';
import pilot from './pilot.js';
import {init, use} from 'echarts/core';
import {BarChart, GraphChart, PieChart} from 'echarts/charts';
import {GridComponent, TooltipComponent} from 'echarts/components';
import {SVGRenderer} from 'echarts/renderers';
import {LabelLayout} from 'echarts/features';
import {forceSimulation,forceManyBody,forceLink,forceCollide,forceX,forceY} from 'd3-force';

use([BarChart,GraphChart,PieChart,GridComponent,TooltipComponent,SVGRenderer,LabelLayout]);
const $ = id => document.getElementById(id);
const fmt = n => n.toLocaleString('en-US');
const pct = (n,total) => (100*n/total).toFixed(1)+'%';
const short = n => Intl.NumberFormat('en',{notation:'compact',maximumFractionDigits:1}).format(n);
const colors={real:'#e2e2e5',fake:'#aa97e2'};
const types=['Original posts','Retweets','Replies'], palette=[colors.real,colors.fake,'#85b3bd'];
const state={sources:'all',period:'year',hours:'24'};
const active=[true,true,true];
let current=summary.all;
const sums = rows => rows.reduce((a,row)=>row.map((x,i)=>x+a[i]),[0,0,0]);
const sourceName=()=>document.querySelector('#sources [aria-pressed=true]').textContent;
const render = id=>init($(id),null,{renderer:'svg'});
const map=render('map'), ring=render('ring'), series=render('series');
const tooltip={confine:true,backgroundColor:'#151516',borderColor:'#47474a',
  textStyle:{color:'#e8e8ea',fontFamily:'Geist Mono, monospace',fontSize:12},extraCssText:'box-shadow:none;max-width:96%;white-space:normal;'};
const labelFont={color:'#a3a3aa',fontFamily:'Geist Mono, monospace',fontSize:11};
const expandIcon='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15"/></svg>';
$('expand').innerHTML=expandIcon;
$('reset').textContent='↺';
function stats(){
  const d=current;
  const entries=[['Stories',d.stories],['Unique accounts',d.people],
    ['Original posts',sums(d.activity)[0]],['Total events',d.events]];
  $('stats').innerHTML=entries.map(([label,n])=>
    `<div class="stat"><small>${label}</small><strong>${fmt(n)}</strong></div>`).join('');
  $('caption').textContent=sourceName()+' · '+fmt(d.pairs)+' distinct account–story pairs';
}
function labels(){
  const {stories,fake}=current;
  const segments=[['Real',stories-fake],['Fake',fake]];
  $('grand').textContent=fmt(stories);
  $('ring').setAttribute('aria-label',segments.map(([v,n])=>v+' '+pct(n,stories)).join(', '));
  ring.setOption({animation:false,color:[colors.real,colors.fake],
    tooltip:{...tooltip,formatter:p=>p.name+' · '+fmt(p.value)+' stories'},
    series:[{type:'pie',radius:['72%','94%'],padAngle:1,label:{show:false},
      data:segments.map(([name,value])=>({name,value}))}]},true);
  $('split').innerHTML=segments.map(([v,n])=>
    `<div class="breakdown"><span class="dot ${v.toLowerCase()}">${v}</span><b>${fmt(n)}</b><small>${pct(n,stories)}</small></div>`).join('');
}

// Fit the same measured graph into the available area without using verdicts for positioning.
function layout(graph,w,h){
  const compact=w<400;
  const nodes=graph.nodes.map(([host,v,n],i)=>({
    id:String(i),name:host+' · '+v, value:n,symbol:v==='real'?'circle':'roundRect',
    symbolSize:(compact?5:7)+(compact?21:31)*Math.sqrt(n/graph.nodes[0][2]),
    itemStyle:{color:colors[v],borderColor:'#070708',borderWidth:1},
    label:{show:!compact&&i<3,formatter:host,position:'bottom',color:'#eeeef0',
           textBorderColor:'#070708',textBorderWidth:3,fontSize:11,fontFamily:'Geist Mono, monospace'}
  }));
  const links=graph.links.map(([source,target,value])=>({source,target,value}));
  const sim=forceSimulation(nodes).stop()
    .force('links',forceLink(links).distance(50).strength(.12))
    .force('repel',forceManyBody().strength(-58))
    .force('x',forceX().strength(.08)).force('y',forceY().strength(.1*w/h))
    .force('collision',forceCollide(n=>n.symbolSize/2+3));
  sim.tick(180);
  for(const axis of ['x','y']){
    const size=axis==='x'?w:h;
    const min=Math.min(...nodes.map(n=>n[axis])),max=Math.max(...nodes.map(n=>n[axis]));
    for(const n of nodes)n[axis]=(n[axis]-min)/(max-min||1)*size;
  }
  // d3-force resolves links to node references. ECharts expects numeric indices.
  return {nodes, links:graph.links.map(([source,target,value])=>({source,target,value}))};
}
function describeNode(i){
  if(i<0)return fmt(current.graph.nodes.length)+' groups · '+fmt(current.graph.links.length)+' connections';
  const [,v,n,u]=current.graph.nodes[i];
  return `${fmt(n)} ${v} · ${fmt(u)} sharers`;
}
function selectNode(i){
  map.dispatchAction({type:'downplay',seriesIndex:0});
  $('picker').value=i;
  $('node').textContent=describeNode(i);
  if(i>=0)map.dispatchAction({type:'highlight',seriesIndex:0,dataIndex:i});
}
function network(){
  const graph=current.graph;
  const {nodes,links}=layout(graph,map.getWidth(),map.getHeight());
  map.setOption({animation:false,
    tooltip:{...tooltip,formatter:p=>p.dataType==='edge'?fmt(p.value)+' shared accounts':
      p.name+'<br>'+describeNode(p.dataIndex)},
    series:[{type:'graph',layout:'none',roam:true,scaleLimit:{min:.65,max:5},nodeScaleRatio:.5,
      left:26,right:26,top:28,bottom:28,draggable:true, data:nodes,links,
      labelLayout:{hideOverlap:true},lineStyle:{color:'#9999aa',opacity:.35,width:.8},
      emphasis:{focus:'adjacency',lineStyle:{color:'#efeff3',width:1.6,opacity:.95}},
      blur:{itemStyle:{opacity:.18},lineStyle:{opacity:.05}}}]},true);
  const options=nodes.map((n,i)=>new Option(n.name,i)).sort((a,b)=>a.text.localeCompare(b.text));
  $('picker').replaceChildren(new Option('Inspect a group',-1),...options);
  selectNode(-1);
}
map.on('click',p=>{if(p.dataType==='node')selectNode(p.dataIndex);});
$('picker').onchange=e=>selectNode(+e.target.value);
function zoom(factor){
  map.dispatchAction({type:'graphRoam',seriesIndex:0,zoom:factor,
    originX:map.getWidth()/2,originY:map.getHeight()/2});
}
$('plus').onclick=()=>zoom(1.4);
$('minus').onclick=()=>zoom(1/1.4);
$('reset').onclick=network;
$('expand').onclick=()=>{
 const large=$('network').classList.toggle('big');
 const label=large?'Close expanded network':'Expand network';
 $('expand').title=label;$('expand').setAttribute('aria-label',label);
 $('expand').innerHTML=large?'×':expandIcon;
 document.querySelectorAll('header,main> :not(.grid),#labels,.lower').forEach(el=>el.inert=large);
};
function timeline(){
  const year=state.period==='year', data=current.activity;
  const rows=year?Array.from({length:16},(_,i)=>sums(data.slice(i*12,i*12+12))):data.slice(120,144);
  const names=rows.map((_,i)=>year?String(2007+i):new Date(Date.UTC(2017,i,1)).toLocaleDateString('en-US',{month:'short',year:'2-digit',timeZone:'UTC'}));
  series.setOption({animation:false,grid:{left:5,right:12,top:12,bottom:10,containLabel:true},
    tooltip:{...tooltip,trigger:'axis',axisPointer:{type:'shadow'}},
    xAxis:{type:'category',data:names,axisTick:{show:false},axisLine:{lineStyle:{color:'#515158'}},
      axisLabel:{...labelFont,hideOverlap:true}},
    yAxis:{type:'value',axisLabel:{...labelFont,formatter:short},splitLine:{lineStyle:{color:'#252529'}}},
    series:types.flatMap((name,j)=>active[j]?[{type:'bar',stack:'events',name,
      itemStyle:{color:palette[j]},barMaxWidth:44,data:rows.map(row=>row[j])}]:[])},true);
  $('kinds').innerHTML=sums(rows).map((n,i)=>`<button class="dot" style="--c:${palette[i]}" aria-pressed="${active[i]}">${types[i]} · ${fmt(n)}</button>`).join('');
  [...$('kinds').children].forEach((b,i)=>b.onclick=()=>{
    if(active[i]&&active.filter(Boolean).length===1)return;
    active[i]=!active[i];timeline();$('kinds').children[i].focus({preventScroll:true});
  });
  $('eventTable').innerHTML='<thead><tr><th>UTC</th>'+types.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+
    rows.map((r,i)=>'<tr><th>'+names[i]+'</th>'+r.map(n=>'<td>'+fmt(n)+'</td>').join('')+'</tr>').join('')+'</tbody>';
}
function bar(n,total,color,display){
  return `<div class="bar" title="${fmt(n)} of ${fmt(total)}"><div class="track"><span style="--w:${100*n/total}%;--c:${color}"></span></div><b>${display}</b></div>`;
}
function audience(){
  const rows=['real','fake'].map(label=>current.reach.find(([hours,v])=>hours===+state.hours&&label===v));
  $('cohort').textContent='Outcomes for '+fmt(rows[0][2]+rows[1][2])+' eligible stories in the '+state.hours+ (state.hours==='1'?' hour':' hours')+' after the fifth distinct account shared them.';
  $('expansion').innerHTML='<div class="outcome"><span>Outcome</span>'+rows.map(r=>`<span class="dot ${r[1]}">${r[1]==='real'?'Real':'Fake'} · ${fmt(r[2])}</span>`).join('')+'</div>'+
    ['Outside reached','Linked only¹','Only newcomers','No new arrivals'].map((label,i)=>
    `<div class="outcome"><span>${label}</span>${rows.map(r=>bar(r[6-i],r[2],colors[r[1]],pct(r[6-i],r[2]))).join('')}</div>`).join('');
  $('degree').innerHTML=['1','2','3–5','6–10','11–50','51+'].map((label,i)=>
    bar(current.groups[i],current.sharers,colors.real,fmt(current.groups[i])).replace('><div class="track"',`><span>${label}</span><div class="track"`)).join('');
  $('once').textContent=pct(current.groups[0],current.sharers)+' of '+fmt(current.sharers)+' original sharers appear on just one story in this selection.';
}
function update(){
  current=summary[state.sources];stats();labels();network();timeline();audience();
}
for(const key of Object.keys(state)){
  for(const b of $(key).children){
    b.setAttribute('aria-pressed',state[key]===b.dataset.value);
    b.onclick=()=>{
      state[key]=b.dataset.value;
      for(const item of $(key).children)item.setAttribute('aria-pressed',item===b);
      if(key==='sources')update();else if(key==='period')timeline();else audience();
    };
  }
}
$('about').onclick=()=>$('methods').showModal();
$('methods').onclick=e=>{if(e.target===$('methods')&&e.offsetX<0)$('methods').close();};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){
    if($('network').classList.contains('big'))$('expand').click();
    selectNode(-1);
  }
});
$('download').onclick=()=>{
  const d=current;
  const csv=[['measure','count'],['Stories',d.stories],['Real stories',d.stories-d.fake],['Fake stories',d.fake],['Accounts',d.people],['Total events',d.events],['Unique sharers',d.sharers],['First shares',d.pairs],
    ...sums(d.activity).map((v,i)=>[types[i],v]),...d.reach.flatMap(([hour,label,...rest])=>rest.map((n,i)=>[hour+'h '+label+' '+['eligible','no arrivals','only newcomers','linked only','outside reached'][i],n]))];
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([csv.map(l=>l.join(',')).join('\n')],{type:'text/csv'}));
  a.download='summary-'+state.sources+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
const categories={outside:'Outside',linked:'Prior co-sharer',newcomer:'Newcomer'};
$('arrivalCounts').innerHTML='<thead><tr><th>Arrival</th><th>All</th><th>With lists</th><th>Matched</th><th>Actual</th><th>Other stories</th></tr></thead><tbody>'+
  Object.entries(categories).map(([k,title])=>{
    const {total,covered,hits,expected}=arrivals[k];
    return `<tr><th scope="row">${title}</th><td>${fmt(total)}</td><td>${fmt(covered)}</td><td>${fmt(hits)}</td><td>${pct(hits,covered)}</td><td>${pct(expected,1)}</td></tr>`;
  }).join('')+'</tbody>';
const [gap,lower,upper]=arrivals.outside.interval.map(n=>(100*n).toFixed(2));
$('arrivalDifference').textContent=`For outside arrivals in January–June 2018, the difference was ${gap} percentage points. The 95% weekly interval (${lower} to ${upper} points) includes zero.`;
const followChart=render('followChart');
const groupName=i=>i===followSummary.residual?'Other':'Group '+(i+1);
const {owners,edges,reciprocal}=followSummary;
$('followIntro').textContent=fmt(owners)+' accounts with archived lists form '+fmt(edges)+
  ' directed links to one another. '+pct(reciprocal,edges)+' of these links are mutual. The snapshot was collected years after the original posts.';
$('community').innerHTML=followSummary.nodes.map(([size],i)=>
  `<option value="${i}">${groupName(i)} · ${fmt(size)}</option>`).join('');
let incoming=false;
function followerView(){
  const center=+$('community').value;
  const [size,internal]=followSummary.nodes[center];
  const compact=followChart.getWidth()<370;
  const other=followSummary.nodes.map((_,i)=>i).filter(i=>i!==center);
  const nodes=followSummary.nodes.map(([n],i)=>{
    const angle=2*Math.PI*other.indexOf(i)/other.length;
    return {name:groupName(i),value:n,x:i===center?0:Math.cos(angle)*(compact?1:1.42),
      y:i===center?0:Math.sin(angle),symbolSize:(compact?32:42)+Math.sqrt(n/owners)*(compact?22:40),
      itemStyle:{color:i===center?'#f4f578':'#85b3bd'},
      label:{show:true,...labelFont,color:'#070708',fontSize:compact?10:12,
        formatter:i===followSummary.residual?'…':String(i+1)}};
  });
  const links=followSummary.links.filter(row=>row[incoming?1:0]===center).map(([source,target,value])=>
    ({source,target,value,lineStyle:{width:1+Math.sqrt(value/1200),opacity:.8,color:'#85b3bd'}}));
  followChart.setOption({animation:false,tooltip:{...tooltip,formatter:p=>p.dataType==='edge'?
    groupName(p.data.source)+' → '+groupName(p.data.target)+' · '+fmt(p.value)+' links':p.name+' · '+fmt(p.value)+' accounts'},
    series:[{type:'graph',layout:'none',left:38,right:38,top:42,bottom:42,data:nodes,links,
      edgeSymbol:['none','arrow'],edgeSymbolSize:13,emphasis:{focus:'adjacency'}}]},true);
  $('followFocus').textContent=groupName(center)+' has '+fmt(size)+' accounts and '+fmt(internal)+' links within the group.';
  const byGroup=new Map(links.map(l=>[incoming?l.source:l.target,l.value]));
  $('followCounts').innerHTML='<thead><tr><th>'+(incoming?'From':'To')+'</th><th>Accounts</th><th>Links</th></tr></thead><tbody>'+
    other.map(i=>`<tr><td><button data-group="${i}">${groupName(i)}</button></td><td>${fmt(nodes[i].value)}</td><td>${byGroup.has(i)?fmt(byGroup.get(i)):'—'}</td></tr>`).join('')+'</tbody>';
}
function centerOn(i){$('community').value=i;followerView();}
$('community').onchange=followerView;
$('followCounts').onclick=e=>{if(e.target.dataset.group)centerOn(e.target.dataset.group);};
followChart.on('click',p=>{if(p.dataType==='node')centerOn(p.dataIndex);});
for(const button of $('followDirection').children)button.onclick=()=>{
  incoming=button===$('followDirection').lastElementChild;
  for(const b of $('followDirection').children)b.setAttribute('aria-pressed',button===b);
  followerView();
};
followerView();

function highlight(){
  const end=window.scrollY+innerHeight>=document.documentElement.scrollHeight-3;
  const id=end||$('pilot').getBoundingClientRect().top<160?'pilot':$('audience').getBoundingClientRect().top<160?'audience':$('activity').getBoundingClientRect().top<160?'activity':$('network').getBoundingClientRect().top<160?'network':'overview';
  document.querySelectorAll('nav a').forEach(el=>el.hash==='#'+id?el.setAttribute('aria-current','location'):el.removeAttribute('aria-current'));
}
window.addEventListener('scroll',highlight,{passive:true});
update();highlight();
for(const chart of [map,ring,series,followChart]){
  new ResizeObserver(()=>{
    const el=chart.getDom();
    if(chart.getWidth()===el.clientWidth&&chart.getHeight()===el.clientHeight)return;
    chart.resize();
    if(chart===map)network();
    if(chart===followChart)followerView();
  }).observe(chart.getDom());
}
document.fonts.ready.then(()=>{network();timeline();});

const models={
  prior:'Training prevalence',presence:'Top 10 presence',headline_host:'Headline + host',
  timing:'Timing',personal:'Personal histories',graph:'Graph statistics',
  tabular:'Neural baseline',one_hop:'One hop',static:'Static graph',
  ordered:'Ordered paths',temporal:'Temporal graph'
};
const samples={
  unique:'Repeated URLs and closely matching headlines excluded.',
  lexical:'Only posts matching at least four words and 60% of the headline’s content words.',
  removed:'Histories and outcomes rebuilt without the ten busiest accounts before November 2017.'
};
const experimentNames={
  temporal:'Temporal GNN',pairs:'Pair GNN',independent:'Pair GNN · separate horizons',
  transition:'Pair GNN · transitions',pooled:'Pooled pairs',permuted:'Shuffled pairs',untimed:'Pairs without timing',
  tabular_transition:'Tabular · transitions',temporal_transition:'Temporal GNN · transitions',
  pooled_transition:'Pooled pairs · transitions',permuted_transition:'Shuffled pairs · transitions',
  blank_transition:'Pair features removed · transitions'
};
const historyNames={
  summary:'Pooled events',separate:'Per-account pooling',hypergraph:'Hypergraph',
  recurrent:'Recurrent memory',hybrid:'Recurrent hypergraph',selected:'Validation choice',
  empty:'Event features removed',short:'Six events per account',at_event:'No later audience data',
  shuffle:'Shuffled event order'
};
function scoreTable(keys,names,metrics,focus){
  const scale=Math.max(...keys.map(k=>metrics[k][0]));
  $('scores').innerHTML='<thead><tr><th>Model</th><th>Log loss ↓</th><th><abbr title="Average precision">AP</abbr> ↑</th></tr></thead><tbody>'+
    keys.map(key=>{
      const [loss,ap]=metrics[key];
      return `<tr><th scope="row">${names[key]}</th><td><div class="bar"><div class="track"><span style="--w:${100*loss/scale}%;--c:${key===focus?colors.fake:colors.real}"></span></div><b>${loss.toFixed(4)}</b></div></td><td>${ap.toFixed(4)}</td></tr>`;
    }).join('')+'</tbody>';
}
function historyComparison(result,audience,control,july){
  const names={...historyNames,reference:audience?'Pooled pairs · transitions':'Temporal GNN'};
  const keys=control?['empty','short','at_event','shuffle','selected']:
    ['reference','summary','separate','hypergraph','recurrent','hybrid','selected'];
  scoreTable(keys,names,result.metrics,'selected');
  const [d,lo,hi]=result.comparisons[control?'selected_at_event':'selected_reference'];
  const versus=control?'the version without later audience data':'the earlier '+names.reference;
  const detail=july?'July has too few weeks for a reliable interval.':
    '95% weekly bootstrap interval '+lo.toFixed(5)+' to '+hi.toFixed(5)+'.';
  $('difference').textContent='Validation choice minus '+versus+' in log loss was '+d.toFixed(5)+'. '+detail;
  const periods=july?['July']:['January–March','April–June'];
  const choices=result.choices.map((k,i)=>names[k]+' ('+periods[i]+')').join(' and ');
  $('interpretation').textContent='Earlier validation data selected '+choices+'. '+
    (control?'Each check retrains that choice. Later audience data describes growth on past stories before the new story appeared.':
    'Each account contributes up to 12 past stories. The hypergraph links accounts through shared stories. Recurrent memory processes those events in order.');
  $('methodsLink').href='https://github.com/Aveek-Saha/TwitterFakeNet/blob/research/gnn-sharing/research/history.md';
}
function networkComparison(result,audience,retro,july){
  const names={previous:audience?'Earlier recurrent memory':'Earlier pooled events',blind:'No monthly inputs',
    local:'Monthly activity',walk:'Activity + walks',community:'Activity + communities',
    both:'Both graph features',coverage:'Add list coverage',degree:'Add connection counts',
    random:'Counts + shuffled links',follow:'Counts + observed links'};
  const keys=retro?['both','coverage','degree','random','follow']:['previous','blind','local','walk','community','both'];
  scoreTable(keys,names,result.metrics,retro?'follow':'both');
  const [d,lo,hi]=result.comparisons[retro?'follow_degree':'both_local'];
  const detail=july?'July has too few weeks for a reliable interval.':
    '95% weekly bootstrap interval '+lo.toFixed(5)+' to '+hi.toFixed(5)+'.';
  const contrast=retro?'Observed links minus counts alone':'Both graph features minus monthly activity';
  $('difference').textContent=contrast+' in log loss was '+d.toFixed(5)+'. '+detail;
  if(retro){
    $('sampleNote').textContent='Retrospective only · The follower snapshot postdates these posts. '+$('sampleNote').textContent;
  }
  $('interpretation').textContent=retro?
    'At least one of the first five had a saved list on '+pct(result.coverage.any,result.n)+
    ' of stories. All variants include both historical graph features. Shuffling preserves incoming and outgoing counts.':
    'The monthly snapshot precedes the first post. Walks carry past activity through shared stories. Communities summarize groups from the preceding 60 days. The earlier model uses a different prediction layer.';
  $('methodsLink').href='https://github.com/Aveek-Saha/TwitterFakeNet/blob/research/gnn-sharing/research/networks.md';
}
function compareModels(){
  const sample=$('sample').value;
  const target=$('target').querySelector('[aria-pressed=true]').dataset.value;
  const view=$('experiment').value;
  const memory=view==='histories'||view==='ablation';
  const original=view==='pilot', checks=view==='checks', audience=target==='expansion';
  const period=$('testPeriod').querySelector('[aria-pressed=true]').dataset.value;
  const networkView=view==='followers'||view==='diffusion';
  $('testPeriod').hidden=!(memory||networkView);
  const result=networkView?networkScores[sample][target][period]:memory?historyScores[sample][target][period]:(original?pilot:experiments)[sample][target];
  const {n,positive,metrics}=result;
  $('sampleNote').textContent=(memory||networkView?'':'January–June 2018 · ')+fmt(positive)+' of '+fmt(n)+' test stories '+
    (audience?'reached an outside account. ':'had a fake label. ')+samples[sample];
  if(networkView)return networkComparison(result,audience,view==='followers',period==='july');
  if(memory)return historyComparison(result,audience,view==='ablation',period==='july');
  const focus=original?'temporal':audience?'transition':'pairs';
  const reference=original?'static':!checks?'temporal':audience?'permuted_transition':'permuted';
  const [delta,lo,hi]=original?result.difference:result.comparisons[focus+'_'+reference];
  const names=original?models:experimentNames;
  const keys=original?Object.keys(names):checks?
    (audience?['tabular_transition','temporal_transition','blank_transition','pooled_transition','permuted_transition','transition']:
      ['pooled','untimed','permuted','pairs']):
    (audience?['temporal','pairs','independent','transition']:['temporal','pooled','untimed','pairs']);
  scoreTable(keys,names,metrics,focus);
  const meaning=hi<0?'The first model had lower loss.':lo>0?'The second model had lower loss.':'The interval includes zero. The comparison is inconclusive.';
  $('difference').textContent=names[focus]+' minus '+names[reference]+' log loss was '+delta.toFixed(5)+
    ' (95% weekly bootstrap interval '+lo.toFixed(5)+' to '+hi.toFixed(5)+'). '+meaning;
  $('interpretation').textContent=original?'The original pilot used CPU training. The new experiments repeat the temporal baseline on the GPU.':
    checks?'Shuffling assigns each account’s history of shared stories to another position in the group. Pooling keeps the relationships without their endpoints.':
    audience?'The pair GNN models prior co-sharing among the first five. Its transition model tracks three states over 1, 6 and 24 hours — no returning accounts, linked accounts only, or at least one outside account.':
    'The pair GNN adds timing, direction and frequency of prior co-sharing among the first five to the original temporal model.';
  $('methodsLink').href='https://github.com/Aveek-Saha/TwitterFakeNet/blob/research/gnn-sharing/research/'+(original?'pilot':'architectures')+'.md';
}
$('experiment').onchange=compareModels;
$('sample').onchange=compareModels;
for(const segment of [$('target'),$('testPeriod')])for(const button of segment.children)button.onclick=()=>{
  for(const item of segment.children)item.setAttribute('aria-pressed',item===button);
  compareModels();
};
compareModels();
