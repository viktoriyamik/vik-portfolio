const $=id=>document.getElementById(id), fmt=n=>n.toLocaleString('en-US'), esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const pages=['Overview','City pulse','Journeys','Stations','Rebalancing','Forecast','Scenario'], groups=['Mobility','Operations','Strategy']
let data,page=0,period=5,chosen='Sompasaari',growth=10,price=3
function stats(...items){return '<div class="stats">'+items.map(([a,b])=>'<div><small>'+a+'</small><strong>'+b+'</strong></div>').join('')+'</div>'}
function bars(list,interactive=false){
 const max=Math.max(1,...list.map(x=>Math.abs(x[1])))
 return '<div class="bars">'+list.map(([name,n],i)=>'<'+(interactive?'button data-station="'+i+'"':'div')+' class="bar"><span>'+esc(name)+'</span><b>'+fmt(n)+'</b><i><em style="width:'+Math.abs(n)*100/max+'%;background:'+(n<0?'#d85c42':'#00836f')+'"></em></i></'+(interactive?'button':'div')+'>').join('')+'</div>'
}
function chart(a,b){
 let max=Math.max(...a,...b)*1.1, y=v=>195-v*180/max
 function line(arr,color){return '<polyline fill="none" stroke="'+color+'" stroke-width="3.5" points="'+arr.map((n,i)=>n==null?'':(50+510*i/(a.length-1))+','+y(n)).join(' ')+'"/>'}
 return '<svg viewBox="0 0 580 230" role="img" aria-label="Daily departures by day of month">'+[0,.25,.5,.75,1].map(n=>'<path stroke="#cfdddf" d="M50 '+y(n*max)+'h510"/><text font-size="14" y="'+(y(n*max)+4)+'">'+Math.round(n*max/1000)+'k</text>').join('')+line(b,'#9972c4')+line(a,'#00836f')+a.map((v,i)=>'<circle cx="'+(50+510*i/(a.length-1))+'" cy="'+y(v)+'" r="4" fill="#00836f"><title>Day '+(i+1)+' · '+fmt(v)+'</title></circle>'+(!(i%7)?'<text x="'+(45+510*i/(a.length-1))+'" y="220">'+(i+1)+'</text>':'')).join('')+'</svg>'
}
function updateDateButtons(){const [year,month]=$('month').value.split('-');document.querySelectorAll('#year-buttons button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.year===year)));document.querySelectorAll('#month-buttons button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.month===month)))}
function draw(){
 updateDateButtons()
 const key=$('month').value,d=data[key],prior=data[(key.startsWith('2024')?'2023':'2024')+key.slice(4)],days=Object.values(d.days),sorted=d.stations.slice().sort((a,b)=>a[0].localeCompare(b[0])),net=v=>v[period+1]-v[period],flow=sorted.slice().sort((a,b)=>net(a)-net(b)),station=sorted.find(v=>v[0]===chosen)||flow[0],sum=a=>a.reduce((x,y)=>x+y,0)
 const toggle='<div class="row"><label>Weekday window</label><select aria-label="Weekday window" id="period"><option value="5">07–10 · Morning</option><option value="7" '+(period===7?'selected':'')+'>16–19 · Evening</option></select></div>'
 const map='<div class="box night"><h3>Station balance · Helsinki & Espoo</h3><p class="hint">+ Mint gains bikes &nbsp; − Coral loses bikes</p><svg viewBox="0 0 570 355" role="img" aria-label="Station locations, sized by absolute net flow">'+Array.from({length:10},(_,i)=>'<path d="M0 '+i*38+'h570M'+i*60+' 0v355" stroke="#234054"/>').join('')+sorted.filter(v=>v[1]).sort((a,b)=>Math.abs(net(a))-Math.abs(net(b))).map(v=>'<circle data-point="'+sorted.indexOf(v)+'" style="cursor:pointer" cx="'+(22+(v[1]-24.72)*1190)+'" cy="'+(335-(v[2]-60.145)*2320)+'" r="'+(2+Math.sqrt(Math.abs(net(v)))*.41)+'" fill="'+(net(v)>0?'#86f3bc':net(v)<0?'#ff8b67':'#ddd')+'" opacity=".86" stroke="#102b40"><title>'+esc(v[0])+' · '+net(v)+'</title></circle>').join('')+'<g fill="white" font-size="13"><text x="25" y="185">ESPOO</text><text x="354" y="314">HELSINKI</text></g></svg><p class="hint">Select a point for station details. '+sorted.filter(v=>!v[1]).length+' stations without coordinates omitted here.</p></div>'
 const heading=['Where do bikes build up?','When does the city ride?','Which connections lead?','Inside a station','Where could bikes be moved?','Can last week predict this week?','What if demand changes?'][page]
 let html='<div class="eyebrow">'+key+' &nbsp; / &nbsp; 0'+(page+1)+' OF 07</div><h2>'+heading+'</h2>'
 if(page===0)html+=stats(['Recorded trips',fmt(d.total)],['Distance · km',fmt(d.km)],['Mean minutes',d.minutes])+'<div class="summary"><span>Change from '+(key.startsWith('2024')?'2023':'2024')+' <b>'+((d.total/prior.total-1)*100).toFixed(1)+'%</b></span><span>Largest loss <b>'+esc(flow[0][0])+' '+fmt(net(flow[0]))+'</b></span><span>Largest gain <b>'+esc(flow.at(-1)[0])+' +'+fmt(net(flow.at(-1)))+'</b></span></div>'+toggle+'<div class="pair">'+map+'<div><h3>Biggest net gains</h3>'+bars(flow.slice(-5).reverse().map(v=>[v[0],net(v)]))+'<br><h3>Biggest net losses</h3>'+bars(flow.slice(0,5).map(v=>[v[0],net(v)]))+'</div></div><div class="box"><h3>Daily trips · day of month</h3><p>🟢 '+key.slice(0,4)+' &nbsp; 🟣 '+(key.startsWith('2024')?2023:2024)+'</p>'+chart(days,Object.values(prior.days))+'</div>'
 if(page===1){
 const names=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],peak=Math.max(...d.hours.flat()),i=d.hours.flat().indexOf(peak)
 html+='<p>Departures summed across each weekday. Darker cells indicate more trips.</p><div class="heat"><span></span>'+d.hours[0].map((_,h)=>'<span>'+(h%4?'':h)+'</span>').join('')+d.hours.map((a,j)=>'<b>'+names[j]+'</b>'+a.map((v,h)=>'<button aria-label="'+names[j]+' '+h+':00 · '+fmt(v)+' trips" style="background:rgba(0,105,95,'+(.06+.94*v/peak)+')"></button>').join('')).join('')+'</div><h3 id="cell">Peak · '+names[Math.floor(i/24)]+' '+i%24+':00 · '+fmt(peak)+' trips</h3>'+bars(d.hours.map((a,i)=>[names[i],sum(a)]))
 }
 if(page===2)html+='<p>Top 60 directional station pairs, including returns to the same station. Select a route to inspect its origin.</p>'+bars(d.routes.map(([s,t,n])=>[s+' → '+t,n]),true)
 if(page===3)html+='<select aria-label="Station" id="station">'+sorted.map((v,i)=>'<option value="'+i+'" '+(v===station?'selected':'')+'>'+esc(v[0])+'</option>').join('')+'</select>'+stats(['Departures',fmt(station[3])],['Returns',fmt(station[4])],['Net bikes',fmt(station[4]-station[3])])+'<div class="box"><h3>Weekday departures & returns</h3>'+bars(['AM departures','AM returns','PM departures','PM returns'].map((s,i)=>[s,station[i+5]]))+'</div><br><h3>Leading origins by departures</h3>'+bars(sorted.slice().sort((a,b)=>b[3]-a[3]).slice(0,8).map(v=>[v[0],v[3]]))
 if(page===4)html+=toggle+stats(['Net-loss stations',flow.filter(v=>net(v)<0).length],['Net-gain stations',flow.filter(v=>net(v)>0).length],['Total net loss¹',fmt(sum(flow.map(v=>Math.max(0,-net(v)))))])+'<p>First investigate a transfer from <b>'+esc(flow.at(-1)[0])+'</b> to <b>'+esc(flow[0][0])+'</b>. Check dock capacity and actual inventory before dispatch.</p>'+bars(flow.slice().sort((a,b)=>Math.abs(net(b))-Math.abs(net(a))).slice(0,10).map(v=>[v[0],net(v)]))+'<p class="hint">¹ Sum of deficits across the month. Net changes reflect trips only and cannot establish empty docks or actual transfers.</p>'
 if(page===5){
 const errors=days.slice(7).map((v,i)=>Math.abs(v-days[i]))
 html+='<p>Backtest a seasonal baseline. Each prediction uses the trip count from seven days earlier in the same month.</p>'+stats(['Test days',errors.length],['MAE · trips',fmt(Math.round(sum(errors)/errors.length))],['WAPE',(100*sum(errors)/sum(days.slice(7))).toFixed(1)+'%'])+'<div class="box"><h3>Daily trips · actual vs predicted</h3><p>🟢 Actual &nbsp; 🟣 Prior week</p>'+chart(days,[...Array(7).fill(null),...days.slice(0,-7)])+'</div><br><h3>Next seven days · baseline from month end</h3>'+bars(days.slice(-7).map((v,i)=>['Day +'+(i+1),v]))
 }
 if(page===6)html+=toggle+'<br><label>Demand change <input id="growth" type="range" min="-30" max="60" value="'+growth+'"></label><label>Assumed cost per bike moved <input id="price" type="range" min="1" max="15" value="'+price+'"></label><div id="result"></div><p>Illustration only. Scale every flow equally and budget one move per unit of net station deficit in the selected window. No actual cost or fleet data is available.</p>'
 $('view').innerHTML=html
 const estimate=()=>{growth=+$('growth').value;price=+$('price').value;let n=Math.round(sum(flow.map(v=>Math.max(0,-net(v))))*(1+growth/100));$('result').innerHTML=stats(['Trips at '+growth+'%',fmt(Math.round(d.total*(1+growth/100)))],['Moves at €'+price,fmt(n)],['Budget proxy','€'+fmt(n)])}
 if(page===6){$('price').oninput=$('growth').oninput=estimate;estimate()}
 if($('period'))$('period').onchange=e=>{period=+e.target.value;draw()}
 if($('station'))$('station').onchange=e=>{chosen=sorted[e.target.value][0];draw()}
 document.querySelectorAll('.heat button').forEach(el=>el.onclick=el.onfocus=el.onmouseenter=()=>$('cell').textContent=el.ariaLabel)
 document.querySelectorAll('[data-point],[data-station]').forEach(el=>el.onclick=()=>{chosen=el.dataset.point?sorted[el.dataset.point][0]:d.routes[el.dataset.station][0];go(3);$('view').scrollIntoView()})
 $('quality').textContent='Source check · '+fmt(d.total)+' trips by departure month. '+fmt(d.missing)+' omitted from distance and mean duration. Net flow = returns minus departures. Weekday windows exclude the ending hour.'
}
function go(n){page=n;document.querySelectorAll('nav button').forEach((el,i)=>el.setAttribute('aria-pressed',i===page));draw()}
fetch('mobility.json').then(r=>r.json()).then(j=>{
 data=j;$('month').innerHTML=Object.keys(j).map(k=>'<option>'+k+'</option>').join('');$('month').value='2024-06';$('month').onchange=draw
 const keys=Object.keys(j),years=[...new Set(keys.map(k=>k.slice(0,4)))],months=[...new Set(keys.map(k=>k.slice(5)))].sort(),monthNames={'05':'May','06':'June','07':'July'};
 $('year-buttons').innerHTML=years.map(v=>'<button type="button" data-year="'+v+'">'+v+'</button>').join('');
 $('month-buttons').innerHTML=months.map(v=>'<button type="button" data-month="'+v+'">'+(monthNames[v]||v)+'</button>').join('');
 $('year-buttons').querySelectorAll('button').forEach(b=>b.onclick=()=>{$('month').value=b.dataset.year+'-'+$('month').value.slice(5);draw()});
 $('month-buttons').querySelectorAll('button').forEach(b=>b.onclick=()=>{$('month').value=$('month').value.slice(0,4)+'-'+b.dataset.month;draw()})

 $('tabs').innerHTML=pages.map((s,i)=>([0,3,5].includes(i)?'<b>'+groups[[0,3,5].indexOf(i)]+'</b>':'')+'<button>0'+(i+1)+' &nbsp; '+s+'</button>').join('')
 document.querySelectorAll('nav button').forEach((el,i)=>el.onclick=()=>go(i));go(0)
}).catch(e=>{$('view').textContent='Could not load journey data. Please reload.';console.error(e)})
