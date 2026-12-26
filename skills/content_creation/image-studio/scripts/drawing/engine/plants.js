// Near trees and grass, painted once per picture as cut-outs with the 2D canvas.
const rgbS=(c,a=1)=>`rgba(${c.map(v=>Math.round(cl(pw(mx(v,0),1/2.2))*255)).join()},${a})`;
const newCan=(w,h)=>new OffscreenCanvas(mx(1,Math.ceil(w)),mx(1,Math.ceil(h)));
// conifer: whorls of drooping branches with needle strokes, dark inside, lit towards the sun
const pine=(H,seed,side,lit,dark)=>{const r=rng(seed),W=H*.6,c=newCan(W,H),g=c.getContext('2d'),X=W/2;g.lineCap='round';
 const lean=(r()-.5)*.02*H;const px=t=>X+lean*Math.sin(t*2.4);
 g.strokeStyle=rgbS(m3(dark,[.05,.035,.025],.6));for(let i=0;i<40;i++){const t=i/40;g.lineWidth=mx(.7,H*.018*(1-(1-t)*.93)*1);g.beginPath();g.moveTo(px(t),H*(.02+.98*t));g.lineTo(px(t+.03),H*(.02+.98*(t+.03)));g.stroke()}
 // dark, ragged core so that no sky shows through the middle
 for(let i=0;i<H*.5;i++){const t=.03+.9*i/(H*.5),y=H*t,k=W*(.018+.075*t);g.strokeStyle=rgbS(m3(dark,lit,.12*r()),.95);g.lineWidth=mx(1,H*.003);g.beginPath();g.moveTo(px(t)-k*(.3+r()),y+k*.45);g.lineTo(px(t),y);g.lineTo(px(t)+k*(.3+r()),y+k*.45);g.stroke()}
 const N=Math.round(cl(H/7,26,74)),gap=.8+.2*r();
 for(let pass=0;pass<2;pass++)for(let i=0;i<N;i++){const t=pw((i+.4)/N,.92),y=H*(.015+.9*t);const R=W*.47*pw(t,.78)*(.72+.42*r())*(t>.93?.8:1);const nb=pass?3:5;
  for(let b=0;b<nb;b++){const a=r()*2-1,len=R*(pass?.35+.5*ab(a):.55+.45*ab(a));const s=a<0?-1:1;if(r()>gap)continue;const dr=.16+.34*t+.12*r();const x0=px(t),L=len*(ab(a)*.5+.5);
   const steps=mx(3,Math.round(L/mx(2.2,H*.0055)));let lx=x0,ly=y;
   for(let k=1;k<=steps;k++){const q=k/steps,x=x0+s*L*q,yy=y+L*dr*(q-.55*q*q*q)+ (r()-.5)*1.2;
    const l=cl(.28+.5*side*s*q+.35*pass*(r())-.25*(1-q)+(r()-.5)*.35);g.strokeStyle=rgbS(m3(dark,lit,l),.92);g.lineWidth=mx(.6,H*.0019);
    const nl=H*.017*(1.15-q*.6)*(.6+.7*r());g.beginPath();g.moveTo(lx,ly);g.lineTo(x,yy);g.moveTo(x,yy);g.lineTo(x+s*nl*.75,yy+nl*(.35+.5*r()));g.moveTo(x,yy);g.lineTo(x+s*nl*.1,yy+nl*.9);g.moveTo(x,yy);g.lineTo(x+s*nl*.7,yy-nl*.25);g.stroke();lx=x;ly=yy}}}
 return c};
// broadleaf: branching skeleton with leaf clusters
const oak=(H,seed,side,lit,dark)=>{const r=rng(seed),W=H*1.5,c=newCan(W,H),g=c.getContext('2d');g.lineCap='round';const tips=[];
 const br=(x,y,a,l,w,d)=>{const n=4;if(d>2&&y>H*.6)return;for(let i=0;i<n;i++){const X=x+Math.cos(a)*l/n,Y=y+Math.sin(a)*l/n;g.strokeStyle=rgbS(m3([.02,.015,.012],[.10,.075,.055],cl(.4+.5*side*(r()-.3))));g.lineWidth=mx(.6,w*(1-i*.08));g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();x=X;y=Y;a+=(r()-.5)*.22}
  if(d>2&&y<H*.6)tips.push([x,y]);if(d>5||l<H*.018)return;const k=2+(r()>.55?1:0);for(let i=0;i<k;i++)br(x,y,a+(i-(k-1)/2)*(.62+.3*r())+(r()-.5)*.3-.04*Math.cos(a),l*(.70+.14*r()),w*.66,d+1)};
 br(W/2,H,-Math.PI/2+(r()-.5)*.1,H*.24,H*.045,0);
 // crown: lumps of leaves inside an egg shape, back to front, each lit like a ball
 const lumps=[];for(let i=0;i<34;i++){const a=r()*TAU,q=Math.sqrt(r())*.86;lumps.push([W/2+Math.cos(a)*q*H*.45,H*.36+Math.sin(a)*q*H*.25*(Math.sin(a)>0?.75:1),H*(.085+.07*r()),r()])}lumps.sort((a,b)=>a[3]-b[3]);
 const lk=cl(H/520,1,2);for(const[p,q,R,dp]of lumps)for(let i=0;i<330*lk*lk;i++){const a=r()*TAU,u=pw(r(),.55),nx=Math.cos(a)*u,ny=Math.sin(a)*u,l=cl(.16+.3*dp+.34*side*nx-.42*ny+.25*(H*.36-q)/(H*.3)+.18*side*(p-W/2)/(H*.45)+(r()-.5)*.42);g.fillStyle=rgbS(m3(dark,lit,l),.96);const rag=1+.28*(r()-.5);g.beginPath();g.ellipse(p+nx*R*rag*1.12,q+ny*R*rag*.85,H*.0072/lk*(.5+r()),H*.004/lk*(.5+r()),r()*3.1,0,TAU);g.fill()}
 const cy=H*.40;tips.sort((a,b)=>(b[1]-a[1]));for(const[p,q]of tips){for(let i=0;i<46*lk*lk;i++){const a=r()*TAU,R=H*.062*Math.sqrt(r()),x=p+Math.cos(a)*R,y=q+Math.sin(a)*R*.8;const l=cl(.42+.55*side*(x-W/2)/(W*.45)+.7*(cy-y)/H*1.3-.45*Math.sin(a)*.5+(r()-.5)*.45);g.fillStyle=rgbS(m3(dark,lit,l),.95);g.beginPath();g.ellipse(x,y,H*.0062/lk*(.6+r()),H*.0036/lk*(.6+r()),r()*3.1,0,TAU);g.fill()}}
 return c};
// palm: a leaning trunk and arching fronds with hanging leaflets
const palm=(H,seed,side,lit,dark)=>{const r=rng(seed),W=H*1.3,c=newCan(W,H),g=c.getContext('2d'),ln=(r()>.5?1:-1)*H*(.10+.12*r()),bx=W/2-ln*.6,top=[bx+ln,H*.30];g.lineCap='round';
 const at=t=>[bx+ln*t*t,H-(H-top[1])*t];for(let i=0;i<60;i++){const t=i/60,a=at(t),b=at(t+.02),w=H*(.026-.012*t)*(i%2?1:1.12);for(const s of[-1,0,1]){g.strokeStyle=rgbS(m3([.03,.024,.018],[.17,.13,.095],cl(.42+.35*s*side+.15*r())));g.lineWidth=w*.42;g.beginPath();g.moveTo(a[0]+s*w*.3,a[1]);g.lineTo(b[0]+s*w*.3,b[1]);g.stroke()}}
 const N=17;for(let k=0;k<N;k++){const back=k<N/2,a=-Math.PI*(k%2?.02+.46*r():.52+.46*r()),L=H*(.30+.14*r()),dr=H*(.14+.16*r());let px=top[0],py=top[1];const st=46;
  for(let i=1;i<=st;i++){const t=i/st,x=top[0]+Math.cos(a)*L*t,y=top[1]+Math.sin(a)*L*.62*t+dr*t*t;const l0=cl((back?.12:.38)+.35*side*Math.cos(a)+.25*(1-t)+(r()-.5)*.2);g.strokeStyle=rgbS(m3(dark,lit,l0));g.lineWidth=mx(.8,H*.006*(1-t*.8));g.beginPath();g.moveTo(px,py);g.lineTo(x,y);g.stroke();
   const dx=x-px,dy=y-py,q=1/Math.hypot(dx,dy),nl=H*.115*Math.sin(Math.PI*mn(1,.12+t*.9))*(.8+.4*r());for(const s of[-1,1]){g.strokeStyle=rgbS(m3(dark,lit,cl(l0+(s<0?.16:-.1)+(r()-.5)*.25)),.95);g.lineWidth=mx(.7,H*.0042);g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+dx*q*nl*.5-s*dy*q*nl*.35,y+dy*q*nl*.5+s*dx*q*nl*.3,x+dx*q*nl*.7-s*dy*q*nl*.4,y+dy*q*nl*.6+s*dx*q*nl*.35+nl*.45);g.stroke()}px=x;py=y}}
 return c};
// city line: three rows of buildings with window grids, far to near
const cityOn=(g,C,Z,S,o)=>{const{W,H,f,hy,h}=S,L=S.L,r=rng(S.seed*13+9),dark=o.light=='night'?1:o.light=='sunset'||o.light=='dawn'?.5:o.light=='storm'?.35:0,z0=S.T.shore*1.12+30,sun=SX>=0?1:-1;
 if(dark){for(let j=0;j<hy;j++){const e=Math.exp(-(hy-j)/(H*.10))*dark*(dark==1?.075:.03);if(e<.0008)continue;for(let i=0;i<W;i++){const p=(j*W+i)*3,k=.6+.4*Math.exp(-pw((i/W-.5)/.4,2));C[p]+=e*k;C[p+1]+=e*.66*k;C[p+2]+=e*.36*k}}}
 [2.5,1.65,1].forEach((m,row)=>{const z=z0*m,s=f/z;g.clearRect(0,0,W,H);const by=hy+(h-3)*s;let x=-W*.02;while(x<W*1.02){const t=x/W-.5,down=Math.exp(-pw((t-.12*Math.sin(S.seed))/.24,2)),u=.0011*z0;const bw=(17+24*r())*u*s*m*.62,Hh=(22+50*r()+(r()>.45?170*down*(.35+.75*r()):0))*u*s*m*(row==2?.55:row==1?.85:1),y=by-Hh;
   const tone0=.5+.5*r(),warm=r();const alb=[mix(.20,.34,warm)*tone0,mix(.23,.28,warm)*tone0,mix(.28,.22,warm)*tone0],f1=alb.map((v,k)=>v*(L.amb[k]*.8+L.sun[k]*mx(0,-SZ*.5+.35)*.55)),f2=alb.map((v,k)=>v*(L.amb[k]*.6+L.sun[k]*.75));
   const face=(X,Y,w,hh)=>{const sd=w*.24,fx=sun>0?X:X+sd;g.fillStyle=rgbS(f1);g.fillRect(X,Y,w,hh);g.fillStyle=rgbS(f2);g.fillRect(sun>0?X+w-sd:X,Y,sd,hh);const c=mx(2.2,3.6*u*s*m*.8),rr=c*1.15,nx=Math.floor((w-sd)/c),ny=Math.floor(hh/rr),lit=dark*(.25+.5*r()),strip=r()>.7;
     for(let b=1;b<ny;b++){const all=strip&&r()<.7;for(let a=0;a<nx;a++){const q=r();let col;if(q<lit*(strip&&!all?.3:1)){const k=.35+.65*r();col=q<lit*.14?[.5*k,.68*k,.85*k]:[.95*k,.62*k,.27*k]}else col=f1.map((v,k)=>v*.45+L.hor[k]*(dark==1?.05:.14)*(.6+.6*r()));g.fillStyle=rgbS(col);g.fillRect(fx+a*c+c*.18,Y+b*rr-rr*.7,c*(strip?.98:.64),rr*.62)}}};
   const kind=r();if(kind>.72&&Hh>bw*2){face(x,y+Hh*.28,bw,Hh*.72);face(x+bw*.16,y+Hh*.1,bw*.68,Hh*.2);face(x+bw*.3,y,bw*.4,Hh*.12)}else face(x,y,bw,Hh);
   g.strokeStyle=g.fillStyle=rgbS(f1.map(v=>v*.8));if(kind<.2&&Hh>bw*2.2){g.lineWidth=mx(1,bw*.035);g.beginPath();g.moveTo(x+bw/2,y);g.lineTo(x+bw/2,y-Hh*.2);g.stroke();if(dark){g.fillStyle='rgba(255,70,50,.95)';g.beginPath();g.arc(x+bw/2,y-Hh*.2,mx(1.2,bw*.035),0,TAU);g.fill()}}else if(kind<.4){g.fillRect(x+bw*.2,y-bw*.1,bw*.25,bw*.11);g.fillRect(x+bw*.6,y-bw*.06,bw*.2,bw*.07)}else if(kind<.48){g.beginPath();g.moveTo(x,y+1);g.lineTo(x+bw/2,y-bw*.7);g.lineTo(x+bw,y+1);g.fill()}
   x+=bw*(1.0+.5*r()*(1-down))}
  blend(g,C,Z,W,H,z,S,0,0,W,H)})};
