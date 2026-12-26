// Page side: hands strips to workers, then adds near trees, water, glow and tone.
let DEAD=1e15;
const runPool=(src,init,jobs,K,onDone,stop)=>new Promise((ok,no)=>{const u=URL.createObjectURL(new Blob([src]));let next=0,live=0;const go=w=>{if(performance.now()>DEAD){w.terminate();no(Error('TIME'));return}if(next<jobs.length&&!(stop&&stop())){w.postMessage(jobs[next++])}else{w.terminate();if(--live==0){URL.revokeObjectURL(u);ok(next)}}};
 for(let k=0;k<K;k++){const w=new Worker(u);live++;w.onerror=e=>{w.terminate();no(new Error(e.message))};w.onmessage=e=>{onDone(e.data);go(w)};w.postMessage(init);go(w)}});
const landSrc='onmessage=e=>{const d=e.data;if(d.init){landInit(d.init);return}const r=landStrip(d.a,d.b);postMessage(r,[r.C.buffer,r.Z.buffer])};';
const drawLand=async(o,src,K,log)=>{
 const L=LIGHTS[o.light],q=o.ss||1,W=Math.round(o.w*q),H=Math.round(o.h*q),f=W*(o.lens||.95),hy=H*(o.horizon||.5);
 const T=Object.assign({near:0,bankE:26,bankS:0,bankX:0,shore:420,flat:.4,hills:0,mount:0,mD:2600,mW:2600,gap:0,gapS:.6,trees:1,treeK:1,dens:.62,treeline:420,rock:1,snow:9999,o:o.seed*3.17%50,grassA:[.045,.06,.018],grassB:[.13,.135,.045]},o.T);
 const S={W,H,f,hy,h:o.eye||2.6,L,heavy:o.heavy||0,farRain:o.farRain||0,el:o.el||0,az:o.az==null?-14:o.az,T,water:o.water!==0,calm:o.calm||1,clouds:o.clouds==null?.5:o.clouds,mist:o.mist||0,vis:o.vis||15000,seed:o.seed||1,far:T.mount?T.mD*3.2+T.shore:T.hills?5200:3000,zn:1.6,step:o.step||.0024/q,top:T.mount*1.05+T.hills+90};
 const C=new Float32Array(W*H*3),Z=new Float32Array(W*H),jobs=[],t0=performance.now();for(let a=0;a<W;a+=48)jobs.push({a,b:mn(W,a+48)});
 await runPool(src+landSrc,{init:S},jobs,K,r=>{for(let j=0;j<H;j++){C.set(r.C.subarray(j*r.n*3,(j+1)*r.n*3),(j*W+r.x0)*3);Z.set(r.Z.subarray(j*r.n,(j+1)*r.n),j*W+r.x0)}});
 const t1=performance.now();landInit(S);const cv=newCan(W,H),g=cv.getContext('2d',{willReadFrequently:true});
 if(o.city)cityOn(g,C,Z,S,o);if(o.grass!==0)grassOn(g,C,Z,S,o);
 // near trees: far ones first
 const amb=L.amb,sunL=L.sun,back=mx(0,SZ);const lit=[0,1,2].map(k=>[.035,.06,.022][k]*(sunL[k]*(.62-.42*back)+amb[k]*.7)),dark=[0,1,2].map(k=>[.012,.02,.011][k]*amb[k]*.75);
 const tint=t=>{if(S.T.white)return[lit.map((v,k)=>v*.8+[.30,.33,.38][k]*(sunL[k]*.2+amb[k]*.4)),dark.map(v=>v*.8)];if(!S.T.autumn||t.kind=='palm'||t.kind=='pine')return[lit,dark];const c=FALL[ab(t.x*31+t.seed)%4|0];return[lit.map((v,k)=>v*[c[0]/.042,c[1]/.066,.55][k]*1.25),dark.map((v,k)=>v*[c[0]/.028,c[1]/.05,.6][k])]};
 for(const t of(o.sprites||[]).slice().sort((a,b)=>b.z-a.z)){if(S.water){const s=Math.sign(t.x)||1,lim=.56*W/f*t.z;while(ground(t.x,t.z,t.z)<.25&&ab(t.x)<lim)t.x+=s*.4;if(ground(t.x,t.z,t.z)<.1)continue}
  const px=t.H*f/t.z,x=W/2+t.x*f/t.z,y0=ground(t.x,t.z,t.z),by=hy-(y0-h0(S))/t.z*f;const sp=({oak,palm}[t.kind]||pine)(mn(px,1600),t.seed,SX>=0?1:-1,...tint(t));
  const w=sp.width*px/sp.height;g.clearRect(0,0,W,H);g.drawImage(sp,x-w/2,by-px*.985,w,px);blend(g,C,Z,W,H,t.z,S,x-w/2,by-px,w,px*1.02)}
 if(S.water)water(C,Z,S);
 
 const t2=performance.now();const out=finish(C,W,H,o,L);log&&log({trace:Math.round(t1-t0),paint:Math.round(t2-t1),post:Math.round(performance.now()-t2)});return{canvas:out,C,Z,S}};
const h0=S=>S.h;
const blend=(g,C,Z,W,H,z,S,x,y,w,h)=>{const a=mx(0,x|0),b=mx(0,y|0),c=mn(W,Math.ceil(x+w)),d=mn(H,Math.ceil(y+h));if(c<=a||d<=b)return;const D=g.getImageData(a,b,c-a,d-b).data,o=[0,0,0];let p=0;
 for(let j=b;j<d;j++)for(let i=a;i<c;i++,p+=4){const A=D[p+3]/255;if(A<.01)continue;const q=j*W+i,zz=ab(Z[q]);if(zz>0&&zz<z)continue;for(let k=0;k<3;k++)o[k]=pw(D[p+k]/255,2.2);const xs=(i-W/2)/S.f,e=(S.hy-j)/S.f,l=1/Math.hypot(xs,e,1);fogMix(o,z,S.h+e*z,xs*l,e*l,l);for(let k=0;k<3;k++)C[q*3+k]=mix(C[q*3+k],o[k],A);if(A>.5)Z[q]=z}};
// water mirrors the finished picture above it, shifted for the height of the eye
const water=(C,Z,S)=>{const{W,H,f,hy,h}=S,R=C.slice(),L=S.L,far=9000,rough=S.L===LIGHTS.storm?2.2:1;
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){const p=j*W+i,z=-Z[p];if(!(z>0))continue;const e=(j+.5-hy)/f,xs=(i+.5-W/2)/f,x=xs*z;
  const lod=1/(1+z*.012),k=.05*rough*(.35+.65*lod)*(S.calm||1);const pt=ss(.42,.62,noise(x*.012+3,z*.006))*.8+.35;
  let n1=(fbm(x*.9,z*2.1,3)-.44)*k*pt,n2=(fbm(x*.9+40,z*2.1,3)-.44)*k*pt,cap=0;
  if(S.calm>1.2){const b=.055*S.calm*(.25+.75/(1+z*.004)),u=fbm(x*.07+z*.02,z*.26,4)-.45,v=fbm(x*.33+8,z*.8,3)-.44;n2+=(u*1.6+v*.7)*b;n1+=v*b*.6;cap=S.calm>1.5?ss(.15,.27,u+.35*v)*ss(.4,.62,noise(x*1.9,z*5))*.55:0}
  let er=ab(e+n2*1.1)+.0008;let D=far,row=0,col=cl(Math.round(i+n1*f*.55),0,W-1);
  for(let t=0;t<3;t++){row=hy-(er-2*h/D)*f;row=cl(row,0,hy-1);const zz=Z[(row|0)*W+col];D=zz>0?zz:far}
  // a near thing in front of this water cannot be its mirror image: look beside it
  for(let t=1;t<14;t++){const zz=Z[(row|0)*W+col];if(!(zz>0&&zz<z*.75))break;col=cl(Math.round(i+(t&1?-1:1)*t*W*.006),0,W-1)}
  const r0=row|0,fr=row-r0,a=(r0*W+col)*3,b=(mn(r0+1,hy|0)*W+col)*3;
  const F=.03+.97*pw(1-cl(e/Math.sqrt(1+e*e)+n2*.6),5),m=cl(F*.94+.05);
  // near a beach the water is shallow: brighter, with thin lines of foam
  let sw=0,foam=0;if(S.T.sand&&z<130){const gd=ground(x,z,z)+.16*(noise(x*.35,z*.35)-.5);sw=ss(-1.15,-.05,gd);const br=noise(x*1.7,z*1.7);foam=cl(ss(-.2,-.03,gd)*(.55+.6*br)+.75*Math.exp(-pw((gd+.5)/.045,2))*ss(.3,.6,br)+.45*Math.exp(-pw((gd+.86)/.03,2))*ss(.42,.7,br))}
  const l=1/Math.hypot(xs,e,1);const o=[0,0,0];for(let c=0;c<3;c++){const w=mix([.010,.034,.040][c],[.13,.27,.25][c],sw*.8)*(L.amb[c]+(.1+.25*sw)*L.sun[c]);let q=(R[a+c]*(1-fr)+R[b+c]*fr)*.96;if(L.ex>1&&q>.3)q=.3+(q-.3)*.25;o[c]=mix(w,q,m)}
  // sun path
  const v=cl((-xs*l)*-SX*1+l*SZ);const g=pw(mx(0,nrm([xs+n1*9,0,1])[0]*SX/Math.cos(L.el*Math.PI/180)+nrm([xs+n1*9,0,1])[2]*SZ/Math.cos(L.el*Math.PI/180)),260)*ss(.0,.03,n2*rough+.016)*ss(.4,.05,ab(e-SY*.8));
  for(let c=0;c<3;c++)o[c]+=g*L.sun[c]*.16;
  if(foam)for(let c=0;c<3;c++)o[c]=mix(o[c],.62*(L.amb[c]+.45*L.sun[c]),foam*.85);
  if(cap)for(let c=0;c<3;c++)o[c]=mix(o[c],.75*(L.amb[c]+.4*L.sun[c]),cap);
  fogMix(o,z*.8,0,xs*l,-e*l,l);C[p*3]=o[0];C[p*3+1]=o[1];C[p*3+2]=o[2]}};
// blades grow on every near piece of ground that is really visible
const grassOn=(g,C,Z,S,o)=>{const{W,H,f,hy,h}=S,r=rng(S.seed+5),L=S.L,hgt=(o.grass||1)*.34,P=[];g.lineCap='round';const N=mn(230000,Math.round(W*H*.085)),ZM=120;
 for(let i=0;i<N;i++){const u=r()*W,v=hy-H*.05+r()*(H*1.2-hy),z0=v<H?Z[(v|0)*W+(u|0)]:Z[(H-1)*W+(u|0)]*(H-hy)/(v-hy);if(!(z0>0&&z0<ZM)||z0>40&&r()>(ZM-z0)/80)continue;const x=(u-W/2)/f*z0,y=ground(x,z0,z0);if(S.water&&y<.03)continue;P.push([z0,x,y,u,r(),r(),r(),v<H?v+1:1e9]);}
 P.sort((a,b)=>b[0]-a[0]);const bands=8;for(let b=0;b<bands;b++){const q=P.slice(P.length*b/bands|0,P.length*(b+1)/bands|0);if(!q.length)continue;g.clearRect(0,0,W,H);
  for(const[z,x,y,u,r1,r2,r3,vv]of q){const e=.4,sl=ground(x-e,z,z)-ground(x+e,z,z),py=mn(vv,hy-(y-h)/z*f),tuft=.45+1.1*noise(x*1.1,z*1.1),len=hgt*tuft*(.5+.8*r1)*f/z,a=(r2-.5)*1.1+.35*(noise(x*.6,z*.6)-.5);
   const lee=cl(.55+sl*SX*.9),l=cl(.15+.75*r3)*(.55+.45*lee),dry=noise(x*.45+9,z*.45);const c0=m3(m3([.012,.021,.007],[.085,.11,.028],l),[.15,.12,.05],dry*l*.7);const c=c0.map((v,k)=>v*(L.amb[k]*.75+L.sun[k]*(.1+.5*l*lee)));
   g.strokeStyle=rgbS(c,.95);g.lineWidth=mx(.7,f/z*.0055*(.6+.8*r1));g.beginPath();g.moveTo(u,py+len*.12);g.quadraticCurveTo(u+a*len*.2,py-len*.6,u+a*len,py-len);g.stroke();if(o.flowers&&r1>.86&&noise(x*.3+3,z*.22)>.34){const k=(r1-.86)/.141,R=mx(W/1100,f/z*.019*(.7+.6*r3)),up=py-len*1.3,F=[[.8,.75,.7],[.75,.42,.03],[.55,.05,.06],[.36,.16,.5],[.75,.3,.42]][k*5|0],e=.35+.65*l;g.fillStyle=rgbS(F.map((v,i)=>v*e*(L.amb[i]*.6+L.sun[i]*.22)));for(let q=0;q<5;q++){const A=q*TAU/5+r2*6;g.beginPath();g.ellipse(u+a*len+Math.cos(A)*R*.6,up+Math.sin(A)*R*.42,R*.55,R*.36,A,0,TAU);g.fill()}g.fillStyle=rgbS([.45*e,.28*e,.02]);g.beginPath();g.arc(u+a*len,up,R*.26,0,TAU);g.fill()}}
  blend(g,C,Z,W,H,mx(1.3,q[q.length>>1][0]*.8),S,0,0,W,H)}};
// glow, tone curve, soft corners, then size to the wanted width
const finish=(C,W,H,o,L)=>{const s=8,w=Math.ceil(W/s),h=Math.ceil(H/s);let B=new Float32Array(w*h*3);for(let j=0;j<H;j+=2)for(let i=0;i<W;i+=2){const p=(j*W+i)*3,q=((j/s|0)*w+(i/s|0))*3;const l=C[p]*.3+C[p+1]*.6+C[p+2]*.1,t=l>1?mn(l,8)*(1-1/l)/l/16:0;if(t)for(let k=0;k<3;k++)B[q+k]+=C[p+k]*t}
 for(let it=0;it<3;it++){const r=[3,7,14][it]*W/1920;for(const v of[0,1]){const N=new Float32Array(B.length),R=mx(1,Math.round(r));const a=v?h:w,b=v?w:h,sa=v?w:1,sb=v?1:w;for(let y=0;y<b;y++)for(let k=0;k<3;k++){let sum=0;for(let i=-R;i<=R;i++)sum+=B[(y*sb+cl(i,0,a-1)*sa)*3+k];for(let i=0;i<a;i++){N[(y*sb+i*sa)*3+k]=sum/(2*R+1);sum+=B[(y*sb+mn(a-1,i+R+1)*sa)*3+k]-B[(y*sb+mx(0,i-R)*sa)*3+k]}}B=N}}
 const c=newCan(W,H),g=c.getContext('2d'),I=g.createImageData(W,H),D=I.data,ex=L.ex*(o.bright||1),r=rng(3);
 for(let j=0,p=0;j<H;j++){const v=j/s-.5,y0=cl(v|0,0,h-1),y1=mn(h-1,y0+1),fy=cl(v-y0);for(let i=0;i<W;i++,p++){const u=i/s-.5,x0=cl(u|0,0,w-1),x1=mn(w-1,x0+1),fx=cl(u-x0),vg=1-.55*(pw(i/W-.5,2)+pw(j/H-.5,2)),dt=r()-.5,Y=C[p*3]*.25+C[p*3+1]*.65+C[p*3+2]*.1;for(let k=0;k<3;k++){const b=(B[(y0*w+x0)*3+k]*(1-fx)+B[(y0*w+x1)*3+k]*fx)*(1-fy)+(B[(y1*w+x0)*3+k]*(1-fx)+B[(y1*w+x1)*3+k]*fx)*fy;D[p*4+k]=tone((mix(C[p*3+k],Y,.13)+b*.45)*ex*vg)+dt+.5}D[p*4+3]=255}}
 g.putImageData(I,0,0);if(W==o.w)return c;const e=newCan(o.w,o.h),x=e.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(c,0,0,o.w,o.h);return e};
