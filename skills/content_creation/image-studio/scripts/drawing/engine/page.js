// Runs in the browser page: draws the job and gives the picture back.
(async()=>{const F=JOB.files,put=(p,b)=>fetch(p,{method:'POST',body:b}),say=document.getElementById('say');
 const eng=new Function(['core','land','plants','solid','compose','extra','scene'].map(k=>F[k]).join('\n')+'\nreturn drawScene')();
 const src={land:F.core+F.land,solid:F.core+F.solid.split('// ---- page side')[0]},png=c=>c.convertToBlob?c.convertToBlob({type:'image/png'}):new Promise(k=>c.toBlob(k,'image/png'));let out;const t=performance.now();
 try{const r=await eng(JOB.scene,JOB.objects,src,JOB.workers,JOB.mode,null,{layers:JOB.layers,limit:JOB.limit});const all={'':r.canvas,...r.layers};
  for(const k in all){const b=await png(all[k]);if(JOB.back)await put('png/'+(k||'main'),b);else{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=JOB.name+(k?'-'+k:'')+'.png';a.textContent='Save '+a.download;a.id='save'+k;const i=document.createElement('img');i.src=a.href;i.style.cssText='display:block;max-width:100%';document.body.append(a,i)}}
  out={ok:1,w:r.canvas.width,h:r.canvas.height,notes:r.notes,slow:r.slow,layers:Object.keys(r.layers),s:(performance.now()-t)/1000}}
 catch(e){out={ok:0,error:String(e.message||e)}}
 document.title=out.ok?'done':'error';say.textContent=out.ok?`Drawn in ${out.s.toFixed(1)} s. `+out.notes.join(' '):out.error;if(JOB.back)await put('done',JSON.stringify(out))})();
