import {init,use} from 'echarts/core';
import {GraphChart} from 'echarts/charts';
import {TooltipComponent} from 'echarts/components';
import {CanvasRenderer} from 'echarts/renderers';
use([GraphChart,TooltipComponent,CanvasRenderer]);
const $=id=>document.getElementById(id);
const fmt=x=>x.toLocaleString('en-US');
const {ids,group,total}=snapshot;
function decode(s){
  const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  return new Uint32Array(bytes.buffer);
}
const ptr=decode(snapshot.ptr),dst=decode(snapshot.dst);
const n=ptr.length-1, reverse=new Uint32Array(ids.length+1);
for(const j of dst)reverse[j+1]++;
for(let j=1;j<reverse.length;j++)reverse[j]+=reverse[j-1];
const cursor=reverse.slice(),src=new Uint32Array(dst.length);
for(let i=0;i<n;i++)for(let k=ptr[i];k<ptr[i+1];k++)src[cursor[dst[k]]++]=i;
const degree=i=>reverse[i+1]-reverse[i];
const outgoing=i=>i<n?dst.subarray(ptr[i],ptr[i+1]):[];
const incoming=i=>src.subarray(reverse[i],reverse[i+1]);
const display=i=>$('reveal').checked?ids[i]:'#'+(i+1);
const lookup=new Map(ids.map((id,i)=>[id,i]));
const chart=init($('ego'));
const first=group.reduce((a,_,i)=>degree(i)>degree(a)?i:a,0);
let center=first, page=0;
const stack=[];
const colors=['#f4f578','#85b3bd','#e2e2e5','#aa97e2'];
const type=['Focus','Follower','Following','Mutual'];
function openNode(i){
  if(i===center)return;
  stack.push(center); center=i; page=0; $('direction').value='all';
  $('notice').textContent=''; render();
}
function render(){
  const kind=new Map();
  for(const i of incoming(center))kind.set(i,1);
  for(const i of outgoing(center))kind.set(i,(kind.get(i)||0)+2);
  const allowed={all:[1,2,3],in:[1,3],out:[2,3],both:[3]}[$('direction').value];
  const neighbors=[...kind.keys()].filter(i=>allowed.includes(kind.get(i))).sort((a,b)=>degree(b)-degree(a)||a-b);
  const limit=+$('limit').value,start=page*limit;
  const visible=neighbors.slice(start,start+limit),lookupLocal=new Map([center,...visible].map((i,k)=>[i,k]));
  const outgoingInfo=center<n?(total[center]?fmt(outgoing(center).length)+' following here of '+fmt(total[center])+' listed':'Empty list'):'Outgoing list unavailable';
  $('focus').textContent='Account '+display(center);
  $('info').textContent=fmt(degree(center))+' observed followers · '+outgoingInfo+' · '+fmt([...kind.values()].filter(v=>v===3).length)+' confirmed mutual';
  $('back').disabled=!stack.length;
  $('prev').disabled=page===0;
  $('next').disabled=start+limit>=neighbors.length;
  $('page').textContent=neighbors.length?(start+1)+'–'+(start+visible.length)+' of '+fmt(neighbors.length):'No observed matches';
  const nodes=[center,...visible].map((i,k)=>{
    const angle=2*Math.PI*(k-1)/visible.length-Math.PI/2;
    return {name:display(i),indexLocal:i,x:k?Math.cos(angle)*1.4:0,y:k?Math.sin(angle):0,
      symbolSize:k?10+Math.min(14,Math.log1p(degree(i))*1.4):32,
      itemStyle:{color:colors[kind.get(i)||0]},label:{show:k===0||visible.length<=24&&chart.getWidth()>600,
        color:'#e2e2e5',position:k&&Math.sin(angle)<0?'top':'bottom',fontFamily:'Geist Mono',fontSize:11}};
  });
  const links=[];
  for(const [i,source] of lookupLocal){
    for(const j of outgoing(i)){
      const target=lookupLocal.get(j);
      if(target===undefined)continue;
      const spoke=source===0||target===0;
      if(!spoke&&!$('ties').checked)continue;
      links.push({source,target,lineStyle:{opacity:spoke?.85:.14,curveness:spoke?.075:.17,
        color:spoke?colors[kind.get(source?i:j)]:'#acacc0',width:spoke?1.4:.6}});
    }
  }
  chart.setOption({animation:false,tooltip:{confine:true,renderMode:'richText',formatter:p=>
    p.dataType==='edge'?nodes[p.data.source].name+' → '+nodes[p.data.target].name:
    p.name+' · '+type[kind.get(p.data.indexLocal)||0]+'\n'+fmt(degree(p.data.indexLocal))+' observed followers'},
    series:[{type:'graph',layout:'none',roam:true,draggable:true,left:'13%',right:'13%',top:40,bottom:40,
      data:nodes,links,edgeSymbol:['none','arrow'],edgeSymbolSize:6,
      emphasis:{focus:'adjacency',lineStyle:{width:1.8,opacity:1}}}]},true);
  $('edges').innerHTML=visible.map(i=>`<tr><td><button data-index="${i}">${display(i)}</button></td><td>${type[kind.get(i)]}</td><td>${fmt(degree(i))}</td><td>${i<n?fmt(outgoing(i).length):'Unknown'}</td></tr>`).join('');
}
$('inventory').textContent=fmt(ids.length)+' accounts · '+fmt(dst.length)+' observed follows · '+fmt(n)+' archived lists';
chart.on('click',p=>{if(p.dataType==='node')openNode(p.data.indexLocal);});
$('edges').onclick=e=>{if(e.target.dataset.index)openNode(+e.target.dataset.index);};
$('search').onsubmit=e=>{
  e.preventDefault();
  const q=$('query').value.trim(),i=/^#\d+$/.test(q)?Number(q.slice(1))-1:lookup.get(q);
  if(!Number.isInteger(i)||i<0||i>=ids.length){$('notice').textContent='Account not in the retained graph.';return;}
  $('query').value=''; $('notice').textContent='';openNode(i);
};
$('back').onclick=()=>{center=stack.pop();page=0;$('direction').value='all';render();};
$('home').onclick=()=>{center=first;stack.length=0;page=0;$('direction').value='all';$('notice').textContent='';render();};
for(const key of ['direction','limit'])$(key).onchange=()=>{page=0;render();};
for(const key of ['ties','reveal'])$(key).onchange=render;
$('prev').onclick=()=>{page--;render();};$('next').onclick=()=>{page++;render();};
new ResizeObserver(()=>chart.resize()).observe($('ego'));
render();
