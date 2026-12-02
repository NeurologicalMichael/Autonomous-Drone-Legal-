import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const mount=document.querySelector('#viewport');
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setClearColor(0xe9edf0);
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;mount.appendChild(renderer.domElement);
const scene=new THREE.Scene();const pmrem=new THREE.PMREMGenerator(renderer);
scene.environment=pmrem.fromScene(new RoomEnvironment(),.04).texture;
const camera=new THREE.PerspectiveCamera(40,1,.001,20);camera.position.set(.55,.40,-.6);
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.target.set(0,.025,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x777e87,1.3));
const key=new THREE.DirectionalLight(0xffffff,2.3);key.position.set(.3,.7,-.4);scene.add(key);
const rim=new THREE.DirectionalLight(0xffffff,1.3);rim.position.set(-.4,.3,.5);scene.add(rim);
const grid=new THREE.GridHelper(.8,16,0xb4bfc7,0xd2d9de);grid.position.y=-.009;scene.add(grid);
let model,selected,helper;const groups=[];const meta=new Map(window.__CAD.components.map(r=>[r.id,r]));
const ray=new THREE.Raycaster();const pointer=new THREE.Vector2();
const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function bounds(object=model){const box=new THREE.Box3();object?.updateWorldMatrix(true,true);object?.traverseVisible(o=>{if(o.isMesh){o.geometry.computeBoundingBox();box.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld));}});return box;}
let view='iso';
function fit(which=view,object=model){if(!object)return;view=which;const b=bounds(object);if(b.isEmpty())return;
 const center=b.getCenter(new THREE.Vector3());const size=b.getSize(new THREE.Vector3());const radius=size.length()/2;
 const distance=radius/Math.sin(THREE.MathUtils.degToRad(camera.fov/2))*1.14*Math.max(1,1/camera.aspect);
 const dirs={iso:[1.1,.82,-1.3],top:[0,1,.00001],front:[0,.05,-1],right:[1,.07,0],bottom:[0,-1,.00001]};
 controls.target.copy(center);camera.position.copy(center).add(new THREE.Vector3(...dirs[which]).normalize().multiplyScalar(distance));
 camera.up.set(0,1,0);if(which==='top')camera.up.set(0,0,-1);if(which==='bottom')camera.up.set(0,0,1);controls.update();}
function select(group){selected=group;const r=meta.get(group.userData.id);if(!r)return;
 if(helper)scene.remove(helper);helper=new THREE.BoxHelper(group,0xde6f2b);scene.add(helper);
 document.querySelector('#details').innerHTML=`<div class="eyebrow">COMPONENT</div><h2>${escape(r.label)}</h2><span class="pill">${escape(r.kind)}</span><p class="status">${escape(r.status.replaceAll('_',' '))}</p>${r.logical_connection?`<h3>Connection</h3><p>${escape(r.logical_connection)}</p>`:''}<h3>Source</h3><p>${escape(r.source)}</p>${r.assumptions?`<h3>Fit / verification</h3><p>${escape(r.assumptions)}</p>`:''}${r.route_length_mm?`<h3>Wire route</h3><p>${r.route_length_mm.toFixed(1)} mm centerline · Ø${r.wire_od_mm} mm<br>Smallest modeled bend: ${r.route_min_bend_radius_mm.toFixed(1)} mm</p>`:''}<button id="focus">Focus component</button><p class="muted">No hardware models were resized to fit. Commercial module pin order and physical fit still require verification.</p>`;
 document.querySelector('#focus').onclick=()=>fit('iso',group);
 document.querySelectorAll('.component').forEach(el=>el.classList.toggle('active',el.dataset.id===r.id));}
let filter='all';
function list(){const q=document.querySelector('#search').value.toLowerCase();const rows=groups.filter(g=>{const r=meta.get(g.userData.id);return (filter==='all'||filter==='wires'&&r.kind==='wire'||filter==='prints'&&(r.kind==='printed'||r.kind==='frame')||filter==='electronics'&&['electronics','detail','connector'].includes(r.kind))&&(r.label+' '+r.id).toLowerCase().includes(q);});
 document.querySelector('#components').innerHTML=rows.map(g=>{const r=meta.get(g.userData.id);const c=(r.srgb||[.2,.2,.2]).map(v=>Math.round(v*255));return `<button class="component${selected===g?' active':''}" data-id="${escape(r.id)}"><i style="background:rgb(${c})"></i><span>${escape(r.label)}</span></button>`}).join('');
 document.querySelector('#count').textContent=rows.length+' components';}
document.querySelector('#search').oninput=list;
document.querySelector('#components').onclick=e=>{const b=e.target.closest('.component');if(b)select(groups.find(g=>g.userData.id===b.dataset.id));};
document.querySelectorAll('[data-filter]').forEach(b=>b.onclick=()=>{filter=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(x=>x.classList.toggle('on',x===b));list();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>fit(b.dataset.view));
function visibility(){for(const g of groups){const r=meta.get(g.userData.id);g.visible=(document.querySelector('#wires').checked||r.kind!=='wire')&&(document.querySelector('#fasteners').checked||r.kind!=='fastener');}if(helper){helper.visible=selected.visible;helper.update();}}
document.querySelector('#wires').onchange=visibility;document.querySelector('#fasteners').onchange=visibility;
document.querySelector('#grid').onchange=e=>grid.visible=e.target.checked;
document.querySelector('#explode').oninput=e=>{const t=+e.target.value;document.querySelector('#explodevalue').textContent=Math.round(t*100)+'%';
 for(const g of groups){const v=meta.get(g.userData.id).explode_mm;g.position.copy(g.userData.start).add(new THREE.Vector3(v[0],v[2],-v[1]).multiplyScalar(.001*t));}model.updateMatrixWorld(true);if(helper)helper.update();};
document.querySelector('#fit').onclick=()=>fit(view);
document.querySelector('#reset').onclick=()=>{document.querySelector('#explode').value=0;document.querySelector('#explode').dispatchEvent(new Event('input'));document.querySelector('#wires').checked=true;document.querySelector('#fasteners').checked=true;visibility();fit('iso');};
let down;
renderer.domElement.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);
renderer.domElement.addEventListener('pointerup',e=>{if(!model||!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;const rect=renderer.domElement.getBoundingClientRect();pointer.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);ray.setFromCamera(pointer,camera);
 const hits=ray.intersectObject(model,true);for(const hit of hits){let o=hit.object,visible=true;while(o&&o!==model){visible&&=o.visible;if(o.userData.id&&meta.has(o.userData.id)){if(visible){select(o);return;}break;}o=o.parent;}}});
function resize(){renderer.setSize(mount.clientWidth,mount.clientHeight);camera.aspect=mount.clientWidth/mount.clientHeight;camera.updateProjectionMatrix();}
window.addEventListener('resize',resize);resize();
const bytes=Uint8Array.from(atob(window.__GLB),c=>c.charCodeAt(0));
new GLTFLoader().parse(bytes.buffer,'',gltf=>{model=gltf.scene;scene.add(model);model.traverse(o=>{if(o.userData.id&&meta.has(o.userData.id)){o.userData.start=o.position.clone();groups.push(o);}});list();fit('iso');document.querySelector('#loading').remove();
 window.droneQA={ready:true,groups:groups.length,wires:groups.filter(g=>meta.get(g.userData.id).kind==='wire').length,guardPresent:groups.some(g=>g.userData.id==='Vented_Removable_Canopy')};
},error=>{document.querySelector('#loading').textContent='3D loading failed: '+error.message;console.error(error);});
renderer.setAnimationLoop(()=>{controls.update();renderer.render(scene,camera);});
