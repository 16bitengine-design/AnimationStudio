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
  const lift=growth*46;
  return <g transform={`translate(${x} ${y})`}>
    <path d="M-65 20 Q0 4 68 20 L55 52 Q0 64 -55 52 Z" fill={palette.soil}/>
    <path d="M0 17 Q-3 -18 4 -70" fill="none" stroke="#789B63" strokeWidth="13" strokeLinecap="round"/>
    <path d={`M1 -32 Q-72 ${-52-lift*.35} -74 ${-24-lift*.4} Q-36 ${-1-lift*.3} 1 -17 Z`} fill="#6F9C68" stroke="#3D684F" strokeWidth="5"/>
    <path d={`M4 -54 Q67 ${-93-lift*.6} 79 ${-57-lift*.7} Q62 ${-26-lift*.5} 5 -38 Z`} fill="#8DB875" stroke="#4E7B59" strokeWidth="5"/>
    <path d="M-3 -33 Q-40 -28 -64 -24 M5 -53 Q45 -67 72 -57" stroke="#C0D69A" strokeWidth="4" fill="none"/>
    {growth>0.38 && <g transform={`translate(5 ${-88-lift}) scale(${Math.min(1,Math.max(.12,(growth-.25)*1.35))})`}>
      {Array.from({length:6},(_,i)=><ellipse key={i} cx="0" cy="-22" rx="13" ry="25" fill={palette.flower} stroke="#B77C9B" strokeWidth="2" transform={`rotate(${i*60})`}/>)}
      <circle r="13" fill="#F4D36C"/>
    </g>}
  </g>;
};

const Rain:React.FC<{frame:number}> = ({frame}) => <g fill="none" stroke="#B7DCE5" strokeWidth="3.5" strokeLinecap="round" opacity=".48">
  {Array.from({length:150},(_,i)=>{
    const x=(i*173+Math.floor(frame*3.8))%1240-80;
    const y=(i*97+Math.floor(frame*18))%2040-60;
    return <path key={i} d={`M${x} ${y} l22 58`}/>;
  })}
</g>;

const Street:React.FC<{frame:number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="#111E2A"/>
    <path d="M0 0 H1080 V1920 H0Z" fill="#263845"/>
    <path d="M0 0 H1080 V470 Q830 510 600 480 T0 500Z" fill="#1A2B38"/>
    <path d="M0 1260 Q260 1215 510 1250 T1080 1230 V1920 H0Z" fill="#344752"/>
    <path d="M0 1110 Q260 1065 510 1095 T1080 1080" fill="none" stroke="#A1AEB0" strokeWidth="28"/>
    <path d="M0 1140 Q260 1095 510 1125 T1080 1110" fill="none" stroke="#667A82" strokeWidth="8"/>
    <path d="M0 0 H1080 V430 Q790 465 540 445 T0 455Z" fill="#172936"/>
    <path d="M0 455 Q330 430 600 458 T1080 440" fill="none" stroke="#526671" strokeWidth="8"/>
    <g opacity=".3" fill="#A8BBC0">
      {Array.from({length:9},(_,i)=><rect key={i} x={40+i*125} y={80+(i%3)*22} width="56" height="210" rx="5"/>)}
    </g>
    <path d="M0 1180 Q250 1138 500 1170 T1080 1150" fill="none" stroke="#172B36" strokeWidth="26"/>
    <path d="M0 1200 Q250 1158 500 1190 T1080 1170" fill="none" stroke="#8E9DA0" strokeWidth="6"/>
    <path d="M0 1280 Q270 1230 520 1265 T1080 1240" fill="none" stroke="#182A34" strokeWidth="8"/>
  </g>
);

const Gutter:React.FC<{frame:number;flow:number}> = ({frame,flow}) => (
  <g>
    <path d="M0 1180 Q280 1135 540 1170 T1080 1145" fill="none" stroke="#101C26" strokeWidth="90"/>
    <path d="M0 1170 Q280 1125 540 1160 T1080 1135" fill="none" stroke="#526C77" strokeWidth="58"/>
    <path d={`M0 1164 Q280 1120 540 1154 T1080 1129`} fill="none" stroke={palette.water} strokeWidth={12+flow*15} strokeLinecap="round" opacity=".9" strokeDasharray="44 24" strokeDashoffset={-frame*5}/>
    <g transform="translate(850 1090)">
      <rect x="-76" y="-42" width="152" height="90" rx="12" fill="#182832" stroke="#87999E" strokeWidth="10"/>
      {[-52,-17,18,53].map(x=><path key={x} d={`M${x} -35 V40`} stroke="#8EA1A6" strokeWidth="9"/>)}
      <path d="M-80 -8 H80" stroke="#8EA1A6" strokeWidth="9"/>
    </g>
  </g>
);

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
