import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const status=document.querySelector('#status');
const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
document.body.append(renderer.domElement);
renderer.domElement.title='Drag to rotate, scroll to zoom, right-drag to pan';
const scene=new T.Scene(),camera=new T.PerspectiveCamera(25,1,.01,40);
const orbit=new OrbitControls(camera,renderer.domElement);
orbit.minDistance=.45;orbit.maxDistance=12;
scene.add(new T.HemisphereLight(0xfffafa,0xe3d1bb,1.9));
function light(color,power,x,y,z){
 const l=new T.DirectionalLight(color,power);
 l.position.set(x,y,z);scene.add(l);
}
light(0xfff1db,1.85,-3,4,5);
light(0xe4f8ff,2.5,2,3,-3);
light(0xffeddf,.58,4,0,4);
const shadow=new T.Mesh(new T.PlaneGeometry(1.7,1.05),new T.ShaderMaterial({
 transparent:true,depthWrite:false,vertexShader:'varying vec2 st; void main(){st=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec2 st; void main(){gl_FragColor=vec4(.03,.05,.06,.58*pow(max(0.,1.-length(st-.5)*2.),1.6));}'
}));
shadow.rotation.x=-Math.PI/2;scene.add(shadow);
let mixer,current,paused=false,last=0;
function draw(){renderer.render(scene,camera)}
orbit.addEventListener('change',draw);
function pose(angle=0,close=false){
 const y=close?1.73:.97;
 const d=(close?1.65:5.18)*Math.max(1,(close?1.1:.69)/camera.aspect,innerHeight/Math.max(170,innerHeight-102));
 camera.position.set(d*Math.sin(angle),y+.04,d*Math.cos(angle));orbit.target.set(0,y,0);
 orbit.update();draw();
}
function resize(){
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.75));
 renderer.setSize(innerWidth,innerHeight);
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();pose();
}
window.onresize=resize;resize();
for(const [key,a] of Object.entries({front:0,side:Math.PI/2,back:Math.PI,face:0}))
 document.getElementById(key).onclick=()=>pose(a,key==='face');
const toggle=document.getElementById('toggle');
toggle.onclick=()=>{paused=!paused;toggle.textContent=paused?'Play':'Pause';};
function animate(now){
 if(!paused){mixer.update(Math.min(.1,(now-last)/1000));draw()}
 last=now;requestAnimationFrame(animate);
}
new GLTFLoader().parse(Uint8Array.from(atob(window.asset),c=>c.charCodeAt(0)).buffer,'',g=>{
 scene.add(g.scene);
 mixer=new T.AnimationMixer(g.scene);
 const buttons=document.querySelectorAll('nav button:not(#toggle)');
 for(const button of buttons){
  const clip=T.AnimationClip.findByName(g.animations,button.textContent);
  button.onclick=()=>{
   if(paused)toggle.click();
   const action=mixer.clipAction(clip);
   if(current!==action){
    current?.fadeOut(.18);action.reset().fadeIn(current?.18:0).play();current=action;
   }
   for(const b of buttons)b.setAttribute('aria-pressed',button===b);
   document.body.dataset.motion=clip.name;
  };
 }
 buttons[0].click();status.remove();draw();
 document.body.dataset.ready=renderer.info.render.triangles;
 requestAnimationFrame(animate);
},e=>{console.error(e);status.textContent='Unable to load Durgan.'});
