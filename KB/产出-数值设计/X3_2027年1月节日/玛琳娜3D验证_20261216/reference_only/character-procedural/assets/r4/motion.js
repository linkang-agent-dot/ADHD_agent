// The verified R4 exporter uses dense accessors, parent-first joints and uniform sample times.
function attachRig(buffer, state) {
  const jsonSize = new DataView(buffer).getUint32(12, true);
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,jsonSize)));
  function read(index) {
    const a = doc.accessors[index], view = doc.bufferViews[a.bufferView];
    const Type = a.componentType === 5123 ? Uint16Array : Float32Array;
    return new Type(buffer,28+jsonSize+(view.byteOffset||0)+(a.byteOffset||0),
      a.count*({SCALAR:1,VEC3:3,VEC4:4,MAT4:16})[a.type]);
  }
  // Mesh in the turntable is ordered by piece. GLB primitives are grouped by material.
  const parts = [];
  for (const prim of doc.meshes[0].primitives) {
    const attr = prim.attributes;
    const j = read(attr.JOINTS_0), w = read(attr.WEIGHTS_0), p = read(attr.POSITION);
    for (const piece of prim.extras.pieces) parts[piece.order] = {piece,j,w,p};
  }
  const joints = new Uint16Array(4*state.vertices), weights = new Float32Array(joints.length);
  const ranges = new Map();
  let offset = 0;
  for (const {piece,j,w,p} of parts) {
    ranges.set(piece.name,{offset,count:piece.vertices});
    const start = piece.startVertex, end = start+piece.vertices;
    for (let k=0; k<piece.vertices*3; k++)
      if (Math.abs(p[3*start+k]-state.pos[3*offset+k]) > .000027) throw Error('Vertex mismatch');
    joints.set(j.subarray(4*start,4*end),4*offset);
    weights.set(w.subarray(4*start,4*end),4*offset);
    offset += piece.vertices;
  }
  if (offset !== state.vertices) throw Error('Invalid skin size');
  gl.bindVertexArray(state.vao);
  for (const [loc, array, type] of [[3,joints,gl.UNSIGNED_SHORT],[4,weights,gl.FLOAT]]) {
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER,array,gl.STATIC_DRAW);
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc,4,type,false,0,0);
  }
  gl.bindVertexArray(null);
  const skin = doc.skins[0], inverse = read(skin.inverseBindMatrices);
  const nodes = skin.joints.map(i=>doc.nodes[i]), parent = new Int16Array(nodes.length).fill(-1);
  nodes.forEach((n,i)=>(n.children||[]).forEach(c=>parent[c]=i));
  const clips = new Map();
  for (const clip of doc.animations) {
    const times = read(clip.samplers[0].input);
    const tracks = clip.channels.map(({target,sampler})=>({
      id:target.node, rot:target.path==='rotation', values:read(clip.samplers[sampler].output)
    }));
    clips.set(clip.name,{tracks,duration:times[times.length-1],last:times.length-1});
  }
  const palette = new Float32Array(nodes.length*16);
  const q = nodes.map(()=>[0,0,0,1]), world = [];
  function sample(name, fraction) {
    const {tracks,last} = clips.get(name), frame = fraction*last;
    const i = Math.min(last-1,Math.floor(frame)), f = frame-i;
    for (const a of q) { a[0]=a[1]=a[2]=0; a[3]=1; }
    const root = [0,0,0];
    for (const {id,rot,values} of tracks) {
      const v = rot ? q[id] : root;
      for (let k=0;k<v.length;k++) {
        const j = i*v.length+k;
        v[k] = values[j]*(1-f)+values[j+v.length]*f;
      }
    }
    for (let k=0; k<nodes.length; k++) {
      const [x,y,z,w] = q[k], a = 2/(x*x+y*y+z*z+w*w);
      const t = k ? nodes[k].translation : root;
      const local = [1-a*(y*y+z*z),a*(x*y+z*w),a*(x*z-y*w),0,
        a*(x*y-z*w),1-a*(x*x+z*z),a*(y*z+x*w),0,
        a*(x*z+y*w),a*(y*z-x*w),1-a*(x*x+y*y),0,t[0],t[1],t[2],1];
      world[k] = parent[k]<0 ? local : mat4Mul(world[parent[k]],local);
      palette.set(mat4Mul(world[k],inverse.subarray(16*k,16*k+16)),16*k);
    }
    return palette;
  }
  return {clips,sample,fabric:makeFabric(state,ranges,joints,weights,clips,sample)};
}

const play = document.getElementById('motionPlay'), timeline = document.getElementById('motionSeek');
const speed = document.getElementById('motionSpeed');
const buttons = Array.from(document.querySelectorAll('[data-clip]'));
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
let motion = 'Hop', playing = !reduced, fraction = reduced ? .41 : 0, loadingRig = false;
const clothButton=document.getElementById('clothToggle'), windButton=document.getElementById('clothWind');
let clothOn=true, windOn=true;
clothButton.onclick=()=>{clothOn=!clothOn; updateControls(); renderGL();};
windButton.onclick=()=>{
  windOn=!windOn;
  if (!playing) glState.rig.fabric.reset();
  updateControls(); renderGL();
};
let lastStage = 0, savedView;
function updateControls() {
  const enabled = !!(motion && glState?.rig && requested==='R4');
  for (const el of [play,timeline,speed]) el.disabled = !enabled;
  clothButton.disabled=!enabled;
  windButton.disabled=!enabled || !clothOn;
  for (const [el,label,on] of [[clothButton,'物理布料',enabled && clothOn],[windButton,'侧风',enabled && windOn && clothOn]]) {
    el.textContent=label+' · '+(on?'开':'关');
    el.setAttribute('aria-pressed',String(on));
    el.classList.toggle('btn-primary',on);
  }
  play.textContent = playing && enabled ? '暂停' : '播放';
  for (const el of buttons) {
    const active = el.dataset.clip === motion && requested==='R4';
    el.classList.toggle('btn-primary',active);
    el.setAttribute('aria-pressed', String(active));
  }
  timeline.value = Math.round(fraction*1000);
}
function fullView() {
  stopSpin();
  yaw = 0; pitch = .035; targetX = 0; targetY = .89; dist = 3.12;
}
async function prepareRig() {
  const state = models.get('R4');
  if (!state || state.rig || loadingRig || current!==9 || requested!=='R4') return;
  loadingRig = true;
  modelTag.textContent = '加载动作中';
  try {
    const res = await fetch('assets/mika-motion.glb');
    if (!res.ok) throw Error('Motion GLB');
    state.rig = attachRig(await res.arrayBuffer(),state);
    if (requested==='R4') modelTag.textContent = 'R4 · 连袖版';
  } catch (error) {
    console.warn(error);
    if (requested==='R4') modelTag.textContent = '动作未加载，点动作重试';
  } finally {
    loadingRig = false;
    updateControls();
    renderGL();
  }
}
function motionStage() {
  if (current===1 && lastStage===9) savedView = [yaw,pitch,dist,targetX,targetY];
  if (current===9) {
    if (savedView) {
      [yaw,pitch,dist,targetX,targetY] = savedView;
      savedView = null;
    } else if (lastStage!==9 && !models.get('R4')?.rig) fullView();
    updateControls();
    prepareRig();
  }
  lastStage = current;
}
buttons.forEach(el=>el.onclick=async()=>{
  if (requested!=='R4' || !models.get('R4')) await selectModel('R4');
  if (requested!=='R4') return;
  motion = el.dataset.clip;
  glState.rig?.fabric.reset();
  playing = !!motion;
  fraction = 0;
  if (motion && dist<2.5 && targetY>1.3) fullView();
  updateControls();
  prepareRig();
  renderGL();
});
play.onclick = ()=>{ playing = !playing; updateControls(); };
timeline.oninput = ()=>{
  playing = false;
  glState.rig?.fabric.reset();
  fraction = timeline.valueAsNumber / 1000;
  updateControls();
  renderGL();
};
// Draw two soft contact patches on the Y=0 plane. The soles lift independently.
let floorProgram;
function contactShadows(mvp, bones) {
  if (!floorProgram) {
    floorProgram = makeProgram(`#version 300 es
      uniform mat4 viewProjection;
      out vec2 floorXZ;
      void main() {
        floorXZ=vec2((gl_VertexID&1)==0 ? -0.65 : 0.65,gl_VertexID<2 ? -0.65 : 0.65);
        gl_Position=viewProjection*vec4(floorXZ.x,0.,floorXZ.y,1.);
      }`,`#version 300 es
      precision highp float;
      in vec2 floorXZ;
      uniform vec3 soles[2];
      out vec4 color;
      void main(){
        float shade=0.;
        for(int i=0;i<2;i++){
          float h=max(0.,soles[i].y);
          vec2 delta=(floorXZ-soles[i].xz)/(vec2(.085,.17)+h*.45);
          shade+=exp(-dot(delta,delta))*.32/(1.+18.*h);
        }
        color=vec4(.12,.19,.30,shade);
      }`);
  }
  gl.useProgram(floorProgram);
  gl.uniformMatrix4fv(gl.getUniformLocation(floorProgram,'viewProjection'),false,mvp);
  const feet = [skinPoint(bones,9,.07,0,.062),skinPoint(bones,33,-.07,0,.062)];
  gl.uniform3fv(gl.getUniformLocation(floorProgram,'soles[0]'),feet.flat());
  gl.disable(gl.CULL_FACE);
  gl.depthMask(false);
  gl.enable(gl.BLEND);
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
  gl.disable(gl.BLEND);
  gl.depthMask(true);
  gl.enable(gl.CULL_FACE);
}
function skinPoint(bones,id,x,y,z) {
  const k = id*16;
  return [k,k+1,k+2].map(i=>bones[i]*x+bones[i+4]*y+bones[i+8]*z+bones[i+12]);
}
let previousTime;
function tick(now) {
  const dt = Math.min(.08,(now-(previousTime||now))/1000);
  previousTime = now;
  if (current===9 && glState && !document.hidden && lightbox.hidden && overviewPanel.hidden) {
    const moving = playing && motion && glState.rig && requested==='R4';
    if (moving) {
      if (!clothOn) glState.rig.fabric.reset();
      fraction = (fraction + dt*Number(speed.value)/glState.rig.clips.get(motion).duration)%1;
      timeline.value = Math.round(1000*fraction);
    }
    if (autoSpin) yaw += .48*dt;
    if (moving || autoSpin) renderGL();
  }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
