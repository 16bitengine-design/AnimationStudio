import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const W=1080, H=1920, FPS=30, SHOT=90;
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

const cameraForShot=(shot:number):string=>{ const t=[[540,960,1],[280,1140,1.42],[430,1140,1.5],[520,1135,1.62],[700,1120,1.42],[850,1120,1.32],[850,1150,1.5],[620,1340,1.28],[600,1340,1.25],[390,1500,1.55],[390,1500,1.8],[470,1430,1.25]][shot]; return `translate(540 960) scale(${t[2]}) translate(${-t[0]} ${-t[1]})`; };
const Scene:React.FC<{shot:number;local:number;frame:number}> = ({shot,local,frame}) => {
  const p=smooth(local,0,89);
  const boatX=[170,280,430,520,650,790,850,850,850,850,850,850][shot];
  const boatY=[1140,1140,1140,1135,1130,1120,1080,1080,1080,1080,1080,1080][shot];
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
      {shot>=3 && shot<=6 && <g transform={`translate(${560+22*p} 1100) rotate(${-54*p})`}><path d="M-10 0 Q-100 -95 -140 -20 Q-100 55 -10 0Z" fill="#5D795D" stroke="#314F43" strokeWidth="7"/><path d="M-120 -15 Q-65 -10 -10 0" stroke="#A8B985" strokeWidth="5" fill="none"/></g>}
      {shot>=6 && <g>
        {/* Broad, shallow sheet of overflow with broken edges and pools. No narrow connector. */}
        <path d="M842 1108 C884 1122 894 1160 876 1190 C862 1218 844 1234 832 1254 C814 1282 790 1296 772 1320 C748 1352 724 1362 704 1384 C680 1410 650 1420 628 1442 C600 1470 570 1480 542 1500 C510 1520 482 1540 448 1550 C414 1562 382 1555 356 1538 C340 1524 352 1496 376 1482 C404 1464 432 1456 458 1434 C486 1412 512 1398 538 1376 C566 1352 590 1334 614 1308 C640 1282 664 1266 686 1240 C710 1214 736 1198 758 1174 C780 1150 806 1120 842 1108 Z" fill="#438C98" opacity={shot>=8?.7:.56}/>
        <path d="M846 1122 C866 1140 874 1168 856 1194 C840 1220 820 1240 808 1260 C788 1288 766 1308 746 1332 C720 1360 698 1380 676 1400 C650 1424 624 1442 600 1462 C572 1486 542 1502 514 1520 C486 1538 458 1548 430 1550" fill="none" stroke="#79D2D0" strokeWidth="18" strokeLinecap="round" opacity=".48"/>
        <g fill="#438C98" opacity=".78">
          <ellipse cx="850" cy="1178" rx="54" ry="30" transform="rotate(-24 850 1178)"/>
          <ellipse cx="790" cy="1260" rx="62" ry="34" transform="rotate(-35 790 1260)"/>
          <ellipse cx="710" cy="1340" rx="70" ry="38" transform="rotate(-32 710 1340)"/>
          <ellipse cx="625" cy="1415" rx="72" ry="40" transform="rotate(-30 625 1415)"/>
          <ellipse cx="535" cy="1485" rx="78" ry="42" transform="rotate(-25 535 1485)"/>
          <ellipse cx="430" cy="1520" rx="94" ry="44" transform="rotate(-12 430 1520)"/>
          <ellipse cx="390" cy="1510" rx={shot>=9?112:76} ry={shot>=9?38:26}/>
        </g>
        <g fill="none" stroke="#D4FFF4" strokeWidth="5" strokeLinecap="round" opacity=".72">
          <path d="M820 1170 q18 -14 34 -6 M766 1250 q20 -14 38 -5 M690 1330 q18 -13 36 -4 M606 1400 q22 -12 38 -4 M512 1472 q20 -12 38 -3 M414 1500 q18 -8 34 -2"/>
          <path d="M800 1290 q-8 15 -22 18 M650 1445 q-10 16 -26 18 M470 1540 q-12 8 -24 4"/>
        </g>
        <g fill="#B9F5ED" opacity=".5">
          <circle cx={820+Math.sin(frame*.12)*18} cy={1200+Math.cos(frame*.1)*9} r="5"/>
          <circle cx={690+Math.sin(frame*.1)*16} cy={1350+Math.cos(frame*.08)*10} r="6"/>
          <circle cx={540+Math.sin(frame*.09)*18} cy={1460+Math.cos(frame*.11)*8} r="5"/>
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
  const fadeOut=interpolate(frame,[1068,1079],[1,0],clamp);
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
