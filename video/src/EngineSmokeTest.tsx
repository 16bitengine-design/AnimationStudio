import React from 'react';
import {MotionLayer} from './MotionLayer';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

const cyan = '#72E5E0';
const ink = '#07111F';

export const EngineSmokeTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entrance = spring({frame, fps, config:{damping:16, stiffness:90}});
  const orbit = frame * 2.4;
  const pulse = 1 + Math.sin(frame / 8) * 0.035;
  const glow = interpolate(Math.sin(frame / 12),[-1,1],[0.28,0.72]);

  return (
    <AbsoluteFill style={{background:ink, color:'#F4F7FA', fontFamily:'Arial, sans-serif', overflow:'hidden'}}>
      <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 42%, #17364B 0%, #0B1A2A 42%, #050B14 100%)'}} />
      <AbsoluteFill style={{opacity:0.12, backgroundImage:'linear-gradient(rgba(114,229,224,.22) 1px, transparent 1px), linear-gradient(90deg, rgba(114,229,224,.22) 1px, transparent 1px)', backgroundSize:'48px 48px', transform:'perspective(700px) rotateX(58deg) scale(1.8)', transformOrigin:'center 65%'}} />
      <div style={{position:'absolute',top:190,left:0,right:0,textAlign:'center',fontSize:19,letterSpacing:8,color:cyan,fontWeight:700,opacity:entrance}}>
        ANIMATION STUDIO
      </div>
      <div style={{position:'absolute',top:270,left:0,right:0,textAlign:'center',fontSize:15,letterSpacing:4,color:'#A8B8C9',opacity:entrance}}>
        CLOUD RENDER ENGINE TEST
      </div>
      <div style={{position:'absolute',width:440,height:440,left:140,top:420,borderRadius:'50%',border:'1px solid rgba(114,229,224,.24)',transform:`scale(${pulse}) rotate(${orbit}deg)`,boxShadow:`0 0 70px rgba(70,210,220,${glow*.22}), inset 0 0 70px rgba(70,210,220,.08)`}} />
      <div style={{position:'absolute',width:330,height:330,left:195,top:475,borderRadius:'50%',border:'2px solid rgba(114,229,224,.45)',transform:`rotate(${-orbit*1.6}deg) scale(${pulse})`}} />
      <MotionLayer keyframes={[
        {frame:0,x:-28,y:20,rotation:-18,scale:0.82,opacity:0.55},
        {frame:45,x:0,y:-24,rotation:180,scale:1.08,opacity:1},
        {frame:89,x:28,y:12,rotation:360,scale:0.94,opacity:0.8},
      ]}>
        <div style={{position:'absolute',width:190,height:190,left:265,top:545,borderRadius:'50%',background:'radial-gradient(circle at 35% 30%, #C6FFFF 0%, #72E5E0 18%, #197B91 58%, #0A263E 100%)',boxShadow:`0 0 ${40+glow*50}px rgba(80,225,225,.5)`,transform:`scale(${entrance})`}} />
      </MotionLayer>
      {[0,1,2].map((i)=> {
        const angle=(orbit*(i%2===0?1:-1)+i*120)*Math.PI/180;
        const x=360+Math.cos(angle)*(230+i*12);
        const y=640+Math.sin(angle)*(230+i*12);
        return <div key={i} style={{position:'absolute',left:x-9,top:y-9,width:18,height:18,borderRadius:'50%',background:i===1?'#F6C66A':cyan,boxShadow:'0 0 24px currentColor'}} />;
      })}
      <div style={{position:'absolute',bottom:235,left:0,right:0,textAlign:'center',fontSize:28,fontWeight:700,letterSpacing:2,opacity:entrance}}>
        FRAME BY FRAME
      </div>
      <div style={{position:'absolute',bottom:190,left:0,right:0,textAlign:'center',fontSize:14,letterSpacing:3,color:'#A8B8C9',opacity:entrance}}>
        9:16 · 30 FPS · 3 SECONDS
      </div>
      <div style={{position:'absolute',bottom:95,left:0,right:0,textAlign:'center',fontSize:11,letterSpacing:2,color:'#668094'}}>
        INTERNAL ENGINE TEST — NOT A PUBLISHED EPISODE
      </div>
    </AbsoluteFill>
  );
};
