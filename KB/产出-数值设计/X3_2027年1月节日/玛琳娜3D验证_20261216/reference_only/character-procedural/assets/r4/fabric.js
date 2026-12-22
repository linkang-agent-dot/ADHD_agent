// XPBD on the stitched R4 garment. Positions are in metres in the same world
// frame as the bone palette. Linings and trim inherit the outer fabric's field.
function makeFabric(state,ranges,joints,weights,clips,sample) {
  const {pos,idx,vertices}=state, h=1/120, hh=h*h;
  const particles=[], edges=[], bindings=new Map();
  const origin=(name,n)=>{
    const r=ranges.get(name);
    if (!r || r.count!==n) throw Error('Unexpected garment layout: '+name);
    return r.offset;
  };
  const bind=(v,a,b=a,t=0)=>bindings.set(v,[a,b,t]);
  const coat=origin('Jacket / sewn body and sleeves',512);
  const hem=origin('Jacket / ribbed hem',60);
  const skirt=origin('Skirt / knife pleats',110);
  const tie=origin('Skirt / long side tie',20);
  // Horizontal and vertical stretch, diagonal shear, second-neighbour bending.
  function grid(kind,rows,cols,closed,vertex,limits,stiffness) {
    const first=particles.length;
    const id=(r,c)=>first+r*cols+(c+cols)%cols;
    for (let r=0;r<rows;r++) for (let c=0;c<cols;c++) {
      const v=vertex(r,c), limit=limits[r]*.001;
      particles.push({kind,v,limit,m:limit?1:0,k:stiffness[r]});
      bind(v,id(r,c));
    }
    for (let r=0;r<rows;r++) for (let c=0;c<cols;c++) {
      const a=id(r,c);
      function link(dr,dc,compliance) {
        if (r+dr>=rows || (!closed && (c+dc<0 || c+dc>=cols))) return;
        const b=id(r+dr,c+dc);
        if (particles[a].m+particles[b].m===0) return;
        edges.push({a,b,alpha:compliance/hh,lambda:0,length:0});
      }
      link(0,1,.000003); link(1,0,.000004);
      link(1,1,.000042); link(1,-1,.000042);
      link(0,2,.00019); link(2,0,.00029);
    }
    return id;
  }
  // The first five surviving outer rows precede the armhole cut. The ribbing
  // has its own lower edge, with a common displacement at the sewn upper edge.
  const body=grid('coat',6,15,false,(r,c)=>r?coat+(r-1)*15+c:hem+c,
    [63,55,38,19,6,0],[73,93,135,260,580,0]);
  for (let r=0;r<5;r++) for(let c=0;c<15;c++) bind(coat+93+r*15+c,body(r+1,c));
  for (let i=0;i<60;i++) bind(hem+i,body(Math.floor(i/15)%2,i%15));
  for (const [s,c] of [['L',14],['R',0]]) {
    const zip=origin(s+' / zipper',27), welt=origin(s+' / side welt',12);
    for(let i=0;i<18;i++) bind(zip+i,body(Math.floor(i/3),c));
    for(let i=0;i<12;i++) {
      const row=2+Math.floor(i/4);
      bind(welt+i,body(row,c?10:4),body(row,c?11:3),.5);
    }
    // The cap, cuff and cinched rings remain on the rig.
    const start=coat+(s==='L'?228:370);
    grid('sleeve',14,10,true,(r,k)=>start+r*10+k,
      [0,0,3,6,9,9,4,0,0,5,10,8,2,0],
      [0,0,1300,950,720,700,1200,0,0,1100,675,800,1400,0]);
  }
  const pull=origin('L / zipper pull',8);
  for(let i=0;i<8;i++) bind(pull+i,body(0,14));
  const pleat=grid('skirt',3,36,true,(r,c)=>skirt+r*36+c,[0,4,24],[0,740,245]);
  const ribbon=grid('tie',5,2,false,(r,c)=>tie+r*2+c,[0,36,85,116,126],[0,88,54,42,40]);
  for(let i=0;i<10;i++) bind(tie+10+i,ribbon(i>>1,i%2));
  // Map both layers and fastenings to the same cylindrical skirt coordinates.
  const followers=['Skirt / asymmetric wrap','Skirt / crossover','Skirt / ticket pocket',
    'Skirt / red stitch','Skirt / pull tab','Pull tab / stud','Skirt / scarlet cord','Belt / diagonal'];
  for(const name of followers) {
    const {offset,count}=ranges.get(name);
    for(let v=offset;v<offset+count;v++) {
      const col=(Math.atan2(pos[3*v]*.76,pos[3*v+2]-.021)*18/Math.PI+36)%36;
      const c=Math.floor(col), u=col-c;
      const height=r=>pos[3*(skirt+36*r+c)+1]*(1-u)+pos[3*(skirt+36*r+(c+1)%36)+1]*u;
      const y=pos[3*v+1], row=y>height(1)?0:1;
      const mix=Math.min(1,Math.max(0,(height(row)-y)/(height(row)-height(row+1))));
      bindings.set(v,[pleat(row,c),pleat(row,c+1),u,pleat(row+1,c),pleat(row+1,c+1),mix]);
    }
  }
  const count=particles.length, vec=()=>new Float64Array(3*count);
  const goal=vec(), prevGoal=vec(), delta=vec(), velocity=vec(), prevTravel=vec(), x=vec();
  const displacement=new Float32Array(vertices*3), normalChange=new Float32Array(vertices*3);
  const baseline=new Float32Array(vertices*3), deformed=new Float32Array(vertices*3);
  const affected=[], faces=[];
  for(let t=0;t<idx.length;t+=3) {
    if(bindings.has(idx[t])||bindings.has(idx[t+1])||bindings.has(idx[t+2]))
      faces.push(idx[t],idx[t+1],idx[t+2]);
  }
  for(const v of new Set(faces)) affected.push(v);
  gl.bindVertexArray(state.vao);
  function stream(location,array) {
    const buffer=gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    gl.bufferData(gl.ARRAY_BUFFER,array.byteLength,gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(location);
    gl.vertexAttribPointer(location,3,gl.FLOAT,false,0,0);
    return buffer;
  }
  const dp=stream(5,displacement), dn=stream(6,normalChange);
  gl.bindVertexArray(null);
  function skin(palette,v,out,o) {
    const a=pos[v*3],b=pos[v*3+1],c=pos[v*3+2];
    let px=0,py=0,pz=0;
    for(let i=v*4;i<v*4+4;i++) {
      const w=weights[i], j=joints[i]*16;
      if(!w) continue;
      px+=w*(palette[j]*a+palette[j+4]*b+palette[j+8]*c+palette[j+12]);
      py+=w*(palette[j+1]*a+palette[j+5]*b+palette[j+9]*c+palette[j+13]);
      pz+=w*(palette[j+2]*a+palette[j+6]*b+palette[j+10]*c+palette[j+14]);
    }
    out[o]=px; out[o+1]=py; out[o+2]=pz;
  }
  function targets(palette) {
    for(let i=0;i<count;i++) skin(palette,particles[i].v,goal,3*i);
  }
  // Kinematic collision capsules use the moving thigh and arm centre lines.
  function capsules(bones) {
    const legs=[],arms=[];
    for(const sign of [1,-1]) {
      const leg=sign>0?7:31, arm=sign>0?12:36;
      const point=(id,x,y,z)=>skinPoint(bones,id,sign*x,y,z);
      legs.push([point(leg,.086,.953,.017),point(leg,.069,.567,.011),.089]);
      const elbow=point(arm,.365,1.321,.004);
      arms.push([point(arm,.16,1.321,.004),elbow,.043],
                [elbow,point(arm+1,.58,1.321,.004),.032]);
    }
    return {legs,arms};
  }
  function contact(i,cap,pad) {
    const [a,b,r]=cap, dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2];
    const px=x[i]-a[0],py=x[i+1]-a[1],pz=x[i+2]-a[2];
    const t=Math.min(1,Math.max(0,(px*dx+py*dy+pz*dz)/(dx*dx+dy*dy+dz*dz)));
    const nx=px-dx*t,ny=py-dy*t,nz=pz-dz*t, d2=nx*nx+ny*ny+nz*nz;
    if(d2>=(r+pad)*(r+pad))return;
    const f=(r+pad)/Math.sqrt(d2+1e-14)-1;
    x[i]+=nx*f; x[i+1]+=ny*f; x[i+2]+=nz*f;
  }
  function solve(bones,time,wind) {
    const {legs,arms}=capsules(bones);
    const breeze=wind ? -8-6*Math.sin(time*5.2)-2*Math.sin(11.3*time) : 0;
    for(let a=0;a<count;a++) {
      const i=a*3, p=particles[a], light=p.kind==='tie', stiff=p.kind==='sleeve';
      for(let k=i;k<i+3;k++) {
        const travel=goal[k]-prevGoal[k];
        const inertia=(prevTravel[k]-travel)*(light?.94:stiff?.38:.72);
        const force=k===i?breeze*(light?1.25:1):k===i+1?(light?-9.81:-4.8):-.38*breeze;
        x[k]=goal[k]+p.m*(delta[k]+velocity[k]*(light?.956:.92)+inertia+hh*(force-p.k*delta[k]));
        prevTravel[k]=travel;
      }
    }
    // Rest lengths follow the tailored, skinned pattern to preserve elbow folds.
    for(const e of edges) {
      const a=e.a*3,b=e.b*3,dx=goal[a]-goal[b],dy=goal[a+1]-goal[b+1],dz=goal[a+2]-goal[b+2];
      e.length=Math.sqrt(dx*dx+dy*dy+dz*dz);
      e.lambda=0;
    }
    for(let pass=0;pass<4;pass++) {
      for(const e of edges) {
        const a=e.a*3,b=e.b*3,wa=particles[e.a].m,wb=particles[e.b].m;
        const dx=x[a]-x[b],dy=x[a+1]-x[b+1],dz=x[a+2]-x[b+2];
        const len=Math.sqrt(dx*dx+dy*dy+dz*dz+1e-16);
        const dl=(e.length-len-e.alpha*e.lambda)/(wa+wb+e.alpha);
        e.lambda+=dl;
        const fa=dl*wa/len,fb=dl*wb/len;
        x[a]+=dx*fa; x[a+1]+=dy*fa; x[a+2]+=dz*fa;
        x[b]-=dx*fb; x[b+1]-=dy*fb; x[b+2]-=dz*fb;
      }
      for(let a=0;a<count;a++) {
        const p=particles[a],i=3*a;
        if(!p.m)continue;
        if(p.kind==='sleeve') {
          for(const cap of arms)contact(i,cap,.005);
        } else {
          for(const cap of legs)contact(i,cap,p.kind==='coat'?.029:.003);
          if(p.kind==='coat')for(const cap of arms)contact(i,cap,.042);
        }
        // Preserve the pattern's side clearance over the skirt and thigh.
        // The two plackets sit especially close to the raised wrap seam.
        const side=pos[3*p.v];
        if(p.kind==='coat' && Math.abs(side)>.135) {
          const sign=Math.sign(side);
          const margin=Math.abs(side)>.2?.003:.001;
          if(sign*(x[i]-goal[i]) < -margin) x[i]=goal[i]-sign*margin;
        }
        if(p.kind==='skirt' && Math.abs(side)>.105) {
          const sign=Math.sign(side);
          if(sign*(x[i]-goal[i])<-.003) x[i]=goal[i]-sign*.003;
          x[i]=goal[i]+sign*Math.min(.009,sign*(x[i]-goal[i]));
        }
        if(p.kind==='tie' && a<ribbon(2,0)) {
          const seam=3*body(1,0);
          for(let k=0;k<3;k++)x[i+k]=goal[i+k]+.84*(x[seam+k]-goal[seam+k]);
        }
        // A maximum excursion around the animated lining guards small details.
        const dx=x[i]-goal[i],dy=x[i+1]-goal[i+1],dz=x[i+2]-goal[i+2];
        const d2=dx*dx+dy*dy+dz*dz;
        if(d2>p.limit*p.limit) {
          const s=p.limit/Math.sqrt(d2);
          x[i]=goal[i]+s*dx; x[i+1]=goal[i+1]+s*dy; x[i+2]=goal[i+2]+s*dz;
        }
      }
    }
    for(let i=0;i<x.length;i++) {
      const d=x[i]-goal[i];
      velocity[i]=d-delta[i]; delta[i]=d;
    }
    prevGoal.set(goal);
  }
  // Area-weighted change in the local tangent plane, added to the authored normals.
  const normals0=new Float32Array(3*vertices),normals1=new Float32Array(3*vertices);
  function accumulate(v,n) {
    n.fill(0);
    for(let t=0;t<faces.length;t+=3) {
      const a=3*faces[t],b=3*faces[t+1],c=3*faces[t+2];
      const u=v[b]-v[a],w=v[b+1]-v[a+1],z=v[b+2]-v[a+2];
      const d=v[c]-v[a],e=v[c+1]-v[a+1],f=v[c+2]-v[a+2];
      const nx=w*f-z*e,ny=z*d-u*f,nz=u*e-w*d;
      for(let j=t;j<t+3;j++){
        const i=3*faces[j]; n[i]+=nx; n[i+1]+=ny; n[i+2]+=nz;
      }
    }
  }
  function upload(bones) {
    for(const [v,[a,b,t,c,d,u]] of bindings) {
      for(let k=0;k<3;k++) {
        let off=(1-t)*delta[a*3+k]+t*delta[b*3+k];
        if(u!==undefined) off=(1-u)*off+u*((1-t)*delta[c*3+k]+t*delta[d*3+k]);
        displacement[v*3+k]=off;
      }
    }
    for(const v of affected) {
      skin(bones,v,baseline,v*3);
      for(let i=3*v;i<3*v+3;i++) deformed[i]=baseline[i]+displacement[i];
    }
    accumulate(baseline,normals0); accumulate(deformed,normals1);
    for(const v of affected) {
      const i=v*3, n=normals0, m=normals1;
      const a=Math.hypot(n[i],n[i+1],n[i+2]), b=Math.hypot(m[i],m[i+1],m[i+2]);
      for(let j=i;j<i+3;j++)normalChange[j]=Math.min(a,b)>1e-9?m[j]/b-n[j]/a:0;
    }
    gl.bindBuffer(gl.ARRAY_BUFFER,dp); gl.bufferSubData(gl.ARRAY_BUFFER,0,displacement);
    gl.bindBuffer(gl.ARRAY_BUFFER,dn); gl.bufferSubData(gl.ARRAY_BUFFER,0,normalChange);
  }
  let clip='',last=0,acc=0,clock=0;
  function reset(){clip='';}
  function advance(name,fraction,wind) {
    const duration=clips.get(name).duration;
    let dt=(fraction-last)*duration;
    if(dt<-.5*duration) dt+=duration;
    if(clip===name && !dt)return;
    if(clip!==name || dt<0 || dt>.15) {
      clip=name; delta.fill(0); velocity.fill(0); prevTravel.fill(0);
      dt=fraction===0?0:Math.min(.48,fraction*duration);
      clock=fraction*duration-dt; acc=0;
      targets(sample(name,Math.max(0,clock/duration)));
      prevGoal.set(goal);
    }
    last=fraction; acc+=dt;
    while(acc>=h-1e-9) {
      clock+=h; acc-=h;
      const bones=sample(name,(clock%duration)/duration);
      targets(bones);
      solve(bones,clock,wind);
    }
    upload(sample(name,fraction));
  }
  return {advance,reset};
}

