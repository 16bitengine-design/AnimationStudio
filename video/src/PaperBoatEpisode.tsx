import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const W=1080, H=1920, FPS=30, SHOT=120;
const clamp={extrapolateLeft:'clamp' as const,extrapolateRight:'clamp' as const};
const smooth=(f:number,a:number,b:number)=>interpolate(f,[a,b],[0,1],clamp);
const palette={night:'#101D2A',road:'#253744',curb:'#87949A',water:'#64C8CF',paper:'#E8AD55',leaf:'#526E58',soil:'#493D34',flower:'#F2C6D6'};

const PaperBoat:React.FC<{x:number;y:number;scale?:number;tilt?:number}> = ({x,y,scale=1,tilt=0}) => (
  <g transform={`translate(${x} ${y}) rotate(${tilt}) scale(${scale})`}>
    <path d="M-76 4 L0 -38 L76 4 L0 31 Z" fill="#D18D3F" stroke="#704C35" strokeWidth="5" strokeLinejoin="round"/>
    <path d="M-76 4 L0 -38 L0 31 Z" fill="#F1C477"/>
    <path d="M0 -38 L76 4 L0 31 Z" fill="#D99A4B"/>
    <path d="M-76 4 L0 11 L76 4" fill="none" stroke="#8A5D38" strokeWidth="4"/>
    <path d="M0 -38 L0 11" stroke="#9C6A3C" strokeWidth="3"/>
    <path d="M-55 3 L0 -26 L53 3" fill="none" stroke="#FFE0A2" strokeWidth="3" opacity=".7"/>
  </g>
);

const Seedling:React.FC<{x:number;y:number;growth:number}> = ({x,y,growth}) => {
  const lift=growth*48;
  const leftTipY=-4-lift*.8;
  const rightTipY=-14-lift*.95;
  return <g transform={`translate(${x} ${y})`}>
    <ellipse cx="0" cy="40" rx="78" ry="18" fill="#171E1B" opacity=".42"/>
    <path d="M-65 16 Q-18 1 68 17 L57 53 Q0 66 -56 51Z" fill="#49382F" stroke="#241F1B" strokeWidth="5"/>
    <path d="M-51 24 Q-8 10 50 24" fill="none" stroke="#8C6D50" strokeWidth="5" opacity=".65"/>
    <path d="M-37 43 Q-12 29 18 39 M20 47 Q37 34 48 40" fill="none" stroke="#2A2822" strokeWidth="4" opacity=".7"/>
    <path d={`M0 17 Q-9 -14 3 -69`} fill="none" stroke="#547A4C" strokeWidth="15" strokeLinecap="round"/>
    <path d="M0 -23 Q-20 -33 -35 -51" fill="none" stroke="#6F985A" strokeWidth="8" strokeLinecap="round"/>
    <path d={`M1 -30 Q-58 ${leftTipY-24} -91 ${leftTipY} Q-57 ${leftTipY+25} 1 -17 Z`} fill="#64885A" stroke="#385B43" strokeWidth="5"/>
    <path d={`M4 -52 Q62 ${rightTipY-32} 91 ${rightTipY} Q66 ${rightTipY+30} 5 -36 Z`} fill="#7D9F68" stroke="#466B4D" strokeWidth="5"/>
    <path d={`M-2 -29 Q-44 ${leftTipY-14} -78 ${leftTipY} M5 -51 Q48 ${rightTipY-18} 78 ${rightTipY}`} fill="none" stroke="#B4CC8A" strokeWidth="4" strokeLinecap="round"/>
    <path d="M-5 -66 Q-16 -91 -4 -109" fill="none" stroke="#648A55" strokeWidth="7" strokeLinecap="round"/>
    {growth>0.38 && <g transform={`translate(4 ${-103-lift}) scale(${Math.min(1,Math.max(.12,(growth-.25)*1.35))})`}>
      {Array.from({length:6},(_,i)=><ellipse key={i} cx="0" cy="-22" rx="13" ry="25" fill={palette.flower} stroke="#B77C9B" strokeWidth="2" transform={`rotate(${i*60})`}/>)}
      <circle r="13" fill="#F4D36C"/>
      <circle r="4" fill="#FFF0A8"/>
    </g>}
  </g>;
};

const Rain:React.FC<{frame:number}> = ({frame}) => {
  // Three independently staggered depth layers maintain frame-wide coverage.
  // Deterministic positions avoid flicker; continuous wraparound prevents dry bands.
  const layers=[
    {count:330,stepX:367,stepY:251,offset:0,length:52,width:2.4,opacity:.30,speedX:2.7,speedY:15},
    {count:260,stepX:521,stepY:337,offset:419,length:68,width:3.2,opacity:.42,speedX:3.8,speedY:20},
    {count:190,stepX:293,stepY:419,offset:877,length:82,width:4.1,opacity:.30,speedX:4.6,speedY:25},
  ];
  return <g fill="none" stroke="#C7E5EC" strokeLinecap="round">
    {layers.map((layer,layerIndex)=><g key={layerIndex} strokeWidth={layer.width} opacity={layer.opacity}>
      {Array.from({length:layer.count},(_,i)=>{
        const x=(i*layer.stepX+layer.offset+Math.floor(frame*layer.speedX))%1240-80;
        const y=(i*layer.stepY+layer.offset*1.7+Math.floor(frame*layer.speedY))%2040-60;
        const sway=((i*13)%9)-4;
        return <path key={i} d={`M${x} ${y} l${sway+18} ${layer.length}`}/>;
      })}
    </g>)}
  </g>;
};

const Street:React.FC<{frame:number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="url(#streetAtmosphere)"/>
    <path d="M0 0 H1080 V930 Q810 1000 540 955 T0 960Z" fill="#172A37"/>
    <g opacity=".95">
      <path d="M0 95 L0 455 L210 455 L210 150 L166 150 L166 95Z" fill="#263C48"/>
      <path d="M210 185 L210 452 L440 452 L440 110 L390 110 L390 185Z" fill="#304653"/>
      <path d="M440 65 L440 452 L710 452 L710 120 L650 120 L650 65Z" fill="#223A48"/>
      <path d="M710 155 L710 450 L1080 450 L1080 60 L1010 60 L1010 155Z" fill="#2D414B"/>
      <path d="M0 435 Q280 410 540 444 T1080 420 V500 Q780 535 540 500 T0 520Z" fill="#182A35"/>
    </g>
    <g fill="#F4C982" opacity=".66">
      {Array.from({length:18},(_,i)=><rect key={i} x={28+(i%6)*176} y={145+Math.floor(i/6)*92} width="68" height="44" rx="4" opacity={.25+(i%3)*.16}/>)}
    </g>
    <g fill="#0D1B26" opacity=".8">
      {Array.from({length:18},(_,i)=><rect key={i} x={34+(i%6)*176} y={151+Math.floor(i/6)*92} width="56" height="32" rx="2"/>)}
    </g>
    <g fill="#B8D9D6" opacity=".24">
      {Array.from({length:18},(_,i)=><rect key={i} x={38+(i%6)*176} y={155+Math.floor(i/6)*92} width="48" height="23" rx="2"/>)}
    </g>
    <path d="M0 470 Q280 442 540 470 T1080 450" fill="none" stroke="#657C85" strokeWidth="7"/>
    <path d="M0 1260 Q260 1215 510 1250 T1080 1230 V1920 H0Z" fill="url(#asphaltBase)"/>
    <path d="M0 1260 Q260 1215 510 1250 T1080 1230 V1920 H0Z" fill="url(#asphaltGrain)" opacity=".85"/>
    <path d="M0 1110 Q260 1065 510 1095 T1080 1080" fill="none" stroke="#A9B5B3" strokeWidth="30" opacity=".75"/>
    <path d="M0 1112 Q260 1067 510 1097 T1080 1082" fill="none" stroke="#D0D5CC" strokeWidth="5" opacity=".7"/>
    <path d="M0 1140 Q260 1095 510 1125 T1080 1110" fill="none" stroke="#667B82" strokeWidth="9"/>
    <g fill="none" stroke="#A5B7B6" strokeWidth="3" opacity=".22">
      <path d="M80 1320 l90 -8 M260 1405 l110 -16 M650 1340 l120 8 M850 1490 l140 -20 M140 1630 l170 14 M510 1740 l120 -10"/>
      <path d="M35 1510 l64 -6 M390 1570 l82 12 M720 1690 l100 -13"/>
    </g>
    <g fill="#9CB1B4" opacity=".22">
      {Array.from({length:85},(_,i)=><circle key={i} cx={(i*137)%1080} cy={1260+((i*83)%650)} r={1+(i%3)*.8}/>)}
    </g>
    <g opacity=".26" fill="none" stroke="#B8D2D3" strokeWidth="5" strokeLinecap="round">
      {Array.from({length:12},(_,i)=><path key={i} d={`M${i*95-20} ${1215+(i%4)*95} q28 -12 58 -3`} />)}
    </g>
    <path d="M0 0 H1080 V1920 H0Z" fill="url(#edgeShade)" opacity=".26"/>
    <g opacity=".2" fill="#C4E0DF">
      <path d={`M0 ${520+Math.sin(frame*.02)*8} Q250 500 470 525 T1080 510`} fill="none" stroke="#C4E0DF" strokeWidth="3"/>
    </g>
  </g>
);

const Gutter:React.FC<{frame:number;flow:number}> = ({frame,flow}) => {
  // Uneven banks and a variable-width channel avoid a perfectly smooth, oval ribbon.
  const spill = Array.from({length:12},(_,i)=>{
    const x=((i*139+frame*(2.2+(i%3)*.35))%1160)-40;
    const side=i%2===0?-1:1;
    const bankY=1160+Math.sin((x+frame*1.3)*.009)*15;
    const y=bankY+side*(31+(i%4)*5)+Math.sin(frame*.13+i)*4;
    const visible=(Math.sin(frame*.09+i*2.1)+1)/2;
    return {x,y,visible,rx:2.2+(i%3)*.7};
  });
  return (
    <g>
      {/* Dark, irregular gutter bed and a connected, uneven water surface. */}
      <path d="M-25 1177 L55 1158 Q116 1142 177 1160 L245 1170 Q311 1140 378 1158 L455 1177 Q520 1150 590 1162 L660 1174 Q730 1144 797 1158 L870 1172 Q944 1148 1008 1160 L1105 1150 L1105 1210 L1010 1222 Q944 1207 870 1228 L797 1210 Q730 1230 660 1217 L590 1205 Q520 1225 455 1210 L378 1224 Q311 1206 245 1228 L177 1210 Q116 1228 55 1208 L-25 1224Z" fill="#101C26"/>
      <path d="M-20 1171 L55 1154 Q116 1140 177 1156 L245 1165 Q311 1139 378 1154 L455 1171 Q520 1147 590 1158 L660 1168 Q730 1141 797 1154 L870 1167 Q944 1145 1008 1155 L1100 1148 L1100 1198 L1008 1207 Q944 1194 870 1213 L797 1199 Q730 1216 660 1205 L590 1193 Q520 1212 455 1198 L378 1210 Q311 1195 245 1214 L177 1198 Q116 1215 55 1196 L-20 1209Z" fill="#526C77"/>
      <path d="M-20 1171 L55 1154 Q116 1140 177 1156 L245 1165 Q311 1139 378 1154 L455 1171 Q520 1147 590 1158 L660 1168 Q730 1141 797 1154 L870 1167 Q944 1145 1008 1155 L1100 1148 L1100 1198 L1008 1207 Q944 1194 870 1213 L797 1199 Q730 1216 660 1205 L590 1193 Q520 1212 455 1198 L378 1210 Q311 1195 245 1214 L177 1198 Q116 1215 55 1196 L-20 1209Z" fill={palette.water} opacity=".9"/>
      {/* Broad, connected surface reflections; never repeated dash segments. */}
      <path d={`M-20 ${1163+Math.sin(frame*.07)*2} Q170 ${1149+Math.sin(frame*.07+1)*3} 350 ${1161+Math.sin(frame*.07+2)*2} T700 ${1164+Math.sin(frame*.07+3)*3} T1100 ${1157+Math.sin(frame*.07+4)*2}`} fill="none" stroke="#A8E2E2" strokeWidth="5" strokeLinecap="round" opacity=".42"/>
      <path d={`M-20 ${1190+Math.sin(frame*.055+1)*2} Q190 ${1201+Math.sin(frame*.055+2)*2} 380 ${1189+Math.sin(frame*.055+3)*2} T760 ${1194+Math.sin(frame*.055+4)*2} T1100 ${1185+Math.sin(frame*.055+5)*2}`} fill="none" stroke="#D2F0E8" strokeWidth="2.5" strokeLinecap="round" opacity=".34"/>
      <g fill="#D7F4EF" opacity=".34">
        {Array.from({length:7},(_,i)=>{
          const x=((i*173+frame*(1.8+i*.12))%1190)-55;
          const y=1174+Math.sin((x+frame*2)*.012)*13+(i%3)*5;
          return <ellipse key={i} cx={x} cy={y} rx={13+(i%3)*4} ry="2.1"/>;
        })}
      </g>
      {/* A few droplets escape the uneven banks and fall onto adjacent pavement. */}
      <g fill="#A8E2E2">
        {spill.map((p,i)=><circle key={i} cx={p.x} cy={p.y} r={p.rx} opacity={p.visible*.72}/>)}
      </g>
      <g fill="none" stroke="#BCE9E8" strokeLinecap="round" opacity=".48">
        {spill.filter((p,i)=>i%3===0).map((p,i)=><path key={i} d={`M${p.x-2} ${p.y-8} l${3+i} 7`} strokeWidth="2.2"/>)}
      </g>
      <g transform="translate(850 1090)">
        <rect x="-76" y="-42" width="152" height="90" rx="12" fill="#182832" stroke="#87999E" strokeWidth="10"/>
        {[-52,-17,18,53].map(x=><path key={x} d={`M${x} -35 V40`} stroke="#8EA1A6" strokeWidth="9"/>)}
        <path d="M-80 -8 H80" stroke="#8EA1A6" strokeWidth="9"/>
      </g>
    </g>
  );
};

const cameraForShot=(shot:number):string=>{ const t=[[540,960,1],[280,1140,1.42],[430,1140,1.5],[520,1135,1.62],[700,1120,1.42],[540,1325,1.0],[540,1325,1.0],[540,1325,1.0],[540,1390,1.12],[390,1500,1.55],[390,1500,1.8],[470,1430,1.25]][shot]; return `translate(540 960) scale(${t[2]}) translate(${-t[0]} ${-t[1]})`; };
const Scene:React.FC<{shot:number;local:number;frame:number}> = ({shot,local,frame}) => {
  const p=smooth(local,0,89);
  const boatX=[170,280,430,520,650,790,965,965,965,965,965,965][shot];
  const boatY=[1140,1140,1140,1135,1130,1120,1110,1110,1110,1110,1110,1110][shot];
  const boatX2=boatX+(shot===1?180*p:shot===2?100*p:shot===3?30*p:0);
  const boatY2=boatY+(shot===1?-8*Math.sin(p*Math.PI*2):0);
  const waterFlow=shot>=5?1:shot>=3?.65:.25;
  const plantGrowth=shot>=10?smooth(local,0,89):shot===9?smooth(local,55,89)*.18:0;
  return (
    <g>
      <g transform={cameraForShot(shot)}>
      <Street frame={frame}/>
      <Gutter frame={frame} flow={waterFlow}/>
      {shot<=2 && <g transform={`translate(${shot===0?0:-100*p} 0)`}><path d="M520 1110 Q570 1030 650 1090 Q690 1125 720 1150" fill="none" stroke="#526E58" strokeWidth="26" strokeLinecap="round"/><path d="M540 1095 Q590 1040 650 1088" fill="none" stroke="#87A36D" strokeWidth="8"/></g>}
      {/* The boat passes the drain independently; no leaf or obstruction redirects runoff. */}
      {/* Runoff is shown only as local surface wetness and pools near the plant.
          No continuous river-to-plant ribbon or connector is drawn; the boat is unrelated. */}
      {/* Rain runoff advances through separate shallow patches over time, never a continuous channel. */}
      {shot>=5 && <g opacity={smooth(local,0,48)*.96}>
        {/* Broad, shallow wet pavement: irregular overlapping edges, never a hose-like route. */}
        {shot>=5 && <g opacity={shot===5?1:.72}>
          <path d="M62 1205 Q105 1175 164 1191 Q211 1202 218 1234 Q202 1261 145 1257 Q83 1251 62 1205Z" fill="#4CA9B5" opacity=".72"/>
          <path d="M360 1225 Q407 1193 470 1208 Q525 1220 532 1251 Q512 1280 449 1277 Q385 1270 360 1225Z" fill="#4CA9B5" opacity=".68"/>
          <path d="M720 1200 Q770 1175 827 1194 Q875 1210 876 1240 Q849 1266 790 1257 Q738 1249 720 1200Z" fill="#4CA9B5" opacity=".66"/>
          <path d="M88 1202 Q130 1186 172 1202 M391 1221 Q444 1202 485 1221 M752 1198 Q800 1184 839 1203" fill="none" stroke="#B9F0E9" strokeWidth="7" strokeLinecap="round" opacity=".8"/>
        </g>}
        {shot>=6 && <g opacity={shot===6?1:.78}>
          <path d="M155 1300 Q205 1268 265 1290 Q318 1310 314 1347 Q289 1376 229 1363 Q173 1352 155 1300Z" fill="#4CA9B5" opacity=".76"/>
          <path d="M452 1322 Q500 1292 561 1311 Q613 1330 609 1366 Q579 1394 520 1382 Q468 1370 452 1322Z" fill="#4CA9B5" opacity=".74"/>
          <path d="M740 1295 Q787 1268 840 1287 Q887 1307 881 1340 Q854 1368 801 1355 Q755 1343 740 1295Z" fill="#4CA9B5" opacity=".7"/>
          <path d="M187 1300 Q230 1285 272 1303 M486 1321 Q530 1305 570 1324 M769 1293 Q814 1278 850 1297" fill="none" stroke="#C4F5EF" strokeWidth="7" strokeLinecap="round" opacity=".84"/>
        </g>}
        {shot>=7 && <g opacity={shot===7?1:.86}>
          <path d="M235 1390 Q276 1358 326 1375 Q374 1393 371 1431 Q345 1460 294 1447 Q250 1436 235 1390Z" fill="#4CA9B5" opacity=".8"/>
          <path d="M355 1408 Q398 1375 449 1394 Q496 1412 489 1448 Q462 1475 413 1461 Q370 1450 355 1408Z" fill="#4CA9B5" opacity=".78"/>
          <path d="M474 1380 Q516 1352 563 1371 Q605 1390 599 1423 Q574 1450 527 1437 Q489 1427 474 1380Z" fill="#4CA9B5" opacity=".74"/>
          <path d="M265 1387 Q307 1371 344 1391 M385 1405 Q425 1389 462 1408 M500 1378 Q540 1365 575 1384" fill="none" stroke="#D2FFF5" strokeWidth="8" strokeLinecap="round" opacity=".88"/>
        </g>}
      </g>}
      {shot>=8 && <g opacity={smooth(local,0,55)}>
        <ellipse cx="390" cy="1512" rx="78" ry="24" fill="#438C98" opacity=".72" transform="rotate(-8 390 1512)"/>
        <ellipse cx="344" cy="1494" rx="34" ry="14" fill="#438C98" opacity=".58" transform="rotate(12 344 1494)"/>
        <ellipse cx="438" cy="1530" rx="42" ry="17" fill="#438C98" opacity=".62" transform="rotate(-16 438 1530)"/>
        <g fill="none" stroke="#D4FFF4" strokeWidth="4" strokeLinecap="round" opacity=".7">
          <path d="M350 1500 q14 -8 26 -2 M400 1520 q16 -9 29 -2 M370 1530 q10 -5 19 -2"/>
        </g>
        <g fill="#B9F5ED" opacity=".55">
          <circle cx={365+Math.sin(frame*.12)*8} cy={1502+Math.cos(frame*.1)*4} r="4"/>
          <circle cx={420+Math.sin(frame*.1)*7} cy={1520+Math.cos(frame*.08)*5} r="4"/>
        </g>
      </g>}
      <g transform={`translate(${shot>=6?0:0} 0)`}><PaperBoat x={boatX2} y={boatY2} scale={shot>=6?.92:1} tilt={shot===1?Math.sin(p*8)*5:shot===3?-16*p:0}/></g>
      
      <g transform={`translate(390 1500)`}>
        <Seedling x={0} y={0} growth={plantGrowth}/>
      </g>
      {shot===8 && <g opacity={1-p*.3}><ellipse cx="390" cy="1515" rx="60" ry="12" fill="#3C302B"/></g>}
      {shot>=9 && <g opacity={smooth(local,10,70)}><ellipse cx="390" cy="1515" rx={30+55*p} ry={8+7*p} fill="#4D9DA0" opacity=".8"/></g>}
      {shot>=10 && <g opacity={plantGrowth}><circle cx="396" cy="1385" r="34" fill="#F3C9D8" opacity=".18"/><circle cx="396" cy="1385" r="10" fill="#F5D77C"/></g>}
      <rect x="0" y="0" width="1080" height="1920" fill="url(#vignette)" opacity=".32"/>
      </g>
    </g>
  );
};

export const PaperBoatEpisode:React.FC = () => {
  const frame=useCurrentFrame();
  const {fps}=useVideoConfig();
  const shot=Math.min(11,Math.floor(frame/SHOT));
  const local=frame-shot*SHOT;
  const fadeIn=interpolate(frame,[0,12],[0,1],clamp);
  const fadeOut=interpolate(frame,[1428,1439],[1,0],clamp);
  const scale=shot===0?interpolate(local,[0,89],[1.06,1.0],clamp):shot===11?interpolate(local,[0,89],[1.12,1.0],clamp):1;
  return <AbsoluteFill style={{background:palette.night,overflow:'hidden'}}>
    <svg width="100%" height="100%" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMid slice">
      <rect width={W} height={H} fill={palette.night}/>
      <defs>
        <linearGradient id="streetAtmosphere" x1="0" y1="0" x2="0.9" y2="1"><stop stopColor="#314B58"/><stop offset=".48" stopColor="#263B47"/><stop offset="1" stopColor="#172B36"/></linearGradient>
        <linearGradient id="asphaltBase" x1="0" y1="0" x2="0.1" y2="1"><stop stopColor="#465A62"/><stop offset=".35" stopColor="#334852"/><stop offset="1" stopColor="#1D303B"/></linearGradient>
        <linearGradient id="edgeShade" x1="0" y1="0" x2="1" y2="0"><stop stopColor="#07131C" stopOpacity=".7"/><stop offset=".5" stopColor="#07131C" stopOpacity="0"/><stop offset="1" stopColor="#07131C" stopOpacity=".55"/></linearGradient>
        <pattern id="asphaltGrain" width="42" height="38" patternUnits="userSpaceOnUse"><circle cx="5" cy="8" r="1.5" fill="#B7C4C2" opacity=".18"/><circle cx="24" cy="29" r="1.2" fill="#0B1C25" opacity=".3"/><path d="M12 20 l7 -2 M33 7 l4 1" stroke="#B4C5C2" strokeWidth="1" opacity=".13"/></pattern>
        <radialGradient id="vignette"><stop offset="45%" stopColor="#07121B" stopOpacity="0"/><stop offset="100%" stopColor="#07121B" stopOpacity=".72"/></radialGradient>
        <linearGradient id="waterGlow" x1="0" x2="1"><stop stopColor="#A6F3E9"/><stop offset="1" stopColor="#3A9EBA"/></linearGradient>
      </defs>
      <g transform={`translate(540 960) scale(${scale}) translate(-540 -960)`}>
        <Scene shot={shot} local={local} frame={frame}/>
      </g>
      <Rain frame={frame}/>
    </svg>
    <AbsoluteFill style={{background:'#07121B',opacity:1-fadeIn+1-fadeOut,pointerEvents:'none'}}/>
    <Audio src={staticFile('paper-boat-soundscape.wav')} volume={0.9}/>
  </AbsoluteFill>;
};
