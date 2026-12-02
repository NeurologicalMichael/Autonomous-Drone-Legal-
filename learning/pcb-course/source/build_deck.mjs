import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const BUILD=path.dirname(fileURLToPath(import.meta.url));
const ROOT=path.dirname(BUILD);
const PKG='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1201-1055-0_26.1201.1055.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const SKILL='C:/Users/micha/.codex/plugins/cache/openai-primary-runtime/presentations/26.1201.11735/skills/presentations';
const PYTHON='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1201-1055-0_26.1201.1055.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe';
const {Presentation,PresentationFile}=await import(pathToFileURL(PKG+'/@oai/artifact-tool/dist/artifact_tool.mjs'));
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(SKILL+'/container_tools/native_layout_slots.mjs'));
const {resolvePresentationFont,makeSpeakerNotesParagraphs,finalizePresentation}=await import(pathToFileURL(SKILL+'/container_tools/artifact_tool_utils.mjs'));

const F=resolvePresentationFont({availableFonts:['Arial']});
const fontPolicy={basis:'design',families:[F]};
const C={ink:'#142F38',body:'#334B54',muted:'#637A82',blue:'#007D88',pale:'#EEF6F7',line:'#CAD9DD',amber:'#B36B14',red:'#B24335',white:'#FFFFFF'};
const P=Presentation.create({slideSize:{width:1280,height:720}});
const plan=[];
const views=JSON.parse(await fs.readFile(path.join(ROOT,'assets/views.json'),'utf8'));
const data=JSON.parse(await fs.readFile(path.join(ROOT,'../board-map-data.json'),'utf8'));
const byRef=Object.fromEntries(data.parts.map(p=>[p.ref,p]));
const sourceRoot='C:/Users/micha/OneDrive/Documents/ChatGPT/Drone Project/local/Drone_Completion_RevB_2026-10-08/';
const SRC={board:sourceRoot+'hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb',sch:sourceRoot+'hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_sch',nets:sourceRoot+'verification/final_netlist.xml',bom:sourceRoot+'manufacturing/BOM_components.csv',review:sourceRoot+'docs/board_review.md',st:'https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf',mcu:'https://www.st.com/resource/en/datasheet/stm32f405rg.pdf',ldo:'https://www.ti.com/lit/ds/symlink/tps7a20.pdf',imu:'https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/ds-000176-icm-20602-v1.1.pdf',dec:'https://www.analog.com/media/en/training-seminars/tutorials/MT-101.pdf',bme:'https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf',buffer:'https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf'};

const noLine={style:'solid',fill:'none',width:0};
function text(s,txt,x,y,w,h,size=20,opts={}){
 const sh=s.shapes.add({name:opts.name??'Explanation',geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:noLine});
 sh.text=txt;sh.text.style={typeface:F,fontSize:size+'pt',color:opts.color??C.body,bold:opts.bold??false,alignment:opts.align??'left',verticalAlignment:opts.middle?'middle':'top',autoFit:'none',wrap:'square',insets:0,italic:opts.italic??false};return sh;
}
function rect(s,x,y,w,h,fill=C.pale,stroke='none',width=1){return s.shapes.add({geometry:'rect',name:'Diagram',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:stroke==='none'?0:width}})}
function line(s,x1,y1,x2,y2,color=C.line,width=2){return s.shapes.add({geometry:'line',name:'Connection',position:{left:Math.min(x1,x2),top:Math.min(y1,y2),width:Math.abs(x2-x1),height:Math.abs(y2-y1),horizontalFlip:x2<x1,verticalFlip:y2<y1},fill:'none',line:{style:'solid',fill:color,width}})}
function arrow(s,x,y,w=48,color=C.blue,down=false){return s.shapes.add({name:'Direction',geometry:down?'downArrow':'rightArrow',position:{left:x,top:y,width:down?18:w,height:down?w:18},fill:color,line:noLine})}
function box(s,label,x,y,w=220,h=85,opts={}){rect(s,x,y,w,h,opts.fill??C.pale,opts.stroke??C.line);return text(s,label,x+12,y+10,w-24,h-20,opts.size??21,{bold:true,align:'center',middle:true,color:opts.color??C.ink})}
function caption(s,txt,x,y,w,size=17.5){return text(s,txt,x,y,w,72,size,{color:C.muted})}
function heading(s,txt,x,y,w=450){return text(s,txt,x,y,w,42,22,{name:'Panel heading',bold:true,color:C.ink})}
function statements(s,items,x=830,y=190,w=380){let top=y;for(const [title,body]of items){heading(s,title,x,top,w);text(s,body,x,top+49,w,96,20);top+=145}}
function notes(s,cues,sources=[]){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});}
const master=P.masters.add('Teaching master');
addSlideNumber(master,{position:{left:1190,top:671,width:40,height:20},style:{typeface:F,fontSize:'10pt',color:C.muted,alignment:'right'}});
const layout=P.layouts.add('Teaching slide');layout.setParentLayoutId(master.id);
const titleSlot=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:54,top:38,width:1172,height:66},style:{typeface:F,fontSize:'32pt',bold:true,color:C.ink,insets:0}});
function slide(title,section,cues=[],sources=[SRC.board,SRC.nets]){
 if(title.endsWith('.')||/[—;]/.test(title))throw Error('Rewrite title: '+title);
 const s=P.slides.add({layoutId:layout.id});s.background.fill=C.white;fillLayoutSlot(s,titleSlot,title);
 text(s,section,54,115,1150,26,12,{color:C.muted});
 notes(s,cues,sources);plan.push({number:P.slides.items.length,title,section});return s;
}
async function board(s,name,frame,labels=[]){
 const v=views[name],ratio=v.width/v.height;
 const h=Math.min(frame.height,frame.width/ratio),w=h*ratio;
 const x=frame.left+(frame.width-w)/2,y=frame.top+(frame.height-h)/2;
 const bytes=await fs.readFile(path.join(ROOT,'assets',name+'.png'));
 s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',fit:'contain',position:{left:x,top:y,width:w,height:h},alt:'RevB PCB '+name+' view from exact native component positions'});
 const [x0,y0,x1,y1]=v.bounds;
 const at=(xx,yy)=>({x:x+(xx-x0)/(x1-x0)*w,y:y+(yy-y0)/(y1-y0)*h});
 for(const entry of labels){const [ref,dx=15,dy=-35]=Array.isArray(entry)?entry:[entry];const p=byRef[ref],q=at(p.x,p.y);if(!(['U1','U2'].includes(ref)&&dx>=-35&&dx<=0&&dy>=-25&&dy<=0))line(s,q.x,q.y,q.x+dx+12,q.y+dy+18,C.blue,1.5);text(s,ref,q.x+dx,q.y+dy,82,30,17.5,{bold:true,color:C.ink});}
 return at;
}
function capacitor(s,x,y,label,color=C.blue){line(s,x,y-48,x,y-8,color,3);line(s,x-26,y-8,x+26,y-8,color,4);line(s,x-26,y+8,x+26,y+8,color,4);line(s,x,y+8,x,y+48,color,3);if(label)text(s,label,x+38,y-19,160,54,18,{bold:true,color:C.ink})}
function ground(s,x,y){line(s,x,y-15,x,y,C.body,2);line(s,x-25,y,x+25,y,C.body,2);line(s,x-17,y+9,x+17,y+9,C.body,2);line(s,x-8,y+18,x+8,y+18,C.body,2)}
function resistor(s,x,y,label,w=108){line(s,x-30,y,x,y,C.body,3);rect(s,x,y-15,w,30,C.white,C.body,2);line(s,x+w,y,x+w+30,y,C.body,3);if(label)text(s,label,x-15,y-65,w+30,40,18,{bold:true,align:'center',color:C.ink})}
function nativeTable(s,headers,rows,{x=60,y=180,w=1160,h=438,widths=[200,200,760],size=17.5}={}){
 const t=s.tables.add({rows:rows.length+1,columns:headers.length,left:x,top:y,width:w,height:h,columnWidths:widths,values:[headers,...rows]});
 t.borders.assign({style:'solid',fill:C.line,width:.5});
 for(let r=0;r<rows.length+1;r++)for(let c=0;c<headers.length;c++){let cell=t.getCell(r,c);cell.fill=r===0?C.ink:C.white;cell.text.style={typeface:F,fontSize:size+'pt',color:r===0?C.white:C.body,bold:r===0,insets:8,verticalAlignment:'middle'};}
 return t;
}

// 1. Cover
{
 const s=P.slides.add();s.background.fill=C.white;
 text(s,'Understanding\nyour drone PCB',62,168,560,230,46,{name:'Title',bold:true,color:C.ink});
 text(s,'What the parts do and why\ntheir positions matter',66,432,520,92,23,{name:'Subtitle'});
 text(s,'Your corrected flight controller, Revision B',66,594,520,40,15,{color:C.muted});
 const bytes=await fs.readFile(path.join(ROOT,'assets/cover.png'));
 s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',fit:'cover',position:{left:660,top:0,width:620,height:720},alt:'Technical illustration of the actual RevB PCB component layout'});
 notes(s,['This course follows the corrected October 8 RevB design. Treat the component labels as a map you can use in KiCad.','Read the main slides first. Use the reference slides when you want to identify a particular capacitor or connector.'],[SRC.board,SRC.sch]);
 plan.push({number:1,title:'Understanding your drone PCB',section:'Cover'});
}
// 2
{
 const s=slide('The learning path','Contents',['The sequence starts with the whole board, then follows power and individual circuits. No calculations are required.'],[]);
 const rows=[['Read the board','03–08'],['Capacitors and the processor','09–16'],['Sensors and external signals','17–24'],['Placement decisions and practice','25–28'],['Component reference','29–33']];
 rows.forEach((r,i)=>{text(s,r[0],100,194+i*80,930,45,26,{color:C.ink});text(s,r[1],1060,194+i*80,120,45,23,{align:'right',color:C.blue});if(i<4)line(s,100,253+i*80,1180,253+i*80,C.line,1)});
}
// 3
{
 const s=slide('What the flight controller does','Read the board',['The processor combines measurements and commands, then calculates signals for the ESCs. The ESCs deliver motor power.','The PCB does not contain the motor power stage. A failure in sensing or supply stability can still affect the commands it sends.']);
 box(s,'Sensors',70,230,235,110);box(s,'U1\nProcessor',430,230,280,110);box(s,'J3\nESC commands',840,230,340,110);arrow(s,336,276,60);arrow(s,747,276,60);
 text(s,'Motion and pressure',70,365,260,60,20);text(s,'Read measurements\nRun flight-control software',430,365,330,90,20);text(s,'ESCs switch battery power\nto the motors',840,365,350,90,20);
 box(s,'GPS and receiver',70,520,280,70);line(s,350,555,410,555,C.blue,2);line(s,410,555,410,285,C.blue,2);arrow(s,410,276,20);
}
// 4
{
 const s=slide('The schematic and PCB describe one circuit','Read the board',['A schematic prioritizes electrical relationships. The PCB must also satisfy physical access, routing, manufacturing and mechanical constraints.','This simplified schematic reproduces C13 between 3V3 and GND. The board view shows where that connection lives.'],[SRC.sch,SRC.nets,SRC.board]);
 heading(s,'Electrical connection',70,170);text(s,'3V3',200,250,130,40,22,{bold:true,color:C.ink});line(s,200,300,535,300,C.blue,3);capacitor(s,350,370,'C13');line(s,350,300,350,322,C.blue,3);ground(s,350,435);text(s,'A shared net label joins\npoints across the schematic',105,515,510,85,21);
 heading(s,'Physical location',760,170);await board(s,'power',{left:730,top:220,width:420,height:350},[['C13',35,-42],['U3',35,14]]);caption(s,'Copper connects the actual pads',760,600,450);
}
// 5
{
 const s=slide('Read the reference, value and net name','Read the board',['Reference numbers identify components. Missing numbers such as R6 and R7 do not by themselves mean parts are absent from the assembly.','A net label defines a connection. Matching labels connect electrically even when no long wire appears on the sheet.'],[SRC.sch,SRC.bom,SRC.nets]);
 text(s,'R2',100,225,300,80,44,{bold:true,color:C.ink});text(s,'47 kΩ',465,225,300,80,44,{bold:true,color:C.ink});text(s,'BAT_RAW',850,225,330,80,40,{bold:true,color:C.blue});
 heading(s,'Reference',100,345,290);text(s,'Which resistor?',100,410,290,90,22);heading(s,'Value',465,345,290);text(s,'Its resistance',465,410,290,90,22);heading(s,'Net name',850,345,330);text(s,'Which connection?',850,410,330,90,22);
 caption(s,'A component’s connections explain its job',100,570,1080,21);
}
// 6
{
 const s=slide('Copper carries both the signal and its return','Read the board',['A pad is a solderable terminal. A trace is a narrow copper path. A plated via joins copper layers.','The adjacent In1.Cu ground plane provides a return path beneath top-layer signals. A ground label alone does not establish a short physical return.','The drawing is conceptual. Layer spacing is exaggerated and does not represent manufacturing thickness.'],[SRC.board,SRC.review]);
 const layers=[['Top copper','Parts and signal routes'],['Inner 1','Ground reference'],['Inner 2','Additional routing'],['Bottom copper','Additional routing']];
 layers.forEach((l,i)=>{rect(s,80,205+i*90,650,30,i===1?C.blue:'#AFC3CA');text(s,l[0],790,194+i*90,380,38,22,{bold:true,color:C.ink});text(s,l[1],790,234+i*90,380,38,18);});
 rect(s,380,295,35,30,C.white);rect(s,380,385,35,30,C.white);rect(s,390,190,15,320,C.amber);caption(s,'A plated via joins selected layers',80,600,600,20);caption(s,'Four layers add cost. The ground plane helps return currents',790,585,390,18);
}
// 7
{
 const s=slide('Keep the three power names separate','Power',['External 5V_IN feeds the LDO. The LDO supplies 3V3. BAT_RAW reaches only the sensing divider in this design.','J5 and J6 share the 5V_IN rail. They do not provide independent isolated supplies. USB VBUS does not feed that rail.','The MCU pin named VBAT is its low-voltage backup-domain pin. This design connects it to 3V3.'],[SRC.nets,SRC.review]);
 box(s,'External regulated 5 V',75,215,330,85);box(s,'U3 regulator',490,215,285,85);box(s,'3.3 V electronics',860,215,330,85);arrow(s,425,247,45);arrow(s,795,247,45);
 box(s,'Raw battery',75,450,330,85,{fill:'#FBF4E9'});box(s,'R2 / R3 divider',490,450,285,85,{fill:'#FBF4E9'});box(s,'Voltage measurement',860,450,330,85,{fill:'#FBF4E9'});arrow(s,425,482,45,C.amber);arrow(s,795,482,45,C.amber);
 caption(s,'5V_IN powers the controller. BAT_RAW measures the battery',75,590,1120,21);
}
// 8
{
 const s=slide('U3 makes the board’s 3.3 V supply','Power',['C12 connects the LDO input to ground. C13 connects its output to ground. C17 adds shared bulk capacitance on 3V3.','A linear regulator offers simple, quiet regulation but dissipates heat. Its current rating does not guarantee acceptable temperature in this layout.','The capacitors need short connections to the regulator and ground. Nominal capacitance can fall under DC bias.'],[SRC.board,SRC.nets,SRC.ldo]);
 await board(s,'power',{left:70,top:180,width:625,height:460},[['U3',40,2],['C12',-86,-20],['C13',36,-39],['C17',-40,30]]);
 statements(s,[['C12 at the input','Supplies brief changes in input demand.'],['C13 at the output','Helps keep regulation stable.'],['C17 on 3V3','Adds a shared charge reservoir.']],800,180,390);
}
// 9
{
 const s=slide('A capacitor stores charge locally','Capacitors',['A capacitor stores charge between two terminals. Connected across supply and ground, it can supply a brief part of a chip’s current demand.','The regulator still provides average power. A capacitor has finite capacity and real connection limits.'],[SRC.dec]);
 box(s,'Regulator',80,245,250,100);box(s,'Chip',880,245,250,100);line(s,330,270,880,270,C.blue,3);line(s,205,345,205,510,C.body,3);line(s,205,510,1010,510,C.body,3);line(s,1010,345,1010,510,C.body,3);capacitor(s,620,390,'Local capacitor');line(s,620,270,620,342,C.blue,3);line(s,620,438,620,510,C.body,3);arrow(s,704,295,90);text(s,'GND',185,525,130,40,18,{color:C.muted});
 caption(s,'During a brief demand change, nearby stored charge supports the chip',100,590,1080,23);
}
// 10
{
 const s=slide('Decoupling works through a short current loop','Capacitors',['Compare the complete supply-and-ground loop rather than the visible gap between component bodies. Long traces add inductance.','Both examples show the same logical connection. Their physical connection geometry differs. The drawing illustrates the principle, not measured performance.'],[SRC.dec,SRC.st]);
 heading(s,'Compact loop',80,180);heading(s,'Longer loop',720,180);
 box(s,'Chip',330,290,180,100);capacitor(s,210,340,'');line(s,210,240,420,240,C.blue,3);line(s,210,240,210,292,C.blue,3);line(s,420,240,420,290,C.blue,3);line(s,210,388,210,460,C.blue,3);line(s,210,460,420,460,C.blue,3);line(s,420,390,420,460,C.blue,3);
 box(s,'Chip',1010,290,180,100);capacitor(s,760,340,'');line(s,760,225,1100,225,C.amber,3);line(s,760,225,760,292,C.amber,3);line(s,1100,225,1100,290,C.amber,3);line(s,760,388,760,510,C.amber,3);line(s,760,510,1100,510,C.amber,3);line(s,1100,390,1100,510,C.amber,3);
 text(s,'Short supply path\nShort ground return',100,550,480,90,22);text(s,'More connection inductance\nLess effective at fast changes',720,550,490,90,22);
}
// 11
{
 const s=slide('Find the bypass capacitors around each chip','Capacitors',['Blue highlights mark all twenty capacitors, including capacitors with other functions. The labels on this slide identify the local 3V3 bypass groups.','Shared 3V3 net names do not assign a capacitor exclusively to one chip. Placement suggests the intended local load.'],[SRC.board,SRC.nets]);
 await board(s,'caps',{left:50,top:170,width:650,height:475},[['U1',-28,-13],['U2',-25,-10],['U5',20,-15]]);
 statements(s,[['Around U1','C4–C7 and C16 bypass 3V3 near the processor.'],['Near U2','C14 and C15 add local 3V3 bypassing.'],['Near U5 and U6','C18/C19 serve the barometer region. C20 serves U6.']],800,180,400);
}
// 12
{
 const s=slide('Some capacitors serve internal regulators','Capacitors',['The MCU VCAP pins connect to its internal core regulator. C2 and C3 are on those nodes, not on 3V3.','The IMU has a different internal-regulator node named REGOUT. C1 bypasses that node to ground.','The capacitor values and acceptable characteristics come from the corresponding datasheet.'],[SRC.nets,SRC.mcu,SRC.imu]);
 heading(s,'Inside the processor',80,180);box(s,'U1 core\nregulator',80,265,240,100);capacitor(s,425,440,'');capacitor(s,605,440,'');line(s,320,290,425,290,C.blue,3);line(s,425,290,425,392,C.blue,3);line(s,320,340,605,340,C.blue,3);line(s,605,340,605,392,C.blue,3);ground(s,425,505);ground(s,605,505);text(s,'VCAP1',365,245,135,38,17.5,{color:C.ink});text(s,'VCAP2',550,295,135,38,17.5,{color:C.ink});text(s,'C2',400,545,80,38,19,{bold:true,color:C.ink});text(s,'C3',580,545,80,38,19,{bold:true,color:C.ink});
 heading(s,'Inside the IMU',760,180);box(s,'U2 internal regulator',760,265,390,85);capacitor(s,940,465,'C1\nREGOUT');line(s,940,350,940,417,C.blue,3);ground(s,940,530);
 caption(s,'Their net names tell you which supply each capacitor supports',80,610,1100,20);
}
// 13
{
 const s=slide('The processor has several supply connections','Processor',['U1 has multiple digital supply pins plus an analog supply, ground pins, a backup-domain supply and internal-core-regulator outputs.','All main supplies use the same 3V3 rail here. Electrical connectivity does not make every physical decoupling arrangement equivalent.'],[SRC.nets,SRC.mcu]);
 await board(s,'mcu',{left:55,top:175,width:665,height:470},[['U1',-28,-15],['C2',20,18],['C3',18,-33],['C4',-70,-12]]);
 statements(s,[['VDD and VDDA','Power the digital and analog circuits.'],['VSS and VSSA','Provide their ground connections.'],['VCAP and VBAT','VCAP serves the core regulator. VBAT powers the backup domain.']],800,180,400);
}
// 14
{
 const s=slide('Y2 gives the processor a clock reference','Processor',['The crystal and C9/C10 form the external oscillator circuit. The MCU derives its operating clocks from that reference.','Their physical traces add stray capacitance. Keep the loop compact and avoid routing unrelated fast signals nearby.','The chosen crystal has a specified load capacitance. Startup and frequency still need physical verification.'],[SRC.board,SRC.nets,SRC.review]);
 await board(s,'clock',{left:70,top:180,width:620,height:460},[['Y2',25,-16],['C9',-45,18],['C10',25,-32]]);
 statements(s,[['Y2','The external frequency reference.'],['C9 and C10','Set the electrical load seen by the crystal.'],['Placement tradeoff','Short clock routes compete for space near U1.']],800,180,390);
}
// 15
{
 const s=slide('Boot, reset and programming have separate jobs','Processor',['BOOT0 chooses the startup path. R1 keeps it low for the normal boot selection.','SW1 pulls NRST low. C8 filters that reset node. J1 gives a debugger access to SWDIO, SWCLK, the supply reference, ground and reset.','A reset pin is a control signal. It does not disconnect the board’s power.'],[SRC.nets,SRC.board]);
 nativeTable(s,['Parts','Job','What to look for'],[['R1','Boot selection','Pulls BOOT0 toward ground'],['SW1 and C8','Reset','Button and filter share NRST'],['J1','Programming and debugging','SWD signals, reset and ground']],{y:220,h:330,widths:[220,330,610],size:20});
 caption(s,'Keep the debug connector accessible after the board enters the frame',70,600,1100,22);
}
// 16
{
 const s=slide('Resistors can limit current or define a state','Processor',['R4 sits in series with the LED to limit current. R5 provides a default level on the IMU chip-select line.','A pull-up uses a weak connection to a supply rail. The processor can override it when it actively drives the signal.'],[SRC.nets,SRC.bom]);
 heading(s,'R4 and the status LED',80,180);resistor(s,150,340,'R4');box(s,'D1\nLED',390,295,160,90);line(s,288,340,390,340,C.blue,3);text(s,'Limits current through D1',90,470,500,85,23);
 heading(s,'R5 and chip select',740,180);text(s,'3V3',850,255,140,40,22,{bold:true,color:C.ink});resistor(s,850,355,'R5',100);line(s,830,355,830,280,C.blue,3);line(s,980,355,1100,355,C.blue,3);text(s,'IMU_CS',1000,390,210,45,21,{bold:true,color:C.ink});text(s,'Keeps the IMU deselected\nbefore software takes control',740,470,450,100,23);
}
// 17
{
 const s=slide('U2 measures motion','Sensors and signals',['The ICM-20602 combines a gyroscope and accelerometer. The gyroscope measures rotation rate. The accelerometer measures acceleration, including gravity in a stationary orientation.','SPI carries clock, chip select and data. The interrupt line tells the MCU that the sensor needs attention.','Physical orientation and vibration matter. A zero-degree footprint rotation does not prove the sensor axes match the aircraft axes.'],[SRC.board,SRC.nets,SRC.imu]);
 await board(s,'imu',{left:60,top:180,width:650,height:450},[['U2',-25,-15],['C1',30,-35],['C14',-88,12],['R5',20,-43]]);
 statements(s,[['Motion sensing','Gyroscope and accelerometer live in U2.'],['SPI connection','U1 clocks data into and out of the sensor.'],['Placement tradeoff','Short routes, vibration and board stress all matter.']],800,180,400);
}
// 18
{
 const s=slide('U5 measures air pressure','Sensors and signals',['The BME280 measures pressure, temperature and humidity. Flight software can use pressure changes to estimate altitude.','C18/C19 bypass its supplies. R12 pulls the address-selection pin low. Its I²C address is 0x76 in this design.','Its pressure opening needs an appropriate path to ambient air. Enclosure pressure changes, heat and propeller airflow can affect the reading.'],[SRC.board,SRC.nets,SRC.bme]);
 await board(s,'baro',{left:65,top:190,width:640,height:430},[['U5',-24,-17],['C18',18,-32],['C19',-5,28],['R12',-85,-18]]);
 statements(s,[['C18 and C19','Local supply bypass capacitors.'],['R12','Selects the sensor’s I²C address.'],['Mechanical requirement','Keep the pressure opening usable inside the enclosure.']],800,180,400);
}
// 19
{
 const s=slide('I²C devices share two signal lines','Sensors and signals',['I²C uses clock and data lines that devices can pull low. Pull-up resistors restore a high level after devices release the line.','R8 and R9 are 4.7 kΩ pull-ups. A smaller resistance creates a stronger pull-up but draws more current when low. The correct choice depends on bus capacitance and timing.','J9 carries 3V3, ground, clock and data for an external I²C device. Verify the external module’s voltage requirements.'],[SRC.nets,SRC.bom]);
 box(s,'U1 processor',75,270,260,115);box(s,'U5 pressure sensor',825,210,350,100);box(s,'J9 external device',825,430,350,100);line(s,335,295,710,295,C.blue,3);line(s,710,260,825,260,C.blue,3);line(s,710,260,710,480,C.blue,3);line(s,710,480,825,480,C.blue,3);
 text(s,'SCL and SDA',410,340,260,50,23,{bold:true,color:C.blue});text(s,'R8 and R9 pull\nreleased lines high',380,450,330,100,23);
 caption(s,'Each device needs a compatible voltage and a distinct address',75,600,1120,21);
}
// 20
{
 const s=slide('UART links cross transmit and receive','Sensors and signals',['J4 connects the GPS to USART2. MCU PA2 TX reaches the GPS receive connection. MCU PA3 RX receives GPS transmit.','J8 connects the radio receiver to USART3. Incoming receiver commands reach the MCU RX connection.','A 5 V power pin does not by itself establish that a data pin accepts 5 V logic. Check each module’s signal levels.'],[SRC.nets,SRC.review]);
 box(s,'Processor TX',90,245,300,85);box(s,'GPS RX',860,245,300,85);arrow(s,450,278,320);
 box(s,'Processor RX',90,435,300,85);box(s,'GPS TX',860,435,300,85);s.shapes.add({geometry:'leftArrow',name:'Receive direction',position:{left:450,top:468,width:320,height:18},fill:C.blue,line:noLine});
 text(s,'J4 carries GPS data\nJ8 carries receiver data',80,585,1100,72,23,{align:'center'});
}
// 21
{
 const s=slide('The USB data path includes protection','Sensors and signals',['USB data enters J7, passes the U4 protection network and R10/R11, then reaches the MCU. The protection device and resistors serve different purposes.','R10 and R11 are near the MCU in the actual board. U4 is on the connector path. A compact discharge return and a continuous ground reference matter.','The PCB files contain a full-speed USB route. Trace geometry and the fabricator’s real layer stack affect its electrical behavior.'],[SRC.nets,SRC.review]);
 box(s,'J7\nUSB connector',60,270,240,110);box(s,'U4\nESD protection',375,270,250,110);box(s,'R10 / R11\nSeries resistors',700,270,250,110);box(s,'U1',1035,270,170,110);arrow(s,315,316,40);arrow(s,640,316,40);arrow(s,970,316,40);
 text(s,'Discharge protection',365,435,290,70,21,{align:'center'});text(s,'Shape the signal transition',685,435,290,85,21,{align:'center'});caption(s,'Keep the pair’s reference path intact and avoid unnecessary detours',70,590,1110,22);
}
// 22
{
 const s=slide('USB cable detection has its own circuit','Sensors and signals',['USB_VBUS reaches the input of U6. The buffer uses the board’s 3V3 supply and drives USB_DETECT to the MCU.','The selected buffer has partial-power-down protection. C20 bypasses its local supply.','USB VBUS does not connect to 5V_IN in this design, so plugging in USB alone does not power the controller.'],[SRC.nets,SRC.buffer,SRC.review]);
 await board(s,'usb',{left:65,top:180,width:650,height:450},[['J7',-30,23],['U6',-25,25],['C20',30,-23],['U4',-85,-20]]);
 statements(s,[['USB_VBUS','Indicates that a cable supplies USB voltage.'],['U6 and C20','Produce a local logic-level detection signal.'],['Separate power path','External regulated 5 V powers the controller.']],800,180,400);
}
// 23
{
 const s=slide('The battery divider makes voltage measurable','Sensors and signals',['R2 connects BAT_RAW to the measurement node. R3 connects that node to ground. Together they reduce battery voltage into the ADC’s usable range.','C11 smooths fast changes at the measurement node. More filtering trades speed of response for a steadier reading.','The raw-sense path can inject current into an unpowered MCU. The source review identifies power sequencing as a physical acceptance check.'],[SRC.nets,SRC.review]);
 text(s,'BAT_RAW',75,285,200,50,23,{bold:true,color:C.amber});resistor(s,300,310,'R2');line(s,438,310,780,310,C.blue,3);box(s,'U1 ADC',870,270,290,85);line(s,780,310,870,310,C.blue,3);text(s,'VBAT_SENSE',480,245,300,42,21,{bold:true,color:C.ink});
 capacitor(s,690,440,'C11');line(s,690,310,690,392,C.blue,3);ground(s,690,505);rect(s,490,390,30,110,C.white,C.body,2);line(s,505,310,505,390,C.body,3);ground(s,505,515);text(s,'R3',390,420,90,45,21,{bold:true});caption(s,'R2 and R3 scale the voltage. C11 filters the measurement',75,600,1100,22);
}
// 24
{
 const s=slide('Motor power stays outside the controller','Sensors and signals',['J3 contains four command signals and ground. Those signals tell the ESCs what to do.','The battery supplies the ESC power stage directly. Keeping that high-current path off the controller reduces the routing burden and a major source of disturbance.','Output configuration, physical pin order and safe behavior still require bench verification.'],[SRC.nets,SRC.review]);
 box(s,'U1 and J3',80,230,300,100);box(s,'ESCs',545,230,270,100);box(s,'Motors',980,230,220,100);arrow(s,412,272,100);arrow(s,850,272,95);caption(s,'Command signals',370,345,230,17.5);
 box(s,'Battery',545,495,270,90,{fill:'#FBF4E9'});s.shapes.add({geometry:'upArrow',name:'Battery power',position:{left:665,top:372,width:28,height:100},fill:C.amber,line:noLine});text(s,'Motor power',840,500,320,60,23,{color:C.amber});
}
// 25
{
 const s=slide('Placement balances several constraints','Placement and review',['These are engineering interpretations of the observed layout, not documented explanations from the original designer.','The MCU’s position affects route length. Connectors need cable access. Mounting holes and keepouts constrain all nearby parts.','Sensitive circuits need attention to return paths, heat, vibration and pressure exposure. A compact board can force compromises between those goals.'],[SRC.board,SRC.review]);
 await board(s,'full',{left:40,top:165,width:650,height:480},[['U1',-25,-13],['U2',-25,-15],['J7',-30,22],['U3',-70,-15]]);
 statements(s,[['Electrical','Central U1 keeps routes short. Many pins still compete for space.'],['Mechanical','Edge connectors ease cable access and constrain the routing.'],['Thermal and sensing','U3 gives simple regulation but creates heat near sensitive circuits.']],800,180,400);
}
// 26
{
 const s=slide('Rule checks leave engineering questions open','Placement and review',['The saved RevB reports show clean ERC and DRC checks. Those checks cover defined connectivity and manufacturing rules, not all analog behavior.','ST illustrates local analog-supply decoupling of 100 nF plus 1 µF. The BOM has no dedicated 1 µF capacitor. Shared rail capacitance alone does not establish local performance.','TDK illustrates 100 nF plus 2.2 µF on VDD and 10 nF on VDDIO. This board uses nearby 100 nF parts and shared 4.7 µF bulk. Review this local network against the intended implementation.','The existing package also requires checking the LDO capacitor effective values and testing physical behavior. These are review targets, not claims of measured failure.'],[SRC.review,SRC.bom,SRC.nets,SRC.st,SRC.imu,SRC.ldo]);
 nativeTable(s,['Review target','What the files show','What still needs checking'],[['MCU analog supply','Shared 3V3 bypass network','Local capacitance and return path'],['IMU supply','Local 100 nF parts and shared bulk','Manufacturer’s local bypass example'],['U3 regulator','Nominal 4.7 µF capacitors','Effective value under operating bias'],['Whole board','Clean saved ERC / DRC reports','Power, timing, sensors and temperature']],{y:205,h:375,widths:[275,385,500],size:18});
 caption(s,'A rule check confirms specific rules. Bench tests establish actual behavior',65,610,1120,20);
}
// 27
{
 const s=slide('Practice reading three capacitors','Practice',['For each highlighted part, identify both connected nets before naming its purpose. Then inspect the physical route and ground return.','Answer in words. No calculations are needed.'],[SRC.nets,SRC.board]);
 const rows=[['C13','Which circuit does it support?'],['C2','Which internal supply does it support?'],['C11','Which signal does it smooth?']];
 rows.forEach((r,i)=>{text(s,r[0],100,220+i*125,180,65,34,{bold:true,color:C.blue});text(s,r[1],345,228+i*125,820,90,24)});
}
// 28
{
 const s=slide('Use the nets to explain the function','Practice',['C13 connects 3V3 to ground at the regulator output. C2 connects VCAP1 to ground. C11 connects VBAT_SENSE to ground.','The same capacitor symbol can support different functions because the surrounding circuit changes its job.'],[SRC.nets]);
 nativeTable(s,['Part','Connected node','Function'],[['C13','3V3 and GND','U3 output capacitor'],['C2','VCAP1 and GND','MCU internal-regulator stabilization'],['C11','VBAT_SENSE and GND','Battery measurement filter']],{y:220,h:330,widths:[180,400,580],size:21});
 caption(s,'Identify the connection first, then explain what that circuit needs',65,605,1120,21);
}
// 29
{
 const s=slide('Capacitor reference, C1 to C10','Reference',['Values identify the fitted components. They are not interchangeable simply because they share a capacitor symbol.'],[SRC.bom,SRC.nets]);
 nativeTable(s,['Part','Value','Role'],[['C1','100 nF','IMU REGOUT bypass'],['C2','2.2 µF','MCU VCAP1 stabilization'],['C3','2.2 µF','MCU VCAP2 stabilization'],['C4–C7','100 nF each','3V3 bypass around U1'],['C8','100 nF','Reset-line filter'],['C9 / C10','12 pF each','Crystal load capacitors']],{y:190,h:430,widths:[210,230,720],size:20});
}
// 30
{
 const s=slide('Capacitor reference, C11 to C20','Reference',['C14/C15 share the 3V3 rail near the IMU and MCU. Their physical position suggests local bypassing, rather than an exclusive electrical assignment.'],[SRC.bom,SRC.nets,SRC.board]);
 nativeTable(s,['Part','Value','Role'],[['C11','100 nF','Battery ADC filter'],['C12','4.7 µF','U3 input capacitor'],['C13','4.7 µF','U3 output capacitor'],['C14 / C15','100 nF each','Local 3V3 bypass near the IMU'],['C16','100 nF','Additional bypass near the MCU'],['C17','4.7 µF','Shared 3V3 bulk reservoir'],['C18 / C19','100 nF each','Barometer supply bypass'],['C20','100 nF','U6 supply bypass']],{y:178,h:470,widths:[210,230,720],size:18.5});
}
// 31
{
 const s=slide('Connector reference','Reference',['Pin numbers follow the PCB pad numbers. A mating connector can appear reversed when viewed from its wire side.','J5 and J6 share 5V_IN. Power sources require deliberate sequencing and compatibility checks.'],[sourceRoot+'docs/connector_pin_truth.md']);
 nativeTable(s,['Connector','Connects to','Signals or supply'],[['J1','Debugger','SWD, reset, 3V3 reference and GND'],['J3','ESC signal harness','Four motor commands and GND'],['J4','GPS','5 V, GND and UART'],['J5','Regulated power','5V_IN and GND'],['J6','Power / battery sensing','5V_IN, GND and BAT_RAW'],['J7','USB','Data, VBUS sensing and GND'],['J8','Radio receiver','5 V, GND and UART3'],['J9','External I²C device','3.3 V, GND, SCL and SDA']],{y:178,h:470,widths:[200,330,630],size:18.5});
}
// 32
{
 const s=slide('Resistor reference','Reference',['R6 and R7 do not appear in the final fitted BOM. Reference-number gaps are normal after revisions.'],[SRC.bom,SRC.nets]);
 nativeTable(s,['Part','Value','Role'],[['R1','10 kΩ','BOOT0 pull-down'],['R2 / R3','47 kΩ / 10 kΩ','Battery measurement divider'],['R4','1 kΩ','LED current limiting'],['R5','10 kΩ','IMU chip-select pull-up'],['R8 / R9','4.7 kΩ each','I²C clock / data pull-ups'],['R10 / R11','22 Ω each','USB data series resistors'],['R12','10 kΩ','BME280 address pull-down']],{y:185,h:450,widths:[230,250,680],size:19});
}
// 33
{
 const s=slide('Sources for a closer look','Reference',['Use the manufacturer documents for component requirements. Use the local schematic, netlist and native PCB for facts about your specific revision.','The board is an unbuilt design in the supplied records. Placement reasoning in this course is an engineering explanation, not physical validation.'],[SRC.sch,SRC.board,SRC.bom,SRC.st,SRC.mcu,SRC.ldo,SRC.imu,SRC.dec,SRC.bme,SRC.buffer]);
 const links=[['ST, STM32F405 hardware and decoupling',SRC.st],['TI, TPS7A20 regulator',SRC.ldo],['TDK, ICM-20602 application circuit',SRC.imu],['Analog Devices, decoupling techniques',SRC.dec],['Bosch, BME280 pressure sensor',SRC.bme]];
 links.forEach((l,i)=>{const sh=text(s,l[0],80,190+i*75,1100,50,22,{color:C.blue});sh.hyperlink={uri:l[1],isExternal:true};});
 caption(s,'Board-specific evidence: corrected RevB schematic, netlist, BOM and PCB',80,600,1120,20);
}

if(P.slides.items.length!==33)throw Error('Unexpected slide count');
await fs.writeFile(path.join(BUILD,'slide-plan.json'),JSON.stringify(plan,null,2));
for(const [i,s] of P.slides.items.entries()){
 const png=await P.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(ROOT,'renders',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
 console.log('Rendered',i+1,plan[i].title);
}
const candidate=path.join(BUILD,'candidate.pptx');
await(await PresentationFile.exportPptx(P)).save(candidate);
const tableOwners=[15,26,28,29,30,31,32];
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:path.join(ROOT,'output','Understanding_Your_Drone_PCB.pptx'),pythonExecutable:PYTHON,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...tableOwners.flatMap(n=>['--require-native-table-slide',String(n)])],requiredNativeTableOwnerSlides:tableOwners,fontPolicy,verifyArtifactToolImport:true,receiptPath:path.join(BUILD,'validation.json')});
console.log(JSON.stringify(result));
