let spray=[],mark=V(),oldH=-1
for(let i=0;i<45;i++){
 let m=new T.MeshBasicMaterial({color:[0xffc570,0xfff9bd,0xff8f33][i%3],transparent:true,depthWrite:false,blending:T.AdditiveBlending})
 let ray=mesh(box,m,0,0,0,scene);ray.visible=false
 let a=i*2.4,e=rand()*.6+.36
 spray.push({ray,v:V(cos(a)*e,sin(a)*e,rand()*.55-.18),l:rand()*.145+.05})}
let flash=new T.Sprite(new T.SpriteMaterial({map:glow,color:0xffe8a5,blending:T.AdditiveBlending,transparent:true,depthWrite:false}));scene.add(flash)
function hitFX(h,c,home){
 let elapsed=h-c,contact=bat.position.clone().addScaledVector(gripAxis.value,.482);contact.z+=.068
 if(h>=0){
 if(elapsed<0||oldH<c||oldH>h)mark.copy(contact)
 if(elapsed>=0&&oldH<c){tone(1100,.11);tone(180,.29);setTimeout(()=>tone(560,.3),220)}
 ball.visible=h>.86&&elapsed<.72;ball.scale.setScalar(1)
 let f=clamp((h-.86)/1.12)
 if(elapsed<0){ball.position.copy(home).lerp(mark,f);ball.position.y+=.27*sin(pi*f)}
 else{let r=elapsed*.46+Math.max(0,elapsed-.165)*1.72;ball.position.copy(mark).addScaledVector(V(.51,1.32,1.28),r);ball.position.y-=r*r*.22}
 ball.rotation.x=h*8}
 oldH=h
 let e=clamp(elapsed/.57),on=elapsed>=0&&e<1
 flash.visible=on;flash.position.copy(mark);flash.scale.setScalar(.38+.65*e);flash.material.opacity=.92*(1-e)**3
 for(let {ray,v,l} of spray){ray.visible=on;if(!on)continue
 ray.position.copy(mark).addScaledVector(v,.085+.73*(1-(1-e)**2));ray.position.y-=.19*e*e
 ray.quaternion.setFromUnitVectors(V(0,1,0),v.clone().normalize());ray.scale.set(.006*(1-e),l*(1-e),.004);ray.material.opacity=(1-e)**1.2}
 $('fx').style.opacity=pulse(h,2.26,2.48,3.39,3.79)
}
