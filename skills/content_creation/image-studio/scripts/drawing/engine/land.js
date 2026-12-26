// Landscapes. Units are metres. Camera looks level, so each screen column can be walked front to back once.
// S = {W,H,f,hy,h, light, terrain:{...}, water, seed}
const LIGHTS={
 day:{el:38,sun:[6.2,5.6,4.7],amb:[.62,.82,1.15],zen:[.09,.24,.62],hor:[.55,.72,.92],glow:[.5,.45,.35],cl:[1.5,1.48,1.45],cs:[.55,.62,.74],fog:[.52,.68,.9],fogs:[.95,.9,.82],ex:.62},
 sunset:{el:7,sun:[7.5,3.5,1.35],amb:[.42,.42,.62],zen:[.10,.17,.40],hor:[.98,.56,.30],glow:[1.5,.62,.2],cl:[1.7,.78,.42],cs:[.34,.27,.38],fog:[.42,.36,.50],fogs:[1.2,.72,.46],ex:.58},
 dawn:{el:9,sun:[7.6,5,3],amb:[.62,.68,.9],zen:[.17,.34,.66],hor:[1.02,.78,.58],glow:[1.1,.66,.34],cl:[1.6,1.12,.88],cs:[.56,.54,.66],fog:[.62,.68,.84],fogs:[1.3,.96,.68],ex:.68},
 overcast:{el:50,sun:[1,1.02,1.05],amb:[1.15,1.25,1.4],zen:[.42,.48,.56],hor:[.74,.78,.82],glow:[.1,.1,.1],cl:[.95,.97,1],cs:[.42,.46,.52],fog:[.66,.71,.77],fogs:[.74,.77,.8],ex:.62},
 storm:{el:35,sun:[.8,.85,.95],amb:[.42,.5,.62],zen:[.13,.155,.19],hor:[.42,.47,.5],glow:[.05,.05,.05],cl:[.21,.235,.26],cs:[.045,.055,.072],fog:[.3,.35,.4],fogs:[.4,.44,.46],ex:.7},
 night:{el:14,sun:[.34,.46,.75],amb:[.05,.075,.15],zen:[.004,.008,.024],hor:[.028,.05,.105],glow:[.06,.08,.13],cl:[.12,.15,.24],cs:[.012,.018,.036],fog:[.03,.05,.1],fogs:[.07,.1,.17],ex:1.15}};
let S,L,SX,SY,SZ,DX=0,DZ=0;
const landInit=s=>{if(s.el)s.L={...s.L,el:s.el};S=s;seedNoise(s.seed);L=s.L;const a=s.az*Math.PI/180,e=L.el*Math.PI/180;SX=Math.sin(a)*Math.cos(e);SY=Math.sin(e);SZ=Math.cos(a)*Math.cos(e)};
// noise with slope, for eroded mountains
let nX=0,nY=0;const noised=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g),p=i&255,q=(i+1)&255,r=(j&255)<<8,t=((j+1)&255)<<8,a=NT[p|r],b=NT[q|r],c=NT[p|t],d=NT[q|t],k=a-b-c+d;nX=6*f*(1-f)*(b-a+k*v);nY=6*g*(1-g)*(c-a+k*u);return a+(b-a)*u+(c-a)*v+k*u*v};
const eroded=(x,y,o)=>{let a=.5,s=0,dx=0,dy=0;for(let k=0;k<o;k++){const n=noised(x,y);dx+=nX;dy+=nY;s+=a*n/(1+.9*(dx*dx+dy*dy));a*=k<3?.5:.4;const q=1.6*x+1.2*y;y=-1.2*x+1.6*y;x=q}return s};
const ridged=(x,y,o)=>{let a=.5,s=0,p=1;for(let k=0;k<o;k++){let n=1-ab(2*noise(x,y)-1);n*=n;s+=a*n*p;p=cl(n*1.6);a*=k<3?.5:.38;const q=1.6*x+1.2*y;y=-1.2*x+1.6*y+5.2;x=q+9.1}return s};
const octs=(wave,z)=>cl(Math.ceil(Math.log2(wave/(z*2.2/S.f))),2,10);
// height of the bare ground; lod by distance d
const ground=(x,z,d)=>{const T=S.T;let y;
 const m=T.near||0; // near bank
 const sh=T.shore; // distance of the far shore
 const wig=sh*.22*(noise(x/(sh*.55)+3.3,7.7)-.5)+sh*.05*(noise(x/(sh*.09),2.2)-.5);
 const k=z-sh-wig;
 if(k<0){y=S.water?mx(-6,k*.05):S.T.flat*(fbm(x*.02,z*.02,octs(50,d))-.5)*2;}
 else{y=k*(S.water?.05:.012);if(y>5)y=5+(y-5)*.35;
  if(T.hills){const u=ss(0,T.hillD||900,k);y+=T.hills*u*(fbm(x/620+1.7,z/620+T.o,octs(620,d))*1.25-.12)}
  if(T.mount){const c=T.gap?1-T.gapS*Math.exp(-pw((x/z-T.gap)/.34,2)):1,u=ss(T.mD*.35,T.mD*1.25,k);if(u>0){const e=ridged(x/T.mW+T.o,z/T.mW+T.o*1.7,octs(T.mW,d)),g=eroded(x/T.mW*1.3+4,z/T.mW*1.3+T.o,octs(T.mW*.7,d));y+=T.mount*u*c*(e*1.0+g*.62-.1)}}
  if(T.dunes){const w=x/T.dW+.9*noise(z/T.dW*.7,x/T.dW*.3)+z/T.dW*.35,q=w-Math.floor(w);y=y*.3+T.dunes*ss(30,420,k)*(q<.72?ss(0,.72,q):1-ss(.72,1,q)*1)*(.5+.8*noise(x/T.dW*.6,z/T.dW*.5))}
 }
 if(m){const e=T.bankE,b=(T.bankS?ss(-.02,T.sand?.8:.42,T.bankS*(x/mx(z,T.sand?24:6))-T.bankX-(T.sand?.55*pw(z/e,2):0)+(T.sand?.3:.12)*(noise(z*.05,x*.05)-.5)):1)*(1-ss(e*.55,e,z+e*.3*(noise(x*.12,4)-.5)));if(b>0){const h=-1.2+b*(m+1.2)+b*(T.sand?.16:.5)*(fbm(x*.35,z*.35,5)-.5);if(h>y)y=h}}
 return y};
// forest canopy: jittered cones on a grid
const forest=(x,z,y,d)=>{const T=S.T;if(!T.trees||y<1.2||y>T.treeline||d>5200)return 0;const den=ss(.30,.56,noise(x/130+5,z/130)*.7+.3*noise(x/33,z/33)+T.dens-.5)*(1-ss(T.treeline*.6,T.treeline,y));if(den<.14)return 0;const g=8.5,i=Math.floor(x/g),j=Math.floor(z/g);let b=0;for(let a=-1;a<2;a++)for(let c=-1;c<2;c++){const r=hash2(i+a,j+c),q=hash2(j+c+91,i+a+37);if(hash2(i+a+53,j+c+19)>den)continue;const px=(i+a+.15+.7*r)*g,pz=(j+c+.15+.7*q)*g;const H=(9+13*hash2(i+a+7,j+c+3))*T.treeK;const u=x-px,w=z-pz,m=Math.sqrt(u*u+w*w);let t=1-m/4.6;if(t>0){if(d<1400){const a=ab(u)>ab(w)?w/u:u/w+3;t-=.30*(1-t)*noise(a*4.3+i*7,j*5+t*19)}if(t<=0)continue;const h=H*pw(t,.8)*(d<1400?.86+.14*ab(((t*7)%1)*2-1):1);if(h>b)b=h}}
 return b*(.7+.3*den)};
const height=(x,z,d)=>{const y=ground(x,z,d);return z>S.T.shore*.7?y+forest(x,z,y,d):y};
const skyAt=(dx,dy,dz,out)=>{const c=mx(0,dx*SX+dy*SY+dz*SZ),y=mx(dy,0),moon=L.ex>1,t=pw(cl(y*1.9),.6);
 const g=.32*pw(c,6)*(1-.4*t)+.55*pw(c,40)+.7*pw(c,400);
 let r=mix(L.hor[0],L.zen[0],t)+g*L.glow[0],G=mix(L.hor[1],L.zen[1],t)+g*L.glow[1],b=mix(L.hor[2],L.zen[2],t)+g*L.glow[2];
 if(moon){const u=Math.atan2(dx,dz)*170,v=dy*170,i=Math.floor(u),j=Math.floor(v),q=hash2(i+300,j+77);if(q>.86){const X=u-i-.2-.6*hash2(i+9,j+3),Y=v-j-.2-.6*hash2(i+4,j+8),R=S.f/170,B=pw((q-.86)/.14,8),s=B*1.5+.045,e=Math.exp(-(X*X+Y*Y)*mn(R*R*1.5,170)/(1+B))*s*ss(0,.12,dy)*mn(1,R*.17+.15);const w=hash2(i,j+5);r+=e*(.8+.3*w);G+=e*.9;b+=e*(1.15-.3*w)}const m=ss(.99978,.99981,c);if(m>0){const k=.75+.5*fbm(dx*90+4,dy*90,4);r=mix(r,1.05*k,m);G=mix(G,1.05*k,m);b=mix(b,1*k,m)}const h=.16*pw(c,900)+.05*pw(c,90);r+=h*.7;G+=h*.85;b+=h*1.1}
 if(!moon&&c>.99992&&S.sunDisc!==0){const q=ss(.99992,.99995,c);r+=q*14;G+=q*9;b+=q*5}
 if(S.heavy&&dy>-.02){ // one closed, low ceiling of rain cloud, darker below
  const Y=mx(dy,0),q=1/(Y+.3),u=dx*q*1.5+S.seed*.37,v=dz*q*1.1+3.1,w=fbm(u*.7+7,v*.7,3),n=fbm(u+w*.9,v*1.3+w*.7,6),e=fbm(u+w*.9+.05,v*1.3+w*.7+.12,6);
  const l=cl(.40+(n-e)*4.2+(n-.5)*1.5),k=1-.45*ss(.05,.5,Y),h=ss(.16,.0,Y)*.55;
  for(let c=0;c<3;c++){const o=mix(mix(L.cs[c]*1.5,L.cl[c]*.95,l)*k,L.hor[c]*.8,h);if(c==0)r=o;else if(c==1)G=o;else b=o}}
 if(S.farRain&&dy>-.02){ // slanting curtains under the cloud, far away
  const Y=mx(dy,0),A=Math.atan2(dx,dz)+Y*.22,s=ss(.36,.60,noise(A*4.5+S.seed*1.7,3.3))*ss(.40,.12,Y)*(.7+.3*noise(A*95,Y*1.5)),t=.66*s;
  r=mix(r,L.fog[0]*1.05,t);G=mix(G,L.fog[1]*1.05,t);b=mix(b,L.fog[2]*1.05,t)}
 const C=S.heavy?0:S.clouds;if(C>0&&dy>.004){const q=1/(dy+.09),u=dx*q*1.15+S.seed*.37,v=dz*q*.8+3.1;const w=fbm(u*.8+7,v*.8,3);
  const o=7,n=fbm(u*1.25+w*1.5,v*1.25+w*1.1,o),n2=fbm(u*1.25+w*1.5+SX*.09,v*1.25+w*1.1+SZ*.09+.03,6);
  const lo=mix(.66,.30,C),a=ss(lo,lo+.17,n)*ss(.004,.11,dy);const thick=ss(lo+.05,lo+.34,n);
  let l=cl(.62+(n-n2)*3.6-thick*.75);l=cl(l+.55*pw(c,5));const wz=1+1.2*pw(c,9);
  r=mix(r,mix(L.cs[0],L.cl[0]*wz,l),a*.93);G=mix(G,mix(L.cs[1],L.cl[1]*wz,l),a*.93);b=mix(b,mix(L.cs[2],L.cl[2]*wz,l),a*.93)}
 out[0]=r;out[1]=G;out[2]=b;return c};
const fogMix=(o,z,y,dx,dy,dz)=>{const M=S.mist;const f=1-Math.exp(-pw(z/S.vis,1.25)-M*z/900*Math.exp(-mx(y,0)/(26+34*M))*(.65+.7*noise(z/260+dx*3,dx*9)));const s=pw(mx(0,(dx*SX+dz*SZ)/Math.hypot(SX,SZ)),5);for(let k=0;k<3;k++)o[k]=mix(o[k],mix(L.fog[k],L.fogs[k],s),f)};
const FALL=[[.20,.075,.014],[.24,.13,.02],[.15,.035,.012],[.22,.10,.016],[.10,.085,.02],[.17,.06,.014],[.05,.06,.018]];
const landShade=(x,z,y,dl,o)=>{const e=mx(.05,z/S.f*.9);const h0=height(x-e,z,z),h1=height(x+e,z,z),h2=height(x,z-e,z),h3=height(x,z+e,z);let nx=h0-h1,ny=2*e,nz=h2-h3;let l=1/Math.hypot(nx,ny,nz);nx*=l;ny*=l;nz*=l;
 if(S.T.dunes){const w=(z+x*.45)*4.6+5*noise(x*.13,z*.13)+1.6*noise(x*.5,z*.5),k=.15/(1+pw(z/130,2))*(.35+.9*noise(x*.05+7,z*.05)),q=Math.cos(w)*k;nx+=q*.45;nz+=q;l=1/Math.hypot(nx,ny,nz);nx*=l;ny*=l;nz*=l}   // ripples of the wind
 const T=S.T,gy=ground(x,z,z),tr=y-gy;const v=fbm(x/60,z/60,4),fa=1/(1+pw(z/700,2)),D=.5+(noise(x/3.1,z/3.1)-.5)*.7*fa+(noise(x/19,z/19)-.5)*.6/(1+pw(z/2200,2))+(noise(x*1.3,z*1.3)-.5)*.4*fa*fa;
 let c=T.rock?m3([.10,.088,.08],[.27,.24,.215],v*.9+D*.45-.1):[.1,.09,.08];
 if(T.dunes)c=m3([.47,.27,.135],[.62,.39,.21],v*.8+.2*D);
 else{const g=ss(.60,.82,ny+.2*(v-.5))*(1-ss(T.treeline*.9,T.treeline*1.5,gy+120*(v-.5)));c=m3(c,m3(T.grassA,T.grassB,v*.7+D*.5),g);
  if(S.water)c=m3(c,[.085,.07,.05],(1-ss(.05,.7,gy+.5*D))*.8);
  if(T.sand&&z<T.shore*.7){c=m3([.27,.205,.13],[.40,.315,.205],v*.5+D*.5);c=m3(c,[.17,.125,.08],1-ss(.12,.55,gy+.12*D))}
  if(T.snow<9000){const q=ss(T.snow*.8,T.snow*1.15,gy+T.snow*.55*(v-.47))*ss(.22,.62,ny+.1*(D-.5));c=m3(c,[.80,.84,.92],q)}
  if(T.white)c=m3(c,[.74,.79,.87].map(q=>q*(.56+.4*v*fa+.12*(D-.5))),ss(.45,.85,ny+.15*(D-.5))*(S.water?ss(.1,.5,gy+.3*D):1));
  if(tr>.4){const q=hash2(Math.floor(x/8.5),Math.floor(z/8.5));c=m3([.012,.022,.011],[.042,.062,.022],q*.6+.4*cl(tr/14));if(T.autumn){const a=FALL[hash2(Math.floor(x/8.5)+7,Math.floor(z/8.5)+3)*7|0];c=m3(c,a,.85*(.45+.55*cl(tr/12)))}if(T.snow<300||T.white)c=m3(c,[.7,.75,.84],ss(.35,.8,ny)*.6)}}
 // sun shadow
 let sh=1,q=e*2+z*.004;y=mx(y,ground(x,z,mx(z,q)*2.5)+(tr>.4?tr:0));for(let i=0;i<22;i++){const X=x+SX*q,Z=z+SZ*q,Y=y+SY*q+.02*q*0;const g=Y-ground(X,Z,mx(z,q)*2.5)+e*1.6;if(g<0){sh=0;break}const k=11*g/q;if(k<sh)sh=k;q=q*1.32+e;if(Y>S.top)break}
 const df=mx(0,nx*SX+ny*SY+nz*SZ)*sh,am=.45+.55*ny,bk=mx(0,-(nx*SX+nz*SZ))*.3;const oc=tr>.4?cl(.35+tr/16):1;
 for(let k=0;k<3;k++)o[k]=c[k]*(df*L.sun[k]*(tr>.4?.8:1)+(am*L.amb[k]+bk*L.sun[k]*.12)*oc)};
// one strip of columns -> colour and depth
const landStrip=(x0,x1)=>{const{W,H,f,hy,h}=S,n=x1-x0,C=new Float32Array(n*H*3),Z=new Float32Array(n*H),o=[0,0,0],r=[0,0,0];
 for(let i=0;i<n;i++){const xs=(x0+i+.5-W/2)/f,kl=Math.sqrt(1+xs*xs);let top=H,z=S.zn,pr=H,pz=z;const far=S.far;
  while(z<far&&top>0){const x=xs*z,y0=S.T.none?-99:height(x,z,z);const y=S.water?mx(y0,0):y0;let row=hy-(y-h)/z*f;
   if(row<top){let a=mx(0,Math.ceil(row-.5));for(let j=top-1;j>=a;j--){const t=cl((pr-j-.5)/mx(pr-row,1e-3));Z[j*n+i]=(y0<0&&S.water)?-(h*f/mx(j+.5-hy,.02)):mix(pz,z,t)}top=mn(top,a)}
   pr=row;pz=z;
   if((S.top-h)/z*f<hy-top&&z>S.T.shore)break;
   z*=1+S.step*(z<S.T.shore*.7?2.2:1)}
  // whatever is left under the horizon is far water or plain
  for(let j=0;j<H;j++){const p=j*n+i;let zz=Z[p];const e=(hy-j-.5)/f;if(zz==0&&e<0){zz=Z[p]=S.water?-(h/-e):h/-e;if(!S.water&&zz>far)zz=0}
   const l=1/Math.hypot(xs,e,1),dx=xs*l,dy=e*l,dz=l;
   if(zz>0){const x=xs*zz,y=h+e*zz;landShade(x,zz,y,l,o);fogMix(o,zz*kl,y,dx,dy,dz)}
   else if(zz==0){skyAt(dx,dy,dz,o);if(S.moon&&S.sunx!=null){}if(S.mist){r[0]=o[0];r[1]=o[1];r[2]=o[2];fogMix(r,9000,mx(0,e*2200),dx,dy,dz);const q=S.mist*.75*Math.exp(-mx(0,e)*16);for(let k=0;k<3;k++)o[k]=mix(o[k],r[k],q)}}
   else{o[0]=o[1]=o[2]=0}
   C[p*3]=o[0];C[p*3+1]=o[1];C[p*3+2]=o[2]}}
 return{x0,n,C,Z}};
