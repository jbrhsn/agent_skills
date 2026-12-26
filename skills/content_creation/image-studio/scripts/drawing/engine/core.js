// Shared maths: seeded random, noise, colour. Runs in the page and in every worker.
const TAU=Math.PI*2,mx=Math.max,mn=Math.min,pw=Math.pow,ab=Math.abs;
const mix=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const m3=(a,b,t)=>[mix(a[0],b[0],t),mix(a[1],b[1],t),mix(a[2],b[2],t)];
const nrm=v=>{const l=Math.hypot(v[0],v[1],v[2])||1;return[v[0]/l,v[1]/l,v[2]/l]};
const rng=s=>()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const NT=new Float32Array(65536);
const seedNoise=s=>{const r=rng(s*7919+13);for(let i=0;i<65536;i++)NT[i]=r()};
const noise=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);const u=i&255,v=(i+1)&255,p=(j&255)<<8,q=((j+1)&255)<<8,a=NT[u|p],c=NT[u|q];const t=a+(NT[v|p]-a)*f;return t+(c+(NT[v|q]-c)*f-t)*g};
const fbm=(x,y,o)=>{let a=.5,s=0;for(let k=0;k<o;k++){s+=a*noise(x,y);a*=.5;const q=1.6*x+1.2*y;y=-1.2*x+1.6*y+17.3;x=q+31.7}return s};
// 3D noise from 2D slices of the same table
const noise3=(x,y,z)=>{const k=Math.floor(z);let f=z-k;f=f*f*(3-2*f);const a=noise(x+k*37.3,y+k*17.7);return a+(noise(x+(k+1)*37.3,y+(k+1)*17.7)-a)*f};
const fbm3=(x,y,z,o)=>{let a=.5,s=0;for(let i=0;i<o;i++){s+=a*noise3(x,y,z);a*=.5;x=x*2.03+11.1;y=y*2.03+5.3;z=z*2.03+7.7}return s};
const hash2=(i,j)=>NT[(i&255)|((j&255)<<8)];
const lin=h=>{h=h.replace('#','');if(h.length==3)h=[...h].map(c=>c+c).join('');return[0,2,4].map(i=>pw(parseInt(h.slice(i,i+2),16)/255,2.2))};
// Filmic tone curve through a table: pow is slow
const TN=new Float32Array(4097);for(let i=0;i<=4096;i++){const x=pw(i/4096,2)*12;TN[i]=pw(cl((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)),1/2.2)*255}
const tone=x=>{x=Math.sqrt(mx(0,x)/12)*4096;if(x>=4096)return 255;const i=x|0;return TN[i]+(TN[i+1]-TN[i])*(x-i)};
