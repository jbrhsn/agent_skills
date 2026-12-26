// Scene text and object text -> settings for the engine. Nothing in the text is ever run as code.
const COL={red:'#b8322a',orange:'#d9752b',yellow:'#e0ad2f',green:'#4b7f46',teal:'#2b7f7c',blue:'#2a5a94',navy:'#1f3350',purple:'#6a4a8c',pink:'#d58a9a',brown:'#6b4630',black:'#232427',white:'#eceae4',grey:'#8d9094',gray:'#8d9094',cream:'#e6dcc6',beige:'#cdb99b',gold:'#d9a441',silver:'#c2c5ca',terracotta:'#b5613c',charcoal:'#3b3d42',sage:'#8fa088',amber:'#d08a2c',mustard:'#c4962c',coral:'#d96c55',peach:'#e6ac86',salmon:'#d9826e',rust:'#9c4a28',maroon:'#6b2028',burgundy:'#6b1f30',crimson:'#a3202f',lavender:'#a596c4',violet:'#6f4fa0',indigo:'#36408a',cyan:'#3f9fb5',turquoise:'#3aa39c',aqua:'#6fbcbc',mint:'#a4cfb8',olive:'#6b6b35',lime:'#9cb83a',emerald:'#1f7a52',forest:'#2c4f35',sky:'#7fb0d6',slate:'#5a6672',steel:'#8796a3',bronze:'#94683a',copper:'#b06a42',tan:'#c0a27a',sand:'#d3bf98',ivory:'#eee6d2',offwhite:'#e9e5dc',chocolate:'#4a2c1e',magenta:'#a83a78',rose:'#c4707c',khaki:'#a89a6a',midnight:'#18223a',plum:'#5b3258',wine:'#6b2033'};
// "dark green" and "light blue" become one colour
const shades=v=>v.toLowerCase().replace(/\boff[- ]white\b/g,'offwhite').replace(/\b(dark|deep|light|pale|soft|bright|warm|cool|matte|muted|dusty)[ -]+([a-z]+)\b/g,(m,a,b)=>{if(!COL[b])return m;const k=/dark|deep/.test(a)?-.42:/light|pale/.test(a)?.45:0;return'#'+[1,3,5].map(i=>{const c=parseInt(COL[b].substr(i,2),16);return Math.round(k<0?c*(1+k):c+(255-c)*k).toString(16).padStart(2,'0')}).join('')});
const AXIS=['far-left','left','center','right','far-right'];
const VOC={
 look:['realistic','painted','flat'],place:['outdoors','desk','table','studio','cutout','abstract'],pattern:['soft','spots','grid','waves'],
 light:['day','sunset','sunrise','dawn','overcast','storm','night','evening','studio','morning','window','lamp','from-left','from-right','from-front','from-behind','misty','foggy','clear','soft','low'],
 sky:['clear','few-clouds','cloudy','heavy','stars','moon','rain','far','snow'],quiet:['left','right','top','center','none'],
 back:['mountains','hills','forest','city','sky','none','tall','low','snowy','rocky','green','autumn','far','near'],
 middle:['lake','sea','meadow','forest','desert','dunes','plain','calm','wavy','wide','small','none','green','dry','snowy','autumn'],
 front:['pine-trees','oak-trees','palm-trees','trees','grass','flowers','beach','none','left','right','both','tall','small','autumn'],
 wall:['plain','none','window'],table:['wood','stone','white','dark'],camera:['high','low','close','wide','level'],
 object:['on','small','big','huge','turned',...AXIS,'in-front','behind']};
const ALIAS={fall:'autumn',autumnal:'autumn',winter:'snowy',skyline:'city',cityscape:'city',buildings:'city',town:'city',skyscrapers:'city',palm:'palm-trees',palms:'palm-trees',flower:'flowers',sandy:'beach',shore:'beach',bokeh:'spots',dots:'spots',gradient:'soft',mesh:'soft',lines:'grid',neon:'grid',wave:'waves',ribbons:'waves',watercolor:'painted',painting:'painted',illustration:'flat',cartoon:'flat',vector:'flat',photo:'realistic',photorealistic:'realistic',transparent:'cutout',isolated:'cutout',interior:'desk',room:'desk',pine:'pine-trees',pines:'pine-trees',conifers:'pine-trees',oak:'oak-trees',oaks:'oak-trees',tree:'trees',ocean:'sea',water:'lake',river:'lake',field:'meadow',plains:'plain',grassland:'meadow',sand:'dunes',snow:'snowy',fog:'foggy',mist:'misty',misty:'misty',dusk:'evening',noon:'day',daylight:'day',sunny:'day',moon:'night',moonlight:'night',rainy:'rain',rain:'rain',stormy:'storm',clouds:'cloudy',blue:'clear',hill:'hills',mountain:'mountains',woods:'forest',wooden:'wood',starry:'stars',centre:'center',middle:'center',rough:'wavy',waves:'wavy',still:'calm',large:'tall',big:'tall',high:'tall'};
ALIAS.distant='far';ALIAS.dark='heavy';ALIAS.overcast=ALIAS.overcast||'heavy';
const SKIP=new Set(['a','an','the','of','and','in','some','very','at','to','side','third','light','sunlight','sun','sky','with','colour','color','background','is','from','glowing','glow','spots-of','view','scene','big-city','it','there','no-objects','nice','realistic']);
const near=(w,L)=>{const D=(a,b)=>{const m=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){let p=m[0];m[0]=i;for(let j=1;j<=b.length;j++){const t=m[j];m[j]=mn(m[j]+1,m[j-1]+1,p+(a[i-1]!=b[j-1]));p=t}}return m[b.length]};return L.map(x=>[D(w,x),x]).sort((a,b)=>a[0]-b[0]).slice(0,3).map(x=>x[1])};
const words=(s,L)=>{s=' '+s.toLowerCase().replace(/[,;]+/g,' ').replace(/\s+/g,' ')+' ';for(const m of L)if(m.includes('-'))s=s.split(' '+m.replace(/-/g,' ')+' ').join(' '+m+' ');return s.trim().split(/\s+/).filter(Boolean).map(w=>L.includes(w)?w:ALIAS[w]&&L.includes(ALIAS[w])?ALIAS[w]:L.includes(w+'s')?w+'s':L.includes(w.replace(/e?s$/,''))?w.replace(/e?s$/,''):w).filter((w,i,a)=>!(w=='trees'&&/-trees$/.test(a[i-1]||'')))};
const parseScene=(text,LIB)=>{
 const S={size:[1920,1080],place:'',light:[],sky:[],quiet:'none',back:[],middle:[],front:[],objects:[],wall:null,table:null,camera:[],pattern:[],colors:[],look:[],seed:1,bright:1,count:0,shadow:''},E=[],seen={},names=Object.keys(LIB);
 const sing=w=>names.includes(w)?w:names.includes(w.replace(/s$/,''))?w.replace(/s$/,''):null,isCol=w=>COL[w]||/^#[0-9a-f]{6}$/.test(w);
 text.split(/\r?\n/).forEach((raw,i)=>{const s=raw.replace(/^\s*(#|\/\/).*$/,'').trim();if(!s)return;const at='line '+(i+1)+': ',m=s.match(/^([a-z]+)\s*:\s*(.*)$/i);if(!m){E.push(at+'write "key: words", such as "light: sunset"');return}
  const k=m[1].toLowerCase(),v=/^(wall|table|object)$/i.test(m[1])?shades(m[2].trim()):m[2].trim();
  if(k!='object'){const q=k=='colours'?'colors':k;if(seen[q]){E.push(at+`a second "${q}" line; the first is line ${seen[q]}. Write all its words in one line, such as "${q}: ${q=='front'?'palm trees, both, 5':'word, word'}"`);return}seen[q]=i+1}
  if(k=='shadow'){if(/^(none|soft|)$/.test(v.toLowerCase()))S.shadow=v.toLowerCase();else E.push(at+'shadow is none (for hanging or flying things) or soft');return}
  if(k=='size'){const q=v.match(/(\d+)\s*[x×*]\s*(\d+)/);if(!q||q[1]<64||q[2]<64||q[1]*q[2]>1e7)E.push(at+'size must look like 1920x1080, at most 10 million pixels');else S.size=[+q[1],+q[2]];return}
  if(k=='seed'){S.seed=ab(parseInt(v))||1;return}
  if(k=='bright'){S.bright=cl(+v||1,.5,2);return}
  if(k=='colors'||k=='colours'){for(const w of shades(v).replace(/[,;]/g,' ').split(/\s+/).filter(Boolean))if(isCol(w))S.colors.push(COL[w]||w);else if(!SKIP.has(w))E.push(at+`"${w}" is not a known colour. Use a simple name or #hex`);return}
  if(!(k in VOC)){E.push(at+`unknown key "${k}". Use: size, place, light, sky, back, middle, front, wall, table, object, camera, quiet, look, pattern, colors, bright, seed, shadow`);return}
  const L=VOC[k],ok=[];let ob=null;
  for(const w of words(v,L)){
   if(k=='object'){const n=sing(w);if(n&&!ob){ob={name:n,w:[],on:null,turn:0};continue}if(n&&ob&&ok.at(-1)=='on'){ok.pop();ob.on=n;continue}if(ob&&isCol(w)){ob.color=COL[w]||w;continue}if(ob&&MATS[w]){ob.mat=w;continue}}
   if((k=='wall'||k=='table')&&isCol(w)){S[k+'C']=COL[w]||w;continue}
   if(/^-?\d+(%|°)?$/.test(w)){if(k=='object'&&ob){if(ok.at(-1)=='turned')ob.turn=parseInt(w)}else S.count=parseInt(w);continue}
   if(L.includes(w)){ok.push(w);continue}if(SKIP.has(w))continue;
   E.push(at+`"${w}" is not known for ${k}. ${k=='object'&&ob?'After the name use a colour (or #hex), a side (left, center, right), small, big, turned 30':k=='wall'||k=='table'?'Use a colour or #hex'+(k=='table'?', wood, stone, white, dark':''):'Nearest: '+near(w,k=='object'?names:L).join(', ')}`)}
  if(k=='object'){if(!ob)E.push(at+'name one known object: '+names.join(', '));else{ob.w=ok;S.objects.push(ob)}}
  else if(k=='place')S.place=ok[0]||'';else if(k=='quiet')S.quiet=ok[0]||'none';else S[k]=ok});
 if(S.back.includes('city')&&!S.middle.length)S.middle=['lake','calm'];
 if(S.wall&&S.wall.includes('window')){if(!S.back.length&&!S.middle.length)S.back=['hills'];if(!S.place)S.place='desk';else if(!['desk','table'].includes(S.place))E.push('"wall: window" needs "place: desk"')}
 const land=S.back.length+S.middle.length+S.front.length;
 if(S.pattern.length||S.place=='abstract'){S.place='abstract';if(land||S.objects.length)E.push('an abstract background has only: pattern, colors, quiet, size. Remove the back, middle, front and object lines')}
 if(!S.place)S.place=land?'outdoors':S.objects.length>1?'desk':S.objects.length?'cutout':'outdoors';
 if(['studio','cutout'].includes(S.place)&&land)E.push('back, middle and front work outdoors or behind a desk. Remove them, or write "place: outdoors"');
 if(S.place=='cutout'&&!S.objects.length)E.push('place: cutout needs an object line');
 if(S.objects.length>9)E.push('at most 9 objects in one picture');return{S,E}};
// ---- object text
const parseObject=(name,text)=>{const o={parts:[],lamps:[],main:null},E=[];
 text.split(/\r?\n/).forEach((raw,i)=>{const s=raw.replace(/^\s*#.*$/,'').trim();if(!s)return;const at=`${name} line ${i+1}: `,m=s.match(/^([a-z]+)(?:\s+([a-z]+))?\s*:\s*(.*)$/i);if(!m){E.push(at+'write "shape material: numbers; options"');return}
 const k=m[1].toLowerCase(),v=m[3];let mat=m[2];if(k=='about')return;if(k=='main'){o.main=v.trim();if(!MATS[o.main])E.push(at+'unknown material');return}
 if(k=='glow'){const n=(v.match(/-?[\d.]+/g)||[]).map(Number);if(n.length<4)E.push(at+'glow needs x y z power n');else o.lamps.push({p:n.slice(0,3),w:mn(4000,n[3]),dn:/down/.test(v)});return}
 const cut=k=='cut',kind=cut?mat:k;if(!['spin','tube','slab','box','ball','ring','spokes'].includes(kind)){E.push(at+`"${kind}" is not a shape. Use spin, tube, slab, box, ball, ring, spokes, or cut + shape`);return}
 let mc=null;if(!cut&&COL[mat]&&!MATS[mat]){mc=COL[mat];mat='gloss'}
 if(!cut&&!MATS[mat]){E.push(at+`"${mat}" is not a material. Nearest: ${near(mat||'',Object.keys(MATS)).join(', ')}`);return}
 const cutAt=v.search(/[a-z]/i),head=cutAt<0?v:v.slice(0,cutAt),opt=(cutAt<0?'':v.slice(cutAt)).toLowerCase();
 const G=head.replace(/;/g,'').split(',').map(g=>g.trim().split(/\s+/).filter(Boolean).map(Number)).filter(g=>g.length);if(G.flat().some(q=>!isFinite(q)||ab(q)>2000)){E.push(at+'a number is wrong or over 2000');return}
 const get=(w,n)=>{const q=opt.match(new RegExp('\\b'+w+'\\s+((?:-?[\\d.]+[\\s,;]*){'+n+'})'));return q?q[1].replace(/[;,]/g,' ').trim().split(/\s+/).map(Number):null};
 const p={ln:i+1,k:kind,mat:cut?null:mat,cut,round:(get('round',1)||[])[0],at:get('at',3)||[0,0,0],turn:get('turn',3)||[0,0,0]};if(/\bsmooth\b/.test(opt))p.smooth=1;for(const w of['join','rough','grain','bend'])if(get(w,1))p[w]=get(w,1)[0];
 if(mc){p.hex=mc;p.fixed=1}
 const c=opt.match(/colou?r\s+(#[0-9a-f]{6}|[a-z]+)/);if(c){p.hex=c[1][0]=='#'?c[1]:COL[c[1]];p.fixed=1;if(!p.hex)E.push(at+'unknown colour '+c[1])}
 if(kind=='box'||kind=='ball'){if(G.length!=1||G[0].length!=3||G[0].some(q=>q<=0)){E.push(at+kind+' needs three sizes: width height depth');return}p.size=G[0]}
 else if(kind=='ring'||kind=='spokes'){const g=G[0]||[];if(G.length!=1||g.length!=(kind=='ring'?2:4)||g.some(q=>!(q>0))){E.push(at+(kind=='ring'?'ring needs two numbers: radius thickness':'spokes needs four numbers: from-radius to-radius thickness count'));return}
  const fr=(get('from',1)||[0])[0],to=(get('to',1)||[360])[0],P=(R,d)=>{const q=d*Math.PI/180;return[R*Math.sin(q),R*Math.cos(q),0]};p.k='tube';
  if(kind=='ring'){const n=mx(4,Math.ceil(ab(to-fr)/11.25));p.r=g[1];p.pts=[...Array(n+1).keys()].map(i=>[...P(g[0],fr+(to-fr)*i/n),g[1]])}
  else{const n=mn(24,Math.round(g[3]));for(let i=1;i<n;i++)o.parts.push({...p,r:g[2],smooth:0,at:p.at.slice(),turn:p.turn.slice(),pts:[[...P(g[0],360*i/n+6),g[2]],[...P(g[1],360*i/n+6),g[2]]]});p.r=g[2];p.smooth=0;p.pts=[[...P(g[0],6),g[2]],[...P(g[1],6),g[2]]]}}
 else if(kind=='tube'){if(G.length<2||G.some(g=>g.length<3)){E.push(at+'tube needs points "x y z radius", with commas between them');return}p.pts=G;p.r=G[0][3]||1;if(/straight/.test(opt))p.smooth=0}
 else{if(G.length<3||G.some(g=>g.length!=2)){E.push(at+kind+' needs at least three points "x y", with commas between them');return}if(kind=='spin'&&G.some(g=>g[0]<0)){E.push(at+'spin outlines need x of 0 or more');return}p.pts=G;if(kind=='slab')p.d=(get('thick',1)||[1])[0]}
 const A=cl((get('around',1)||[1])[0],1,24),row=get('row',4);
 for(let a=0;a<A;a++)for(let b=0;b<(row?cl(row[0],1,24):1);b++){const q={...p,at:p.at.slice(),turn:p.turn.slice()};if(row)q.at=q.at.map((v,k)=>v+b*row[k+1]);if(A>1){const t=360*a/A+(p.bend?11*Math.sin(a*7.3):0),r=t*Math.PI/180,[x,y,z]=q.at;q.at=[x*Math.cos(r)+z*Math.sin(r),y,-x*Math.sin(r)+z*Math.cos(r)];q.turn[1]+=t;if(p.bend)q.turn[0]+=7*Math.sin(a*4.1)}o.parts.push(q)}
 });if(!o.parts.length&&!E.length)E.push(name+': no shapes');if(o.parts.length>90)E.push(name+': more than 90 parts');o.main=o.main||(o.parts[0]||{}).mat;o.err=E;return o};
const build=(it,LIB)=>{const o=parseObject(it.name,LIB[it.name]);if(o.err.length)throw Error(o.err.join('\n'));if(it.mat){for(const p of o.parts)if(p.mat==o.main&&!p.fixed)p.mat=it.mat;o.main=it.mat}
 // a green plant means green leaves, not a green pot
 const cc=it.color&&lin(it.color);o.color=cc&&cc[1]>cc[0]*1.15&&cc[1]>cc[2]*1.15&&o.main!='leaf'&&o.parts.some(p=>p.mat=='leaf')?null:it.color;o.yaw=it.turn;o.scale=it.w.includes('small')?.7:it.w.includes('huge')?1.9:it.w.includes('big')?1.35:1;o.pos=[0,0,0];return prepObject(o)};
// ---- light and landscape
const sunOf=S=>{const h=w=>S.light.includes(w);return{l:h('from-left'),r:h('from-right'),f:h('from-front'),b:h('from-behind')}};
const kindOf=S=>{const h=(...a)=>a.some(w=>S.light.includes(w));return h('sunset')?'sunset':h('dawn','sunrise','morning')?'dawn':h('storm')?'storm':h('night')||S.sky.includes('stars')||S.sky.includes('moon')?'night':h('evening')?'evening':S.sky.includes('rain')?'storm':h('overcast')?'overcast':h('studio')?'studio':'day'};
const landOf=(S,w,h,q)=>{const k0=kindOf(S),light=k0=='evening'?'sunset':k0=='studio'?'day':k0,g=sunOf(S),has=(k,...a)=>a.some(x=>S[k].includes(x)),low=light=='sunset'||light=='dawn'||light=='night',quiet=S.quiet;
 const az=low?(g.r?15:g.l?-15:g.b?150:g.f?3:quiet=='left'?15:-15):(g.r?62:g.l?-62:g.b?160:g.f?25:-55);
 const T={near:0,hills:0,mount:0,trees:1,dens:.62},water=has('middle','lake','sea'),sea=has('middle','sea'),des=has('middle','desert','dunes'),calm=has('middle','wavy')||light=='storm'?1.6:has('middle','calm')?.55:sea?1.35:.85;
 T.shore=sea?9000:water?has('middle','small')?230:has('middle','wide')?900:520:des?25:has('middle','forest')?90:330;
 if(has('back','mountains')){T.mount=has('back','tall')?1050:has('back','low')?480:800;T.mD=has('back','near')?1900:2600;T.mW=2400;T.hills=des?0:150;T.gap=az/57;T.gapS=low?.65:.2;T.snow=has('back','snowy')?T.mount*.5:has('back','rocky','green')?9999:T.mount*.78;if(has('back','green'))T.treeline=700}
 if(has('back','hills'))T.hills=has('back','tall')?300:has('back','low')?110:190;
 const city=has('back','city');if(city){T.shore=sea?1100:water?700:420;T.trees=has('back','forest')?1:0;T.flat=.3}
 if(has('back','forest')||has('middle','forest')){T.dens=.95;T.hills=T.hills||70}
 if(!has('back','mountains','hills','forest')&&!has('middle','forest')){T.trees=0;T.hills=0}
 if(des)Object.assign(T,{dunes:has('back','mountains')?22:38,dW:210,shore:30,trees:0,hills:0,rock:0,flat:1.2});
 if(has('back','autumn')||has('middle','autumn')||has('front','autumn'))T.autumn=1;if(!des&&(S.sky.includes('snow')||has('middle','snowy')))T.white=1;
 if(has('middle','dry')||T.autumn){T.grassA=[.11,.085,.03];T.grassB=[.23,.18,.07]}else if(!water&&!des){T.grassA=[.042,.062,.02];T.grassB=[.105,.125,.045]}
 const left=has('front','left'),right=has('front','right'),both=has('front','both'),kind=has('front','palm-trees')?'palm':has('front','oak-trees','trees')?'oak':'pine',trees=has('front','pine-trees','oak-trees','palm-trees','trees'),sand=has('front','beach')||(kind=='palm'&&!has('front','grass')&&!has('middle','meadow')),grass=has('front','grass','flowers');T.sand=sand?1:0;
 const side=both?0:right?1:left?-1:quiet=='left'?1:-1,R=rng(S.seed*77+5);
 if(water&&(trees||sand||grass)){T.near=1.1;T.bankE=30;if(both||(!trees&&!left&&!right)){T.bankE=trees?62:sand?24:11;T.near=.7}else{T.bankS=side;T.bankX=sand?(trees?-.32:-.2):trees?.02:.1;if(trees)T.bankE=66}}
 const f=w*.95,hz=quiet=='top'?.66:sea?.52:has('back','mountains')?.6:.56,eye=has('camera','high')?9:des?11:has('camera','low')?1.3:2.4,spr=[];
 if(trees){const n=cl(S.count||(has('front','small')?3:5),1,14),tall=has('front','tall')?1.25:has('front','small')?.6:1;for(let i=0;i<n;i++){const s=side||(i%2?1:-1),z=19+i*(26/n)+R()*3,edge=.5/.95*z,u=n==1?.2:i/(n-1),x=s*edge*(1-.5*u*(.85+.3*R())-(kind=='oak'?.1:.02)),mH=(hz*h*.93)/f*z+eye;spr.push({kind,z,x,H:mn(mH*(1-.38*u*(.6+.8*R())),kind=='oak'?13:kind=='palm'?12:17)*tall,seed:S.seed*31+i*7+1})}}
 const heavy=has('sky','heavy')?1:0,farRain=has('sky','rain')&&has('sky','far')?1:0,el=light=='night'&&water?mn(14,Math.atan(.8*(1-hz)*h/f)*180/Math.PI):low&&light!='night'&&has('light','low')?2.7:0;
 return{w,h,ss:q,light,heavy,farRain,el,seed:S.seed,az,horizon:hz,eye,lens:.95,mist:has('light','foggy')?1.4:has('light','misty')?.75:has('light','clear')?.04:low?.25:light=='storm'?.05:.12,vis:has('light','clear')?26000:15000,clouds:has('sky','clear')?0:has('sky','rain')?1.2:has('sky','few-clouds')?.35:has('sky','cloudy')?.85:light=='storm'?1.35:light=='overcast'?.95:light=='night'?(has('sky','stars','moon')?0:.12):.5,T,water:water?1:0,calm,city,flowers:has('front','flowers')?1:0,grass:des||sand||T.white?0:grass||!water?(has('front','tall')&&!trees?1.6:1):trees?1:0,sprites:spr,bright:S.bright}};
// ---- objects: side by side without touching, or on top of each other
const turnY=(p,a)=>[p[0]*Math.cos(a)+p[2]*Math.sin(a),p[1],-p[0]*Math.sin(a)+p[2]*Math.cos(a)];
const placeObjects=(objs,items,half,quiet)=>{let a=-half,b=half;if(quiet=='left')a=-half*.18;if(quiet=='right')b=half*.18;const X={'far-left':-.88,left:-.52,center:0,right:.52,'far-right':.88},row=[];
 items.forEach((it,i)=>{const o=objs[i],y=o.yaw*Math.PI/180;const xs=[];for(const p of[[o.lo[0],0,o.lo[2]],[o.lo[0],0,o.hi[2]],[o.hi[0],0,o.lo[2]],[o.hi[0],0,o.hi[2]]])xs.push(turnY(p,y)[0]*o.scale);o.L=-mn(...xs);o.Rr=mx(...xs);o.z=it.w.includes('in-front')?-17:it.w.includes('behind')?19:0;
  if(it.on){let j=-1;items.forEach((q,k)=>{if(k<i&&q.name==it.on)j=k});if(j<0)throw Error(`"${it.name} on ${it.on}": write the ${it.on} on a line before it`);o.base=objs[j];return}
  const w=AXIS.find(q=>it.w.includes(q));o.t=w?mix(a,b,(X[w]+1)/2):null;row.push(o)});
 const free=row.filter(o=>o.t==null);free.forEach((o,i)=>o.t=mix(a,b,(i+1)/(free.length+1)));
 for(const z of[-17,0,19]){const r=row.filter(o=>o.z==z).sort((p,q)=>p.t-q.t);for(let k=0;k<60;k++){for(let i=0;i+1<r.length;i++){const need=r[i].Rr+r[i+1].L+2.2,g=r[i+1].t-r[i].t;if(g<need){const e=(need-g)/2;r[i].t-=e;r[i+1].t+=e}}for(const o of r)o.t=cl(o.t,mn(0,-half*.98+o.L),mx(0,half*.98-o.Rr))}}
 for(const o of row)o.pos=[o.t,-o.lo[1]*o.scale,o.z];for(const o of objs)if(o.base){const B=o.base;o.pos=[B.pos[0],B.pos[1]+B.hi[1]*B.scale-o.lo[1]*o.scale,B.pos[2]]}};
const lampAt=(o,l,k)=>{const s=o.scale,q=turnY(l.p,o.yaw*Math.PI/180),p=l.w*s*s*(k=='evening'||k=='night'?2.1:k=='storm'?1.5:.4);return{p:q.map((v,i)=>v*s+o.pos[i]),c:[p,p*.66,p*.36],r:2.2*s,dn:l.dn}};
const RAYS={preview:{rays:10,keyRays:4,gi:3},final:{rays:16,keyRays:8,gi:2}};
// camera that fits everything
const fitCam=(objs,w,h,S)=>{const pts=[];for(const o of objs)for(const p of o.parts)if(!p.cut)for(const c of p.c8)pts.push(turnY(c,o.yaw*Math.PI/180).map((v,i)=>v*o.scale+o.pos[i]));
 const lo=[0,1,2].map(i=>mn(...pts.map(p=>p[i]))),hi=[0,1,2].map(i=>mx(...pts.map(p=>p[i]))),R=Math.hypot(...lo.map((v,i)=>hi[i]-v))/2,e=(S.camera.includes('low')?6:S.camera.includes('high')||hi[1]-lo[1]<.3*(hi[0]-lo[0])?40:20)*Math.PI/180,lens=2.6,f=lens*mn(w,h),dir=[.1,Math.sin(e),-Math.cos(e)];let D=R*6,look=lo.map((v,i)=>(v+hi[i])/2),eye;
 for(let it=0;it<9;it++){eye=look.map((v,i)=>v+dir[i]*D);if(it==8)break;const C=camera({eye,look,f});let a=1e9,b=-1e9,t=1e9,u=-1e9;for(const P of pts){const d=P.map((v,i)=>v-eye[i]),dt=(m)=>d[0]*m[0]+d[1]*m[1]+d[2]*m[2],z=dt(C.z),X=dt(C.x)/z,Y=dt(C.y)/z;a=mn(a,X);b=mx(b,X);t=mn(t,Y);u=mx(u,Y)}
  const fw=mx((b-a)*f/w/.7,(u-t)*f/h/.76),mX=(a+b)/2+.05*(b-a),mY=(t+u)/2-.02*(u-t);look=look.map((v,i)=>v+(C.x[i]*mX+C.y[i]*mY)*D);D*=fw}
 return{eye,look,lens,R}};
// main entry. opt.layers: also give back and front (or object and shadow) as separate pictures
const drawScene=async(text,LIB,src,K,mode,log,opt={})=>{const{S,E}=parseScene(text,LIB);if(E.length)throw Error(E.join('\n'));const t0=performance.now(),full=opt.limit||62e3;DEAD=t0+full;let r,slow=0;
 if(S.place=='abstract'){let[w,h]=S.size;const s=mode=='preview'?mn(1,640/mx(w,h)):1;w=Math.round(w*s);h=Math.round(h*s);r={canvas:drawAbstract({w,h,kind:S.pattern[0]||'soft',cols:S.colors.length?S.colors:['#141a33','#3b5bdb','#7a4fd0','#2bb3b1'],seed:S.seed,quiet:S.quiet,bright:S.bright}),S,objs:[]}}
 else try{r=await drawBase(S,LIB,src,K,mode,log,{})}catch(e){if(e.message!='TIME'||mode=='preview')throw e;slow=1;DEAD=performance.now()+22e3;r=await drawBase(S,LIB,src,K,'preview',log,{})}
 const look=S.place=='abstract'?'':S.look[0],lay={};let late=0;
 if(opt.layers&&!slow&&S.place!='abstract'){const cutBy=(R,f)=>{const m=newCan(R.W,R.H),g=m.getContext('2d'),I=g.createImageData(R.W,R.H);for(let i=0;i<R.W*R.H;i++)I.data[i*4+3]=f(i)?255:0;g.putImageData(I,0,0);const c=newCan(r.canvas.width,r.canvas.height),x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(m,0,0,c.width,c.height);x.globalCompositeOperation='source-in';x.drawImage(r.canvas,0,0);return c};DEAD=t0+mx(full,84e3);try{
  if(r.cut){lay.object=(await drawBase(S,LIB,src,K,mode,log,{noShadow:1})).canvas;lay.shadow=cutBy(r.raw,i=>0);const g=lay.shadow.getContext('2d');g.globalCompositeOperation='source-over';g.drawImage(r.canvas,0,0);g.globalCompositeOperation='destination-out';g.drawImage(lay.object,0,0)}
  else if(S.objects.length){lay.front=cutBy(r.raw,i=>r.raw.I[i]>=3&&r.raw.I[i]<3+S.objects.length);lay.back=(await drawBase(S,LIB,src,K,mode,log,{ghost:1})).canvas}
  else{const lim=S.middle.includes('lake')||S.middle.includes('sea')?75:32;lay.front=cutBy(r.raw,i=>{const z=r.raw.Z[i];return z>0&&z<lim});const S2={...S,front:[],noNear:1};lay.back=(await drawBase(S2,LIB,src,K,mode,log,{})).canvas}
  for(const k in lay)if(k!='shadow')lay[k]=restyle(lay[k],look)}catch(e){if(e.message!='TIME')throw e;late=1}}
 const rect=[];if(r.cam){const w=r.vw,h=r.vh,C=camera({eye:r.cam.eye,look:r.cam.look,f:1}),f=r.cam.f||r.cam.lens*mn(w,h);r.objs.forEach((o,i)=>{let a=9,b=-9,c=9,d=-9;for(const p of o.parts)if(!p.cut)for(const q of p.c8){const P=turnY(q,o.yaw*Math.PI/180).map((v,k)=>v*o.scale+o.pos[k]-r.cam.eye[k]),dt=m=>P[0]*m[0]+P[1]*m[1]+P[2]*m[2],z=dt(C.z),x=.5+dt(C.x)/z*f/w,y=.5-(dt(C.y)/z-(r.cam.sy||0))*f/h;a=mn(a,x);b=mx(b,x);c=mn(c,y);d=mx(d,y)}rect.push({name:S.objects[i].name,on:S.objects[i].on,x0:a,x1:b,y0:c,y1:d,z:o.pos[2]})})}
 const notes=inspect(r.canvas,S,r.objs||[],rect);(r.objs||[]).forEach((o,i)=>{for(const p of looseParts(o).slice(0,2))notes.push(`${S.objects[i].name} line ${p.ln}: this ${p.k} touches nothing. Move it until it meets another part.`)});
 if(S.place=='outdoors'&&!S.objects.length&&(S.camera.includes('wide')||S.camera.includes('close')))notes.push('"camera: wide" and "close" change nothing in scenery without objects. Take the line out; "quiet: top" lowers the horizon, "back: low" or "tall" changes the hills.');
 if(opt.layers&&(late||slow))notes.push('No time was left for the separate layers. Use a smaller size for them.');if(opt.layers&&S.place=='abstract')notes.push('An abstract background has no layers.');
 if(slow)notes.push('This computer was too slow for the full size, so this is the small version. Close other programs or use a smaller size.');
 r.canvas=restyle(r.canvas,look);return{canvas:r.canvas,S,cut:r.cut,notes:[...new Set(notes)],layers:lay,slow}};
const drawBase=async(S,LIB,src,K,mode,log,opt)=>{let[w,h]=S.size;const pre=mode=='preview';if(pre){const s=640/mx(w,h);if(s<1){w=Math.round(w*s);h=Math.round(h*s)}}
 const q=pre?1:w*h>4e6?1:1.5,k=kindOf(S),g=sunOf(S),objs=S.objects.map(o=>build(o,LIB)),out=S.place=='outdoors',room=S.place=='desk'||S.place=='table',ray=RAYS[pre?'preview':'final'],lamps=[];
 if(out&&!objs.length){const r=await drawLand(landOf(S,w,h,q),src.land,K,log);weather(r.canvas,S);return{canvas:r.canvas,S,objs:[],raw:{Z:r.Z,W:r.S.W,H:r.S.H}}}
 const wantLand=out||(room&&S.back.length+S.middle.length>0),rig={...RIGS[k=='dawn'?'sunset':k=='storm'?'overcast':k]},rad=Math.PI/180;
 const az=(g.r?52:g.b?-150:g.f?-20:-52)*rad,el=({day:42,sunset:24,dawn:26,evening:38,night:42,overcast:70,studio:50,storm:65}[k])*rad;rig.k=[Math.sin(az)*Math.cos(el),Math.sin(el),(wantLand?1:-1)*Math.cos(az)*Math.cos(el)*.8];
 if(k=='dawn'){rig.c=[5,3.6,2.4];rig.up=[.6,.66,.85]}
 const setLamps=()=>{for(const o of objs)for(const l of o.lamps)lamps.push(lampAt(o,l,k))};
 if(S.place=='cutout'||S.place=='studio'){const cut=S.place=='cutout';if(objs.length==1&&!S.objects[0].turn)objs[0].yaw=-24;const span=objs.reduce((a,o)=>a+(o.hi[0]-o.lo[0])*o.scale*.65,2);placeObjects(objs,S.objects,objs.length>1?span:1,'none');setLamps();const c=fitCam(objs,w,h,S),st=k=='day'||k=='studio';if(S.quiet=='left'||S.quiet=='right'){const s=(S.quiet=='left'?-1:1)*c.R*.75;c.look[0]+=s;c.eye[0]+=s}
  const base=st?{...RIGS.studio}:rig;if(g.r)base.k=[-base.k[0],base.k[1],base.k[2]];const r=await drawSolid({w,h,ss:pre?1.5:q,objs,shadow:opt.noShadow||S.shadow=='none'?false:undefined,rig:base,cut,floor:['matte',S.wallC||'#c9c4ba'],wall:cut?null:{z:c.R*5,m:['wall',S.wallC||'#c9c4ba']},cam:c,lamps,seed:S.seed,bright:S.bright,far:c.R*30,...ray},src.solid,K,log);return{canvas:r.canvas,S,cut,objs,cam:c,vw:w,vh:h,raw:r}}
 // desk, or a stone ledge outdoors
 const wide=S.camera.includes('wide')?1.25:S.camera.includes('close')?.72:1,f=.95*w,need=objs.length?mx(...objs.map(o=>o.hi[1]*o.scale)):10;
 let half=mx(w/h>1?28:18,objs.reduce((a,o)=>a+(o.hi[0]-o.lo[0])*o.scale*.6,5))*wide;if(objs.length==1&&S.quiet=='none')half=mx(20,need*w/h*.75)*wide;let D=half*2*f/w;const tall=S.objects.some(o=>o.on)?1.5:1;if(need*tall>1.45*D*h/2/f){D=need*tall/1.45*2*f/h;half=D*w/2/f}
 placeObjects(objs,S.objects,half*.9,S.quiet);setLamps();const eyeY=D*(S.camera.includes('high')?.42:S.camera.includes('low')?.08:.2),hh=D*h/2/f;
 const tb=S.table&&S.table[0],tc=S.tableC,floor=tb=='stone'?['stone',tc]:tb=='white'?['plastic','#d9d6cf']:tb=='dark'?['wood','#4d3524']:tc?['matte',tc]:out&&!tb?['wood','#75604a']:['wood'];
 let backdrop=null,cam,hole=null,all=objs,wc=S.wallC;const win=wantLand&&S.wall&&S.wall.includes('window');const lum=c=>{const[r,g,b]=lin(c);return r*.3+g*.6+b*.1};if(wc&&lum(wc)>.45&&floor[0]!='wood'&&lum(floor[1]||'#8b8983')>.45)wc='#'+[1,3,5].map(i=>Math.round(parseInt(wc.substr(i,2),16)*.76).toString(16).padStart(2,'0')).join('');if(lamps.length&&!wantLand&&wc&&lum(wc)<.07)wc='#'+lin(wc).map(v=>Math.round(255*pw(cl(v*(.07/mx(.004,lum(wc)))),1/2.2)).toString(16).padStart(2,'0')).join('');
 if(wantLand){const o=landOf(S,w,h,1);o.sprites=[];o.T.near=0;o.grass=0;o.eye=7;const r=await drawLand(o,src.land,K,log);backdrop=blurUp(r.C,w,h,Math.round(w*q),Math.round(h*q),LIGHTS[o.light].ex/rig.ex,1.6*w/1920);cam={eye:[0,eyeY,-D],look:[0,eyeY,0],f,sy:-(h/2-h*o.horizon)/f};if(win){const z=D+46,X=u=>(u-.5)*w/f*z,Y=v=>eyeY+((.5-v)*h/f+cam.sy)*z,u0=S.quiet=='left'?.42:.09,u1=S.quiet=='right'?.58:.91,top=Y(S.quiet=='top'?.3:.06),bot=mx(z*.03,Y(.8)),b=z*.012;hole=[X(u0),X(u1),bot,top];all=[...objs,windowFrame(hole,b,w*(u1-u0)/h)];for(const k of['up','side','down'])rig[k]=rig[k].map(v=>v*.95)}}
 else{cam={eye:[0,eyeY+D*.05,-D],look:[0,hh*.62,0],f};if(S.light.includes('window')||k=='day'||k=='sunset'||k=='dawn'){const s=g.r?1:-1;rig.k=nrm([s*.86,k=='day'?.52:.4,-.42]);const t=170/ab(rig.k[0]);rig.win={x:s*170,y:rig.k[1]*t+30,z:rig.k[2]*t+22,w:54,h:44};rig.c=rig.c.map(v=>v*1.15);rig.s=mn(rig.s,.035);rig.up=rig.up.map(v=>v*(k=='day'?1:.66));rig.side=rig.side.map(v=>v*(k=='day'?1:.75));if(k=='day')rig.ex*=1.12}}
 const r=await drawSolid({w,h,ss:q,objs:all,hole,ghost:opt.ghost,rig,floor,floorBox:wantLand?[-1e4,1e4,-1e4,win?46:30]:null,wall:wantLand&&!win?null:{z:46,m:['wall',wc||(k=='night'||k=='evening'?'#5a6672':'#b9ad9b')]},backdrop,cam,lamps,seed:S.seed,bright:S.bright,far:500,...ray},src.solid,K,log);if(wantLand)weather(r.canvas,S,r);return{canvas:r.canvas,S,objs,cam,vw:w,vh:h,raw:r}};
// the far picture behind near objects: a little out of focus, like a lens
const blurUp=(C,w,h,W,H,k,R)=>{R=Math.round(R*2);let A=C;for(let it=0;it<(R?2:0);it++)for(const v of[0,1]){const B=new Float32Array(C.length),a=v?h:w,b=v?w:h,sa=(v?w:1)*3,sb=(v?1:w)*3;for(let y=0;y<b;y++)for(let c=0;c<3;c++){let s=0;for(let i=-R;i<=R;i++)s+=A[y*sb+cl(i,0,a-1)*sa+c];for(let i=0;i<a;i++){B[y*sb+i*sa+c]=s/(2*R+1);s+=A[y*sb+mn(a-1,i+R+1)*sa+c]-A[y*sb+mx(0,i-R)*sa+c]}}A=B}
 const O=new Float32Array(W*H*3);for(let j=0;j<H;j++){const v=cl((j+.5)*h/H-.5,0,h-1.001),y=v|0,fy=v-y;for(let i=0;i<W;i++){const u=cl((i+.5)*w/W-.5,0,w-1.001),x=u|0,fx=u-x,p=(y*w+x)*3;for(let c=0;c<3;c++)O[(j*W+i)*3+c]=((A[p+c]*(1-fx)+A[p+3+c]*fx)*(1-fy)+(A[p+w*3+c]*(1-fx)+A[p+w*3+3+c]*fx)*fy)*k}}return O};
// frame, sill and bars of a window. hole: left, right, bottom, top of the opening
const windowFrame=([x0,x1,y0,y1],b,asp)=>{const cx=(x0+x1)/2,cy=(y0+y1)/2,W=x1-x0,H=y1-y0,parts=[],box=(x,y,w,h,d,z=0)=>parts.push({k:'box',mat:'matte',hex:'#e9e4d8',fixed:1,size:[w,h,d],at:[x,y,z],turn:[0,0,0],round:b*.18});
 box(x0,cy,b*2,H+b*2,b*3);box(x1,cy,b*2,H+b*2,b*3);box(cx,y1,W+b*2,b*2,b*3);box(cx,y0,W+b*7,b*1.7,b*7,-b*2);const n=asp>1.9?3:2;for(let i=1;i<n;i++)box(x0+W*i/n,cy,b*1.3,H,b*1.6);box(cx,y0+H*.68,W,b*1.1,b*1.4);
 const o=prepObject({parts,lamps:[],main:'matte'});o.pos=[0,0,46];o.yaw=0;o.scale=1;return o};
// rain and snow. With r (a desk) only where the far picture shows, so nothing on the desk gets wet
const weather=(c,S,r0)=>{if(r0){if(!S.sky.some(x=>x=='rain'||x=='snow'))return;const l=newCan(c.width,c.height);weather(l,S);const m=newCan(r0.W,r0.H),x=m.getContext('2d'),I=x.createImageData(r0.W,r0.H);for(let i=0;i<r0.W*r0.H;i++)I.data[i*4+3]=r0.D[i]?0:255;x.putImageData(I,0,0);const y=l.getContext('2d');y.globalCompositeOperation='destination-in';y.imageSmoothingQuality='high';y.drawImage(m,0,0,l.width,l.height);c.getContext('2d').drawImage(l,0,0);return}
 const rain=S.sky.includes('rain')&&!S.sky.includes('far'),snow=S.sky.includes('snow');if(!rain&&!snow)return;const g=c.getContext('2d'),r=rng(S.seed+4),W=c.width,H=c.height,u=H/1080;g.lineCap='round';const hv=rain&&S.sky.includes('heavy');   // heavy rain: more, longer and brighter, behind a veil of water
 if(hv){const v=g.createLinearGradient(0,0,0,H);v.addColorStop(0,'rgba(150,162,176,.10)');v.addColorStop(.55,'rgba(158,170,183,.30)');v.addColorStop(1,'rgba(150,162,174,.20)');g.fillStyle=v;g.fillRect(0,0,W,H)}
 for(let i=0;i<(hv?5200:rain?2600:1500);i++){const d=pw(r(),2.4),x=r()*W*1.1,y=r()*H*1.1;if(rain){const l=(14+70*d)*u*(hv?1.6:1);g.strokeStyle=`rgba(${hv?'218,226,234':'205,215,225'},${(.07+.16*r())*(hv?1.45:1)})`;g.lineWidth=(.7+1.3*d)*u*(hv?1.15:1);g.beginPath();g.moveTo(x,y);g.lineTo(x-l*.16,y+l);g.stroke()}
  else{const R=(.9+6*d*d)*u;g.globalAlpha=.75-.45*d;const q=g.createRadialGradient(x,y,0,x,y,R);q.addColorStop(0,'rgba(255,255,255,.95)');q.addColorStop(.5,'rgba(255,255,255,.7)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(x-R,y-R,2*R,2*R);g.globalAlpha=1}}};
