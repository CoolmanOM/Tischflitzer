const f=require('fs'),S=new Function(f.readFileSync('src/sim.js','utf8')+';return SIM')();S.use(0);const t=S.track;
f.writeFileSync('bl/kueche.json',JSON.stringify({N:t.N,HALF:S.HALF,TABLE:S.TABLE,START:S.START,pts:t.pts.map(q=>[q.x,q.y,q.z,q.h,q.tb,q.sl,+q.rl,+q.rr]),PROPS:S.PROPS,CUBES:S.CUBES,RAMPS:S.RAMPS,PADS:S.PADS}));
console.log(t.N,S.PROPS.length,S.CUBES.length,S.PROPS.map(p=>p[0]+'@'+p[1].toFixed(0)+','+p[2].toFixed(0)+' r'+p[3].toFixed(1)).join(' '));
