// Objects and rooms. Units are centimetres. Shapes are distance formulas; soft light is measured at low
// resolution with few rays, then smoothed along surfaces, so there is no grain and little work.
const MATS={ // colour, roughness, mirror strength, metal, texture
 clay:['#3b6ea5',.15,.045,0,'clay'],matte:['#b9b2a6',.75,.03,0,'fine'],plastic:['#2b2d31',.32,.04,0,''],gloss:['#c8342c',.08,.05,0,''],metal:['#c2c5ca',.24,.6,1,'brush'],dark:['#3a3d42',.34,.35,1,''],gold:['#d9a441',.18,.7,1,''],copper:['#c0704a',.22,.65,1,''],
 wood:['#7f5c3c',.42,.04,0,'wood'],paper:['#efe9dc',.9,.02,0,'fine'],leather:['#5a3724',.5,.035,0,'leather'],fabric:['#7b8794',.95,.015,0,'weave'],leaf:['#3f7a35',.45,.035,0,'leaf'],soil:['#2c2019',.97,.01,0,'soil'],stone:['#6a6862',.85,.025,0,'stone'],keys:['#2a2b2e',.5,.04,0,'keys'],rubber:['#1b1b1d',.65,.03,0,''],
 glass:['#c4ddd4',.02,.045,0,'glass'],coffee:['#1d0d06',.06,.035,0,'coffee'],water:['#cfe6ea',.02,.04,0,'glass'],screen:['#3a7bd5',.3,.012,0,'screen'],light:['#ffd9a0',.5,0,0,'light'],wall:['#c9c2b6',.92,.02,0,'wall'],terracotta:['#b5613c',.85,.03,0,'fine']};
const RIGS={ // key direction, size, colour; sky above, sides, below; backdrop
 studio:{k:[-.55,.78,-.5],s:.30,c:[3.3,3.2,3.05],up:[.95,.98,1.05],side:[.42,.45,.5],down:[.30,.29,.28],box:[5.2,5.1,4.9],ex:.46},
 day:{k:[-.7,.62,-.35],s:.10,c:[4.6,4.3,3.8],up:[.9,1.05,1.3],side:[.55,.6,.66],down:[.32,.3,.27],box:[4,4.4,5],ex:.46},
 sunset:{k:[-.86,.30,-.30],s:.09,c:[6,3.0,1.25],up:[.42,.42,.62],side:[.42,.33,.36],down:[.2,.16,.14],box:[4.5,2.6,1.5],ex:.72},
 evening:{k:[-.6,.6,-.5],s:.4,c:[.26,.32,.5],up:[.13,.155,.25],side:[.145,.145,.19],down:[.07,.055,.05],box:[.5,.62,1],ex:1.05},
 night:{k:[-.5,.7,-.45],s:.3,c:[.32,.46,.85],up:[.06,.08,.16],side:[.05,.06,.11],down:[.03,.03,.04],box:[.6,.85,1.6],ex:1.15},
 overcast:{k:[-.3,.9,-.3],s:.6,c:[1.3,1.35,1.42],up:[1.15,1.2,1.28],side:[.7,.73,.78],down:[.35,.35,.35],box:[2,2.1,2.2],ex:.5}};
// ---- outline tables: distance to a closed outline, on a grid
const smoothPts=(P,closed,n)=>{const o=[],N=P.length;for(let i=0;i<(closed?N:N-1);i++){const g=k=>closed?P[(k+N)%N]:P[cl(k,0,N-1)],a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);for(let k=0;k<n;k++){const t=k/n,q=t*t,w=q*t;o.push(b.map((_,m)=>.5*((2*b[m])+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*q+(3*b[m]-a[m]-3*c[m]+d[m])*w)))}}if(!closed)o.push(P[N-1]);return o};
const outline=(P,round,smooth,mirror)=>{if(smooth&&mirror){P=smoothPts(P,false,7)}else if(smooth)P=smoothPts(P,true,7);let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const p of P){x0=mn(x0,p[0]);x1=mx(x1,p[0]);y0=mn(y0,p[1]);y1=mx(y1,p[1])}if(mirror)x0=0;
 const m=mx(x1-x0,y1-y0)*.06+.01;const X0=mirror?0:x0-m,Y0=y0-m,w=x1+m-X0,h=y1+m-Y0,n=cl(Math.round(150*mn(1.6,Math.sqrt(P.length/10))),150,240),s=mx(w,h)/(n-4),nx=Math.ceil(w/s)+2,ny=Math.ceil(h/s)+2;let T=new Float32Array(nx*ny);const N=P.length;
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=X0+i*s,y=Y0+j*s;let d=1e9,sg=1;for(let a=0,b=N-1;a<N;b=a++){const ax=P[a][0],ay=P[a][1],ex=P[b][0]-ax,ey=P[b][1]-ay,wx=x-ax,wy=y-ay,onAxis=mirror&&ax<1e-6&&P[b][0]<1e-6;const t=cl((wx*ex+wy*ey)/(ex*ex+ey*ey||1)),bx=wx-ex*t,by=wy-ey*t;if(!onAxis)d=mn(d,bx*bx+by*by);const c1=y>=ay,c2=y<P[b][1],c3=ex*wy>ey*wx;if((c1&&c2&&c3)||(!c1&&!c2&&!c3))sg=-sg}T[j*nx+i]=sg*Math.sqrt(d)}
 const R=Math.round((round||0)/s),T0=T;for(let it=0;it<(R?2:0);it++)for(const v of[0,1]){const U=new Float32Array(T.length);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let q=0;for(let k=-R;k<=R;k++){const a=v?i:(mirror?ab(i+k):i+k),b=v?j+k:j;q+=T[cl(b,0,ny-1)*nx+cl(a,0,nx-1)]}U[j*nx+i]=q/(2*R+1)}T=U}
 // thin walls keep their thickness: rounding would melt them away
 if(R){let M=T0;for(const v of[0,1]){const U=new Float32Array(M.length);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let q=1e9;for(let k=-2*R;k<=2*R;k++)q=mn(q,M[cl(v?j+k:j,0,ny-1)*nx+cl(v?i:i+k,0,nx-1)]);U[j*nx+i]=q}M=U}for(let i=0;i<T.length;i++)T[i]=mix(T0[i],T[i],ss(1.6,3,-M[i]/(R*s)))}
 return{T,nx,ny,s,X0,Y0,X1:X0+(nx-1.001)*s,Y1:Y0+(ny-1.001)*s,box:[x0,x1,y0,y1]}};
const tab=(o,x,y)=>{const a=x<o.X0?o.X0:x>o.X1?o.X1:x,b=y<o.Y0?o.Y0:y>o.Y1?o.Y1:y,u=(a-o.X0)/o.s,v=(b-o.Y0)/o.s,i=u|0,j=v|0,f=u-i,g=v-j,p=j*o.nx+i,T=o.T;const t=T[p]*(1-f)+T[p+1]*f,q=T[p+o.nx]*(1-f)+T[p+o.nx+1]*f;let d=t+(q-t)*g;if(a!=x||b!=y){const e=Math.hypot(x-a,y-b);d=d>0?Math.sqrt(d*d+e*e):e}return d};
const smin=(a,b,k)=>{const h=mx(k-ab(a-b),0)/k;return mn(a,b)-h*h*k*.25};
const segs=(P,R,sm)=>{const Q=P.map((p,i)=>[p[0],p[1],p[2],p[3]==null?R:p[3]]);const q=sm===0||Q.length<3?Q:smoothPts(Q,false,Q.length>8?5:9);const a=new Float32Array((q.length-1)*8);for(let i=0;i<q.length-1;i++)a.set([...q[i],q[i+1][0]-q[i][0],q[i+1][1]-q[i][1],q[i+1][2]-q[i][2],q[i+1][3]-q[i][3]],i*8);return a};
const tube=(a,x,y,z)=>{let d=1e9;for(let i=0;i<a.length;i+=8){const px=x-a[i],py=y-a[i+1],pz=z-a[i+2],bx=a[i+4],by=a[i+5],bz=a[i+6];const t=cl((px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz||1)),q=px-bx*t,r=py-by*t,s=pz-bz*t,e=Math.sqrt(q*q+r*r+s*s)-a[i+3]-a[i+7]*t;if(e<d)d=e}return d};
const rotM=(rx,ry,rz)=>{const[a,b,c]=[rx,ry,rz].map(v=>(v||0)*Math.PI/180),A=Math.cos(a),B=Math.sin(a),C=Math.cos(b),D=Math.sin(b),E=Math.cos(c),F=Math.sin(c);return[C*E+D*B*F,E*D*B-C*F,A*D,A*F,A*E,-B,C*B*F-D*E,D*F+C*E*B,A*C]};
// ---- turn the parts of every object into one fast function. Only checked numbers reach this text.
let Q,map,MID=0,MT,CL=[];
const num=v=>{v=+v;if(!isFinite(v))throw Error('bad number');return'('+(+v.toFixed(5))+')'};
const partBox=p=>{ // rough size in the object's own space: centre and radius
 let b;if(p.k=='spin'){const o=p.O.box;b=[[-o[1],o[2],-o[1]],[o[1],o[3],o[1]]]}else if(p.k=='slab'){const o=p.O.box;const q=(p.bend||0)*mx(o[2]*o[2],o[3]*o[3]);b=[[o[0],o[2],-p.d/2+mn(0,q)],[o[1],o[3],p.d/2+mx(0,q)]]}else if(p.k=='tube'){const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<p.G.length;i+=8)for(const e of[0,1])for(let k=0;k<3;k++){const v=p.G[i+k]+e*p.G[i+4+k],r=p.G[i+3]+e*p.G[i+7];lo[k]=mn(lo[k],v-r);hi[k]=mx(hi[k],v+r)}b=[lo,hi]}else{const q=p.rough||0;b=[p.size.map(v=>-v/2-q*.6),p.size.map(v=>v/2+q*.6)]}
 const c=[];for(let i=0;i<8;i++){const v=[b[i&1][0],b[i>>1&1][1],b[i>>2&1][2]],M=p.M;c.push([M[0]*v[0]+M[1]*v[1]+M[2]*v[2]+p.at[0],M[3]*v[0]+M[4]*v[1]+M[5]*v[2]+p.at[1],M[6]*v[0]+M[7]*v[1]+M[8]*v[2]+p.at[2]])}return c};
const prepObject=o=>{let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const p of o.parts){p.at=p.at||[0,0,0];p.M=rotM(...(p.turn||[0,0,0]));if(p.k=='spin')p.O=outline(p.pts,p.round,p.smooth,true);if(p.k=='slab')p.O=outline(p.pts,p.round,p.smooth,false);if(p.k=='tube')p.G=segs(p.pts,p.r||1,p.smooth);const c=partBox(p);p.c8=c;p.c=[0,1,2].map(k=>{const v=c.map(q=>q[k]);return(mn(...v)+mx(...v))/2});p.R=mx(...c.map(q=>Math.hypot(q[0]-p.c[0],q[1]-p.c[1],q[2]-p.c[2])));p.lo=[0,1,2].map(k=>mn(...c.map(q=>q[k])));p.hi=[0,1,2].map(k=>mx(...c.map(q=>q[k])));if(!p.cut)for(let k=0;k<3;k++){lo[k]=mn(lo[k],p.lo[k]);hi[k]=mx(hi[k],p.hi[k])}}
 o.lo=lo;o.hi=hi;o.c=lo.map((v,k)=>(v+hi[k])/2);o.R=0;for(const p of o.parts)if(!p.cut)o.R=mx(o.R,mn(Math.hypot(...[0,1,2].map(k=>(hi[k]-lo[k])/2)),Math.hypot(p.c[0]-o.c[0],p.c[1]-o.c[1],p.c[2]-o.c[2])+p.R));return o};
const compile=(objs,off=0)=>{const tabs=[],n=num;let s='let d=1e9,l,e,a,b;MID=-1;\n';
 objs.forEach((o,oi)=>{const y=(o.yaw||0)*Math.PI/180,c=Math.cos(y),q=Math.sin(y),k=o.scale||1,C=o.c;const wc=[o.pos[0]+k*(c*C[0]+q*C[2]),o.pos[1]+k*C[1],o.pos[2]+k*(-q*C[0]+c*C[2])];o.wc=wc;o.wR=o.R*k;
  s+=`{const bx=x-${n(wc[0])},by=y-${n(wc[1])},bz=z-${n(wc[2])},B=Math.sqrt(bx*bx+by*by+bz*bz)-${n(o.wR)};if(B<d){if(B>${n(o.wR*.35)}){d=B;MID=-1}else{const tx=(x-${n(o.pos[0])})/${n(k)},Y=(y-${n(o.pos[1])})/${n(k)},tz=(z-${n(o.pos[2])})/${n(k)},X=tx*${n(c)}-tz*${n(q)},Z=tx*${n(q)}+tz*${n(c)};l=1e9;let m=0;\n`;
  for(const p of o.parts){const M=p.M,rot=p.turn&&p.turn.some(v=>v),A=p.at;s+=`{const ux=X-${n(p.c[0])},uy=Y-${n(p.c[1])},uz=Z-${n(p.c[2])};e=Math.sqrt(ux*ux+uy*uy+uz*uz)-${n(p.R)};if(${p.cut?`-e>l-${n(.0)}||e<.5*l+1`:`e<l+${n(p.join||0)}`}){const ax=X-${n(A[0])},ay=Y-${n(A[1])},az=Z-${n(A[2])},px=${rot?`${n(M[0])}*ax+${n(M[3])}*ay+${n(M[6])}*az`:'ax'},py=${rot?`${n(M[1])}*ax+${n(M[4])}*ay+${n(M[7])}*az`:'ay'},pz=${rot?`${n(M[2])}*ax+${n(M[5])}*ay+${n(M[8])}*az`:'az'};\n`;
   if(p.k=='spin'){tabs.push(p.O);s+=`e=tab(TB[${tabs.length-1}],Math.sqrt(px*px+pz*pz),py);`}
   else if(p.k=='slab'){tabs.push(p.O);const r=p.edge==null?mn(.12*p.d,.3):p.edge;s+=`a=tab(TB[${tabs.length-1}],px,py)+${n(r)};b=Math.abs(pz${p.bend?`-${n(p.bend)}*py*py`:''})-${n(p.d/2-r)};e=(Math.min(Math.max(a,b),0)+Math.sqrt(Math.max(a,0)**2+Math.max(b,0)**2)-${n(r)})*${p.bend?.72:1};`}
   else if(p.k=='tube'){tabs.push(p.G);s+=`e=tube(TB[${tabs.length-1}],px,py,pz);`}
   else if(p.k=='box'){const r=mn(p.round==null?.04*mn(...p.size):p.round,.499*mn(...p.size));s+=`{const i=Math.abs(px)-${n(p.size[0]/2-r)},j=Math.abs(py)-${n(p.size[1]/2-r)},k=Math.abs(pz)-${n(p.size[2]/2-r)},I=Math.max(i,0),J=Math.max(j,0),K=Math.max(k,0);e=Math.min(Math.max(i,j,k),0)+Math.sqrt(I*I+J*J+K*K)-${n(r)}}`}
   else if(p.k=='ball'){const r=p.size.map(v=>v/2);s+=r[0]==r[1]&&r[1]==r[2]?`e=Math.sqrt(px*px+py*py+pz*pz)-${n(r[0])};`:`{const i=px/${n(r[0])},j=py/${n(r[1])},k=pz/${n(r[2])},f=Math.sqrt(i*i+j*j+k*k),g=Math.sqrt((i/${n(r[0])})**2+(j/${n(r[1])})**2+(k/${n(r[2])})**2);e=f<1e-4?-${n(mn(...r))}:f*(f-1)/g}`}
   if(p.rough)s+=`if(e<${n(p.rough*2)}&&e>${n(-p.rough*2)})e=(e+${n(p.rough)}*(fbm3(px*${n(p.grain||.12)}+9,py*${n(p.grain||.12)}+4,pz*${n(p.grain||.12)}+7,5)-.45)*2)*.62;else e*=.62;`;
   s+=p.cut?`if(-e>l)l=-e;`:p.join?`if(e<l)m=${p.mi};l=smin(l,e,${n(p.join)});`:`if(e<l){l=e;m=${p.mi}}`;s+=`}}\n`}
  s+=`l*=${n(k)};if(l<d){d=l;MID=m;OID=${oi+off}}}}}\n`});
 s+='return d';return new Function('tab','tube','smin','TB','fbm3','let MID=0,OID=0;const f=(x,y,z)=>{'+s+'};return{f,m:()=>MID,o:()=>OID}')(tab,tube,smin,tabs,fbm3)};
let mp,mpW,E,far=600;
const solidInit=s=>{Q=s;seedNoise(s.seed||1);E=Object.assign({},s.rig);E.k=nrm(E.k);MT=s.mats;mp=compile(s.objs);mpW=s.hole&&s.ghost?compile(s.objs.slice(-1),s.objs.length-1):null;far=s.far||900};
// nearest hit of objects, floor (y=0) and wall (z=Q.wall). id: -1 none, -2 floor, -3 wall, else object
const mpA=()=>mp;           // Q.hole: an opening in the wall, its frame is the last object
let hT=0,hI=-1,hM=0,PASS=false;          // PASS: the camera looks through the objects, their shadows and reflections stay
const cast=(ox,oy,oz,dx,dy,dz,t0,tm,eps)=>{let lim=tm,id=-1;if(Q.floor&&dy<-1e-5){const t=-oy/dy;if(t>1e-4&&t<lim){const X=ox+dx*t,Z=oz+dz*t;if(!Q.floorBox||(X>Q.floorBox[0]&&X<Q.floorBox[1]&&Z>Q.floorBox[2]&&Z<Q.floorBox[3])){lim=t;id=-2}}}if(Q.wall!=null&&dz>1e-5){const t=(Q.wall-oz)/dz;if(t>1e-4&&t<lim){const o=Q.hole,X=ox+dx*t,Y=oy+dy*t;if(!(o&&X>o[0]&&X<o[1]&&Y>o[2]&&Y<o[3])){lim=t;id=-3}}}
 let t=t0;const mp=PASS&&mpW||mpA(),f=mp.f;for(let i=0;i<110&&t<lim&&(!PASS||mpW);i++){const d=f(ox+dx*t,oy+dy*t,oz+dz*t);if(d<eps*(1+t*.01)&&mp.m()>=0){hT=t;hI=mp.o();hM=mp.m();return true}t+=mx(d*.93,eps)}hT=lim;hI=id;return id!=-1};
let nx=0,ny=0,nz=0;const normal=(x,y,z,e)=>{const f=mp.f,a=f(x+e,y-e,z-e),b=f(x-e,y-e,z+e),c=f(x-e,y+e,z-e),d=f(x+e,y+e,z+e);nx=a-b-c+d;ny=-a-b+c+d;nz=-a+b-c+d;const l=1/(Math.sqrt(nx*nx+ny*ny+nz*nz)||1);nx*=l;ny*=l;nz*=l};
// light from far away in direction d; r blurs the bright window for rough surfaces
const envL=(x,y,z,o,r,key)=>{const u=y>0?pw(y,.7):0,w=y<0?mn(1,-y*2.5):0;for(let k=0;k<3;k++)o[k]=mix(mix(E.side[k],E.up[k],u),E.down[k],w);
 if(key){const c=x*E.k[0]+y*E.k[1]+z*E.k[2];if(c>0){const ux=x/c-E.k[0],uy=y/c-E.k[1],uz=z/c-E.k[2];const rx=-E.k[2],rz=E.k[0],q=1/Math.hypot(rx,rz),a=(ux*rx+uz*rz)*q,b=Math.sqrt(mx(0,ux*ux+uy*uy+uz*uz-a*a)),s=E.s*1.15+.1,g=.03+r*1.1;const m=(1-ss(s-g*.5,s+g,ab(a)))*(1-ss(s*1.25-g*.5,s*1.25+g,b))/(1+r*r*9);for(let k=0;k<3;k++)o[k]+=E.box[k]*m}
  const c2=x*.93+y*.2+z*-.1;const m2=ss(.86-r*.5,.95,c2)*.35;for(let k=0;k<3;k++)o[k]+=E.box[k]*m2*.6}};
// surface colour at p (object space is good enough for pattern)
const wood=(x,y,z,s,o,c)=>{const X=x*.012*s,Y=(z+y*.8)*.11*s;const w=fbm(X*1.7,Y*.8,4),ring=.5+.5*Math.sin((Y*2.3+w*7.5)*2.4),fi=noise(x*.09*s,(z+y)*3.1*s),po=ss(.66,.84,noise(x*.22*s,(z+y)*4.4*s));const k=.62+.42*ring*.8+.26*(fi-.5)-po*.24;o[0]=c[0]*k;o[1]=c[1]*k*(.97+.03*ring);o[2]=c[2]*k*(.93+.07*ring);return .06*(fi-.5)};
const albedo=(M,x,y,z,ob,o)=>{const c=M.c;let r=M.r,k=1;switch(M.t){
 case'clay':{const g=fbm3(x*.45,y*.6,z*.45,3);let sp=0;{const i=Math.floor(x*2.6),j=Math.floor(y*2.6),l=Math.floor(z*2.6),h=hash2(i+l*37,j+l*91);if(h>.55){const a=hash2(i+l*13+5,j+7),b=hash2(j+l*29+3,i+11),c=hash2(l+17,i*3+j),R=.05+.2*pw((h-.55)/.45,3),q=Math.hypot(x*2.6-i-.25-.5*a,y*2.6-j-.25-.5*b,z*2.6-l-.25-.5*c);sp=1-ss(R*.5,R,q)}}k=.86+.34*g-.42*sp;r+=.05*g;break}
 case'fine':k=.93+.14*fbm3(x*2.2,y*2.2,z*2.2,2);break;
 case'brush':{const g=noise(y*14+x*.3,z*.3+x*.2);k=.96+.08*g;r+=.06*(g-.5);break}
 case'wood':r+=wood(x,y,z,1,o,c);return r;
 case'leather':{const g=noise3(x*3,y*3,z*3);k=.82+.3*g;r+=.12*(g-.5);break}
 case'weave':k=.8+.2*Math.sin(x*9)*Math.sin(y*9+z*9)+.18*noise3(x*2,y*2,z*2);break;
 case'leaf':{const g=fbm3(x*.8,y*.8,z*.8,2);k=.72+.6*g;o[0]=c[0]*k*(1+.25*g);o[1]=c[1]*k;o[2]=c[2]*k*.85;return r}
 case'keys':{const a=x/1.75,b=z/1.75,i=Math.floor(b),u=a+(i&1)*.35,f=ab(u-Math.floor(u)-.5),g=ab(b-i-.5);k=mx(f,g)>.42?.25:1;break}
 case'soil':k=.45+1.2*noise3(x*3.1,y*3.1,z*3.1);break;
 case'stone':k=.62+.62*fbm3(x*.35,y*.35,z*.35,5);break;
 case'wall':k=.95+.07*fbm(x*.05,y*.05+z*.05,4)+.03*(noise(x*1.4,y*1.4)-.5);break}
 o[0]=c[0]*k;o[1]=c[1]*k;o[2]=c[2]*k;return r};
const GA=2.399963;
// cheap colour of a second surface, for bounce light and mirrors
const tmp=[0,0,0],alb2=[0,0,0];
const second=(px,py,pz,dx,dy,dz,o,sh)=>{const t=hT,x=px+dx*t,y=py+dy*t,z=pz+dz*t;let M;if(hI==-2){nx=0;ny=1;nz=0;M=Q.floorM}else if(hI==-3){nx=0;ny=0;nz=-1;M=Q.wallM}else{M=MT[hM];normal(x,y,z,.03);}
 if(M.e){const g=M.t=='screen'?1.1:4;for(let k=0;k<3;k++)o[k]=M.c[k]*M.e*g*.5;return}
 const ax=nx,ay=ny,az=nz;if(sh)albedo(M,x,y,z,hI,alb2);else{alb2[0]=M.c[0];alb2[1]=M.c[1];alb2[2]=M.c[2]}
 let kl=mx(0,ax*E.k[0]+ay*E.k[1]+az*E.k[2]);if(kl>0&&sh&&cast(x+ax*.1,y+ay*.1,z+az*.1,E.k[0],E.k[1],E.k[2],.05,far,.02))kl=0;else if(!sh)kl*=.6;
 const am=.5+.5*ay;for(let k=0;k<3;k++){let e=kl*E.c[k]+mix(E.side[k],E.up[k],am)*.62;for(const l of Q.lamps){const X=l.p[0]-x,Y=l.p[1]-y,Z=l.p[2]-z,q=X*X+Y*Y+Z*Z;e+=mx(0,(X*ax+Y*ay+Z*az)/Math.sqrt(q))*l.c[k]/(q+30)*(l.dn?ss(-.1,.5,Y/Math.sqrt(q)):1)}o[k]=alb2[k]*e}};
// light arriving at a point. returns also how much an empty scene would get (for see-through shadows)
const light=(x,y,z,ax,ay,az,sd,NR,NK,o)=>{let r=0,g=0,b=0,opn=0,got=0;const e=[0,0,0];
 const ux=ab(ay)<.9?0:1,uy=ab(ay)<.9?1:0;let tx=uy*az,ty=-ux*az,tz=ux*ay-uy*ax;{const l=1/Math.hypot(tx,ty,tz);tx*=l;ty*=l;tz*=l}const bx=ay*tz-az*ty,by=az*tx-ax*tz,bz=ax*ty-ay*tx;
 for(let i=0;i<NR;i++){const u=(i+.5)/NR,q=Math.sqrt(u),a=i*GA+sd*TAU,c=Math.sqrt(1-u),p=q*Math.cos(a),s=q*Math.sin(a),dx=tx*p+bx*s+ax*c,dy=ty*p+by*s+ay*c,dz=tz*p+bz*s+az*c;envL(dx,dy,dz,e,0,0);const lum=e[0]+e[1]+e[2];opn+=lum/NR;if(cast(x,y,z,dx,dy,dz,.06,far,.03)){second(x,y,z,dx,dy,dz,e,0)}r+=e[0]/NR;g+=e[1]/NR;b+=e[2]/NR}
 const K=E.k,kx=-K[2],kz=K[0],kl=1/Math.hypot(kx,kz),ex=kx*kl,ez=kz*kl,fx=-K[1]*ez,fy=K[0]*ez-K[2]*ex,fz=K[1]*ex;
 for(let i=0;i<NK;i++){const q=E.s*Math.sqrt((i+.5)/NK),a=i*GA+sd*TAU*1.7,p=q*Math.cos(a),s=q*Math.sin(a);let dx=K[0]+ex*p+fx*s,dy=K[1]+fy*s,dz=K[2]+ez*p+fz*s;const l=1/Math.hypot(dx,dy,dz);dx*=l;dy*=l;dz*=l;const nl=ax*dx+ay*dy+az*dz;if(nl<=0)continue;let w=nl/NK;if(E.win){const t=(E.win.x-x)/dx;const Y=y+dy*t-E.win.y,Z=z+dz*t-E.win.z,a=ab(Z),b=ab(Y);w*=t>0?(1-ss(E.win.w-2,E.win.w+2,a))*(1-ss(E.win.h-2,E.win.h+2,b))*ss(1.5,4,a)*ss(1.5,4,ab(Y-E.win.h*.2)):0;if(w<=1e-4)continue}opn+=w*(E.c[0]+E.c[1]+E.c[2]);if(cast(x,y,z,dx,dy,dz,.05,far,.02)&&!(hI>=0&&MT[hM].t=='glass'))continue;r+=w*E.c[0];g+=w*E.c[1];b+=w*E.c[2]}
 for(const l of Q.lamps)for(let i=0;i<4;i++){const a=(i+sd)*TAU/4,X=l.p[0]+l.r*Math.cos(a)-x,Y=l.p[1]+l.r*.5*(i%2-.5)-y,Z=l.p[2]+l.r*Math.sin(a)-z,D=Math.sqrt(X*X+Y*Y+Z*Z),nl=(X*ax+Y*ay+Z*az)/D;if(nl<=0)continue;const cone=l.dn?ss(.08,.9,Y/D):1;if(cone<=0)continue;if(cast(x,y,z,X/D,Y/D,Z/D,.05,mx(.1,D-l.r-1.2),.02)&&hI>=0&&!MT[hM].e)continue;const w=nl*cone/(D*D+30)/4;r+=w*l.c[0];g+=w*l.c[1];b+=w*l.c[2]}
 o[0]=r;o[1]=g;o[2]=b;return cl((r+g+b)/mx(opn,1e-4))};
// one tile
const solidTile=(X0,Y0,X1,Y1)=>{const{W,H,cam,gi}=Q,w=X1-X0,h=Y1-Y0,N=w*h,A=new Uint8Array(N*3),SP=new Float32Array(N*3),NO=new Int8Array(N*3),D=new Float32Array(N),I=new Uint8Array(N),o=[0,0,0],e=[0,0,0];
 const gw=Math.ceil(w/gi),gh=Math.ceil(h/gi),LI=new Float32Array(gw*gh*4);const ox=cam.o[0],oy=cam.o[1],oz=cam.o[2];
 const ray=(i,j)=>{const u=(i+.5-W/2)/cam.f+cam.sx,v=(H/2-j-.5)/cam.f+cam.sy;const x=cam.z[0]+cam.x[0]*u+cam.y[0]*v,y=cam.z[1]+cam.x[1]*u+cam.y[1]*v,z=cam.z[2]+cam.x[2]*u+cam.y[2]*v,l=1/Math.sqrt(x*x+y*y+z*z);RX=x*l;RY=y*l;RZ=z*l};let RX=0,RY=0,RZ=0;
 const B=8;for(let bj=0;bj<h;bj+=B)for(let bi=0;bi<w;bi+=B){ray(X0+bi+B/2-.5,Y0+bj+B/2-.5);let t0=Q.near;{const cr=B*.75/cam.f;for(let i=0;i<40;i++){const d=mp.f(ox+RX*t0,oy+RY*t0,oz+RZ*t0);if(d<cr*t0*1.6||t0>far)break;t0+=(d-cr*t0)*.9}}
  for(let j=bj;j<mn(h,bj+B);j++)for(let i=bi;i<mn(w,bi+B);i++){const p=j*w+i;ray(X0+i,Y0+j);let dx=RX,dy=RY,dz=RZ,T0=1,T1=1,T2=1,t=t0,s0=0,s1=0,s2=0;
   for(let layer=0;layer<5;layer++){PASS=!!Q.ghost;const ok=t0>far?(cast(ox,oy,oz,dx,dy,dz,far*2,far*4,.004)):cast(ox,oy,oz,dx,dy,dz,t,far*4,.004);PASS=false;if(!ok){D[p]=0;I[p]=0;A[p*3]=T0*255;A[p*3+1]=T1*255;A[p*3+2]=T2*255;break}
    const ht=hT,id=hI,x=ox+dx*ht,y=oy+dy*ht,z=oz+dz*ht;let M;if(id==-2){nx=0;ny=1;nz=0;M=Q.floorM}else if(id==-3){nx=0;ny=0;nz=-1;M=Q.wallM}else{M=MT[hM];normal(x,y,z,mx(.004,ht*.35/cam.f,M.n||0))}
    const Nx=nx,Ny=ny,Nz=nz,c=mx(0,-(dx*Nx+dy*Ny+dz*Nz));
    if(M.t=='glass'){const F=.04+.96*pw(1-c,5),k=2*(dx*Nx+dy*Ny+dz*Nz),rx=dx-k*Nx,ry=dy-k*Ny,rz=dz-k*Nz;envL(rx,ry,rz,e,.01,1);if(layer<2&&ab(ry)<.8){const q=Math.atan2(rx,-rz),st=(1-ss(.10,.13,ab(q+1.15)))*1.1+(1-ss(.05,.08,ab(q-1.5)))*.6,b=(E.up[0]+E.up[1]+E.up[2])*st*1.6;s0+=T0*F*8*b*.12;s1+=T1*F*8*b*.12;s2+=T2*F*8*b*.12}s0+=T0*F*e[0];s1+=T1*F*e[1];s2+=T2*F*e[2];const th=mx(.12,1-F-.8*pw(1-c,1.7));T0*=th*mix(1,M.c[0],.62);T1*=th*mix(1,M.c[1],.62);T2*=th*mix(1,M.c[2],.62);t=ht+.05;for(let q=0;q<60;q++){const d=mp.f(ox+dx*t,oy+dy*t,oz+dz*t);if(d>.012||(mp.m()>=0&&MT[mp.m()].t!='glass'))break;t+=mx(.02,-d*.9)}if(layer<4)continue}
    let ro;if(M.e){o[0]=o[1]=o[2]=0;let g=1;if(M.t=='screen'){const u=Q.objs[id];const X=x-u.wc[0],Y=y-u.wc[1];const wv=fbm(X*.09+3,Y*.12+1,3),b2=ss(.35,.75,wv+.02*Y);g=.35+1.1*b2;e[0]=mix(M.c[0],M.c[2]*.8,b2*.5)*g;e[1]=mix(M.c[1],M.c[1]*1.5,b2)*g;e[2]=M.c[2]*(.8+.5*b2)*g}else{for(let k=0;k<3;k++)e[k]=M.c[k]*3.2*(.55+.45*c)}s0+=T0*e[0]*M.e;s1+=T1*e[1]*M.e;s2+=T2*e[2]*M.e;ro=M.r}
    else if(Q.cut&&id<0){A[p*3]=T0*255;A[p*3+1]=T1*255;A[p*3+2]=T2*255;NO[p*3+1]=127;D[p]=ht;I[p]=1;break}else{const ob=id>=0?Q.objs[id]:null;if(ob){const X=(x-ob.pos[0])/ob.scale,Z=(z-ob.pos[2])/ob.scale,a=ob.yaw*Math.PI/180,q=Math.cos(a),r=Math.sin(a);ro=albedo(M,X*q-Z*r,(y-ob.pos[1])/ob.scale,X*r+Z*q,id,o)}else ro=albedo(M,x,y,z,id,o)}
    // mirror part
    const F0=M.f,F=F0+(mx(1-ro,F0)-F0)*pw(1-c,5)*(ro>.7?.25:1);if(!(Q.cut&&id<0)){const k=2*(dx*Nx+dy*Ny+dz*Nz);let rx=dx-k*Nx,ry=dy-k*Ny,rz=dz-k*Nz;let hit=false;if(ro<.55&&(F>.02))hit=cast(x+Nx*.05,y+Ny*.05,z+Nz*.05,rx,ry,rz,.05,far,.03);if(hit&&hI>=0&&MT[hM].t=='glass')hit=false;let op=-1;if(Q.hole&&id==-2&&ro>.12&&rz>1e-5){/* the window in the shine of the table has soft edges */const q=(Q.wall-z)/rz,o=Q.hole;if(!hit||hT>q*.85){const X=x+rx*q,Y=y+ry*q,g=ro*q*.5;op=ss(o[0]-g,o[0]+g,X)*(1-ss(o[1]-g,o[1]+g,X))*ss(o[2]-g,o[2]+g,Y)*(1-ss(o[3]-g,o[3]+g,Y));if(!hit){hit=true;hT=q;hI=-3}}}if(hit){const hh=hT;second(x,y,z,rx,ry,rz,e,1);if(ro>.12){const q=cl((ro-.12)*hh*.12);envL(rx,ry,rz,tmp,ro,0);for(let k=0;k<3;k++)e[k]=mix(e[k],tmp[k]*.7,q)}if(op>=0){envL(rx,ry,rz,tmp,ro,1);for(let k=0;k<3;k++)e[k]=mix(e[k],tmp[k],op)}}else envL(rx,ry,rz,e,ro,1);
     for(const l of Q.lamps){const X=l.p[0]-x,Y=l.p[1]-y,Z=l.p[2]-z,q=1/Math.sqrt(X*X+Y*Y+Z*Z),cc=(X*rx+Y*ry+Z*rz)*q;if(cc>0&&!(l.dn&&Y*q<.15)){const m=pw(cc,mx(3,2/(ro*ro+.002)))*q*q*(.35/(ro+.05));for(let k=0;k<3;k++)e[k]+=l.c[k]*m}}
     const m=M.m;s0+=T0*F*(m?o[0]*1.35:1)*e[0];s1+=T1*F*(m?o[1]*1.35:1)*e[1];s2+=T2*F*(m?o[2]*1.35:1)*e[2]}
    const dk=M.m?.32:1;A[p*3]=Math.sqrt(cl(o[0]*T0*dk))*255+.5;A[p*3+1]=Math.sqrt(cl(o[1]*T1*dk))*255+.5;A[p*3+2]=Math.sqrt(cl(o[2]*T2*dk))*255+.5;NO[p*3]=Nx*127;NO[p*3+1]=Ny*127;NO[p*3+2]=Nz*127;D[p]=ht;I[p]=id==-2?1:id==-3?2:3+id;break}
   SP[p*3]=s0;SP[p*3+1]=s1;SP[p*3+2]=s2}}
 for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const a=mn(w-1,i*gi+(gi>>1)),b=mn(h-1,j*gi+(gi>>1)),p=b*w+a;if(!D[p])continue;ray(X0+a,Y0+b);const t=D[p]-.02,ax=NO[p*3]/127,ay=NO[p*3+1]/127,az=NO[p*3+2]/127;const gx=(X0/gi|0)+i,gy=(Y0/gi|0)+j,sd=(52.9829189*((.06711056*gx+.00583715*gy)%1))%1;const of=.06+D[p]*.0004;const v=light(ox+RX*t+ax*of,oy+RY*t+ay*of,oz+RZ*t+az*of,ax,ay,az,sd,Q.nr,Q.nk,o),q=(j*gw+i)*4;LI[q]=o[0];LI[q+1]=o[1];LI[q+2]=o[2];LI[q+3]=v}
 return{X0,Y0,w,h,gw,gh,A,SP,NO,D,I,LI}};
// ---- page side
const solidSrc='onmessage=e=>{const d=e.data;if(d.init){solidInit(d.init);return}const r=solidTile(...d.t);postMessage(r,[r.A.buffer,r.SP.buffer,r.NO.buffer,r.D.buffer,r.I.buffer,r.LI.buffer])};';
const material=(name,hex)=>{const m=MATS[name]||MATS.matte,c=lin(hex||m[0]).map(v=>hex?v*.74:v);return{c,r:m[1],f:m[2],m:m[3],t:m[4],e:name=='light'||name=='screen'?1:0}};
const camera=(o)=>{const z=nrm([0,1,2].map(k=>o.look[k]-o.eye[k])),x=nrm([z[2],0,-z[0]]),y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];return{o:o.eye,x,y,z,f:o.f,sx:0,sy:0}};
// o: {w,h,ss,objs:[{parts,pos,yaw,scale,color}],rig,cam:{eye,look,lens},floor,wall,cut,lamps,backdrop}
const drawSolid=async(o,src,K,log)=>{const q=o.ss||1,W=Math.round(o.w*q),H=Math.round(o.h*q),rig=typeof o.rig=='string'?RIGS[o.rig]:o.rig,mats=[];
 for(const b of o.objs){for(const p of b.parts){if(p.cut&&!p.mat)continue;mats.push(material(p.mat,p.hex||(p.mat==b.main||!p.fixed&&p.mat==b.main?b.color:null)));p.mi=mats.length-1}prepObject(b);for(const p of b.parts)if(p.mi!=null&&p.O)mats[p.mi].n=p.O.s*.6*(b.scale||1)}
 for(const b of o.objs){b.yaw=b.yaw||0;b.scale=b.scale||1}const cam=camera({eye:o.cam.eye,look:o.cam.look,f:o.cam.f?o.cam.f*q:(o.cam.lens||2.2)*mn(W,H)});cam.sy=o.cam.sy||0;const gi=mx(2,Math.round((o.gi||2)*q)),t0=performance.now();
 const Sx={W,H,cam,gi,nr:o.rays||14,nk:o.keyRays||6,rig,mats,seed:o.seed||1,objs:o.objs,floor:!!o.floor,floorBox:o.floorBox,floorM:o.floor&&material(...o.floor),wall:o.wall?o.wall.z:null,wallM:o.wall&&material(...o.wall.m),hole:o.hole||null,lamps:o.lamps||[],cut:!!o.cut,ghost:!!o.ghost,near:1,far:o.far||900};
 const A=new Uint8Array(W*H*3),SP=new Float32Array(W*H*3),NO=new Int8Array(W*H*3),D=new Float32Array(W*H),I=new Uint8Array(W*H),gw=Math.ceil(W/gi),gh=Math.ceil(H/gi);let LI=new Float32Array(gw*gh*4);const TS=Math.ceil(64/gi)*gi,jobs=[];for(let y=0;y<H;y+=TS)for(let x=0;x<W;x+=TS)jobs.push({t:[x,y,mn(W,x+TS),mn(H,y+TS)]});
 await runPool(src+solidSrc,{init:Sx},jobs,K,r=>{for(let j=0;j<r.h;j++){const p=(r.Y0+j)*W+r.X0,a=j*r.w,b=a+r.w;A.set(r.A.subarray(a*3,b*3),p*3);SP.set(r.SP.subarray(a*3,b*3),p*3);NO.set(r.NO.subarray(a*3,b*3),p*3);D.set(r.D.subarray(a,b),p);I.set(r.I.subarray(a,b),p)}for(let j=0;j<r.gh;j++)LI.set(r.LI.subarray(j*r.gw*4,(j+1)*r.gw*4),((r.Y0/gi+j)*gw+r.X0/gi)*4)});
 const t1=performance.now();
 // smooth the light along surfaces
 const gn=new Float32Array(gw*gh*3),gd=new Float32Array(gw*gh),gI=new Uint8Array(gw*gh);for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const p=mn(H-1,j*gi+(gi>>1))*W+mn(W-1,i*gi+(gi>>1)),g=j*gw+i;gd[g]=D[p];gI[g]=I[p];for(let k=0;k<3;k++)gn[g*3+k]=NO[p*3+k]/127}
 for(const st of[1,2,4]){const U=new Float32Array(LI.length);for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const g=j*gw+i;if(!gd[g])continue;let s0=0,s1=0,s2=0,s3=0,ws=0;const dz=gd[g]*.012*st+.02;for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++){const x=i+a*st,y=j+b*st;if(x<0||y<0||x>=gw||y>=gh)continue;const h=y*gw+x;if(gI[h]!=gI[g])continue;const nd=gn[g*3]*gn[h*3]+gn[g*3+1]*gn[h*3+1]+gn[g*3+2]*gn[h*3+2];if(nd<.8)continue;const w=pw(nd,24)*Math.exp(-ab(gd[g]-gd[h])/dz*(gI[g]<3?.25:1))*(a*a+b*b>4?.35:a||b?.7:1);const q=h*4;s0+=LI[q]*w;s1+=LI[q+1]*w;s2+=LI[q+2]*w;s3+=LI[q+3]*w;ws+=w}const q=g*4;U[q]=s0/ws;U[q+1]=s1/ws;U[q+2]=s2/ws;U[q+3]=s3/ws}LI=U}
 // put it together
 const cv=newCan(W,H),G=cv.getContext('2d'),im=G.createImageData(W,H),P=im.data,ex=rig.ex*(o.bright||1),C=o.cut?null:new Float32Array(W*H*3),r=rng(9);
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){const p=j*W+i;const d=D[p];if(!d){if(!o.cut&&o.backdrop){for(let k=0;k<3;k++)C[p*3+k]=o.backdrop[p*3+k]*(A[p*3]/255)+SP[p*3+k]}else if(o.cut&&A[p*3]<250){const a=1-A[p*3+1]/255;P[p*4+3]=mx(a*215,mn(255,(SP[p*3]+SP[p*3+1]+SP[p*3+2])*110));for(let k=0;k<3;k++)P[p*4+k]=tone((SP[p*3+k]+.15)*ex)}continue}
  const u=(i-(gi>>1))/gi,v=(j-(gi>>1))/gi,a=Math.floor(u),b=Math.floor(v),fu=u-a,fv=v-b;let l0=0,l1=0,l2=0,l3=0,ws=0;for(let t=0;t<2;t++)for(let s=0;s<2;s++){const x=cl(a+s,0,gw-1),y=cl(b+t,0,gh-1),h=y*gw+x;let w=(s?fu:1-fu)*(t?fv:1-fv)+.01;if(!gd[h])continue;const nd=(gn[h*3]*NO[p*3]+gn[h*3+1]*NO[p*3+1]+gn[h*3+2]*NO[p*3+2])/127;w*=(gI[h]==I[p]?1:.003)*(nd>0?pw(nd,8)+.001:.001)*(1/(1+pw((gd[h]-d)/(d*.01+.05),2)*(I[p]<3?.05:1)));l0+=LI[h*4]*w;l1+=LI[h*4+1]*w;l2+=LI[h*4+2]*w;l3+=LI[h*4+3]*w;ws+=w}
  if(!ws){ws=1;l0=l1=l2=.4;l3=1}l0/=ws;l1/=ws;l2/=ws;l3/=ws;
  if(o.cut&&I[p]<3){const eg=mn(i,W-1-i,j,H-1-j)/mn(W,H),a=o.shadow===false?0:cl(1-l3/.985)*.72*ss(.0,.10,eg),tr=A[p*3+1]/255,sp=SP[p*3]+SP[p*3+1]+SP[p*3+2],al=1-(1-a)*(1-mn(.96,(1-tr)*.85+sp*.33));P[p*4+3]=al*255+r()-.5;const gl=tr<.97||sp>.01;for(let k=0;k<3;k++)P[p*4+k]=gl?tone((SP[p*3+k]/mx(.12,al)+.10*A[p*3+k]/255)*ex):0;continue}
  let c0=pw(A[p*3]/255,2)*l0+SP[p*3],c1=pw(A[p*3+1]/255,2)*l1+SP[p*3+1],c2=pw(A[p*3+2]/255,2)*l2+SP[p*3+2];if(o.cut){const Y=.13*(c0*.25+c1*.65+c2*.1);c0=c0*.87+Y;c1=c1*.87+Y;c2=c2*.87+Y}
  if(o.cut){const dt=r()-.5;P[p*4]=tone(c0*ex)+dt+.5;P[p*4+1]=tone(c1*ex)+dt+.5;P[p*4+2]=tone(c2*ex)+dt+.5;P[p*4+3]=255}else{C[p*3]=c0;C[p*3+1]=c1;C[p*3+2]=c2}}
 let out;if(o.cut){G.putImageData(im,0,0);out=newCan(o.w,o.h);const x=out.getContext('2d');x.imageSmoothingQuality='high';if(q>2){const m=newCan(W/2,H/2),y=m.getContext('2d');y.drawImage(cv,0,0,W/2,H/2);x.drawImage(m,0,0,o.w,o.h)}else x.drawImage(cv,0,0,o.w,o.h)}else out=finish(C,W,H,o,rig);
 log&&log({trace:Math.round(t1-t0),post:Math.round(performance.now()-t1)});return{canvas:out,D,I,W,H}};
