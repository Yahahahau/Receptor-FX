"""Python port of ReceptorFX.hxc stepRig (v0.1.4). Same equations, same constants.
Used (a) to tune constants and (b) by the showcase renderer. NOT the game itself."""
import math
DIR_X=[-1,0,0,1]; DIR_Y=[0,1,-1,0]
OFF,PD,DIRL,BOUNCE,POP,RECOIL,ORBIT,ECHO,SHOCK,CASC=range(10)
MAX_ELAPSED=0.1; SUB_STEP=1/120; MAX_STEPS=3
ORBIT_SIGN=[-1,1,-1,1]; ORBIT_AMP=[22,17,17,22]; ORBIT_R=[26,30,30,26]
ECHO_K=[300,170,100]; ECHO_A=[0.5,0.32,0.18]
RING_DUR=0.34
class Rig:
    def __init__(s):
        z=lambda v=0.0:[v]*4
        s.held=[False]*4; s.prev=[False]*4
        s.px=z();s.py=z();s.vx=z();s.vy=z()
        s.sx=z(1.0);s.sy=z(1.0);s.vsx=z();s.vsy=z()
        s.ang=z();s.vang=z()
        s.tp=[99.0]*4
        s.ct=[-999.0]*4; s.cs=z(); s.csc=z(1.0); s.al=z(1.0)
        s.resting=[True]*4
        s.cool=0.0
        s.ex=[0.0]*12;s.ey=[0.0]*12;s.esx=[1.0]*12;s.evx=[0.0]*12;s.evy=[0.0]*12;s.evsx=[0.0]*12
        s.eact=[False]*12
        s.rt=[-1.0]*4; s.rstr=[1.0]*4
        s.press_events=[]  # lane indices that had a genuine press this step
        s.out=[None]*4
def step(r,elapsed,style):
    r.press_events=[]
    if elapsed<=0: return
    if elapsed>MAX_ELAPSED: elapsed=MAX_ELAPSED
    steps=min(MAX_STEPS,max(1,math.ceil(elapsed/SUB_STEP))); h=elapsed/steps
    k0,z0=700,1.0
    if style==PD: k0,z0=900,1.0
    elif style==DIRL: k0,z0=700,0.9
    elif style==BOUNCE: k0,z0=420,0.28
    elif style==POP: k0,z0=650,0.55
    elif style==RECOIL: k0,z0=900,0.40
    elif style==ORBIT: k0,z0=620,0.34
    elif style==ECHO: k0,z0=900,0.60
    elif style==SHOCK: k0,z0=620,0.50
    elif style==CASC: k0,z0=700,0.50
    if r.cool>0: r.cool-=elapsed
    for i in range(4):
        held=r.held[i]; jp=held and not r.prev[i]; r.prev[i]=held
        if jp: r.tp[i]=0.0; r.press_events.append(i)
        elif r.tp[i]<50: r.tp[i]+=elapsed
        tx=ty=0.0; tsx=tsy=1.0; k=k0; zeta=z0
        t=r.tp[i]
        if held:
            if style==PD: ty=7; tsx=tsy=0.9
            elif style==DIRL: tx=DIR_X[i]*14; ty=DIR_Y[i]*14
            elif style==BOUNCE: tsx=tsy=0.94
            elif style==POP: tx=DIR_X[i]*9; ty=DIR_Y[i]*9; tsx=tsy=1.07
            elif style==RECOIL:
                if t<RECOIL_A:
                    tx=-DIR_X[i]*RECOIL_BACK; ty=-DIR_Y[i]*RECOIL_BACK; tsx=tsy=0.95; k=1500; zeta=0.9
                elif t<RECOIL_B:
                    tx=DIR_X[i]*RECOIL_FWD; ty=DIR_Y[i]*RECOIL_FWD; tsx=tsy=1.05
                else:
                    tx=DIR_X[i]*3; ty=DIR_Y[i]*3; tsx=tsy=0.97
            elif style==ECHO: tx=DIR_X[i]*10; ty=DIR_Y[i]*10; tsx=tsy=1.03
            elif style==CASC: tsx=tsy=1.04
        if jp:
            if style==BOUNCE: r.vsx[i]+=5.5; r.vsy[i]-=5.5
            elif style==POP:
                r.vx[i]+=DIR_X[i]*260; r.vy[i]+=DIR_Y[i]*260; r.vsx[i]+=2.2; r.vsy[i]+=2.2
            elif style==ORBIT: r.vang[i]+=ORBIT_SIGN[i]*ORBIT_V[i]
            elif style==ECHO:
                r.vx[i]+=DIR_X[i]*ECHO_IMP; r.vy[i]+=DIR_Y[i]*ECHO_IMP; r.vsx[i]+=1.6; r.vsy[i]+=1.6
            elif style==SHOCK:
                r.vsx[i]+=SHOCK_IMP; r.vsy[i]+=SHOCK_IMP
                r.rstr[i]=0.6 if (r.rt[i]>=0 and r.rt[i]<0.12) else 1.0
                r.rt[i]=0.0
            elif style==CASC:
                r.vsx[i]+=3.4; r.vsy[i]+=3.4
                if r.cool<=0:
                    r.cool=0.09
                    for j in range(4):
                        d=abs(j-i)
                        if d==0 or r.held[j]: continue
                        if r.ct[j]<CASC_DUR and r.ct[j]>-900: continue
                        r.ct[j]=-d*0.05; r.cs[j]=[1.0,0.62,0.38][d-1]
            r.resting[i]=False
        if held: r.resting[i]=False
        # cascade envelope (time driven)
        csc=1.0; al=1.0; casc_active=False
        if style==CASC:
            if r.ct[i]>-900 and r.ct[i]<CASC_DUR:
                r.ct[i]+=elapsed; casc_active=True
                u=r.ct[i]/CASC_DUR
                if u>=1.0: r.ct[i]=-999.0; casc_active=False
                elif u>0:
                    e=0.5*(1-math.cos(2*math.pi*u))
                    csc=1+0.05*r.cs[i]*e; al=1-0.16*r.cs[i]*e
                elif u<=0: casc_active=True
        r.csc[i]=csc; r.al[i]=al
        if style==SHOCK and r.rt[i]>=0:
            r.rt[i]+=elapsed
            if r.rt[i]>=RING_DUR: r.rt[i]=-1.0
        # echo activity keeps lane alive
        if r.resting[i] and not casc_active and not any(r.eact[i*3:i*3+3]) and abs(r.ang[i])<0.05 and r.rt[i]<0:
            r.out[i]=(0.0,0.0,1.0,1.0,0.0,1.0)
            continue
        c=2*zeta*math.sqrt(k)
        px,py,vx,vy=r.px[i],r.py[i],r.vx[i],r.vy[i]
        sx,sy,vsx,vsy=r.sx[i],r.sy[i],r.vsx[i],r.vsy[i]
        a,va=r.ang[i],r.vang[i]
        for _ in range(steps):
            vx+=(-k*(px-tx)-c*vx)*h; vy+=(-k*(py-ty)-c*vy)*h
            vsx+=(-k*(sx-tsx)-c*vsx)*h; vsy+=(-k*(sy-tsy)-c*vsy)*h
            va+=(-k*a-c*va)*h
            px+=vx*h; py+=vy*h; sx+=vsx*h; sy+=vsy*h; a+=va*h
        sx=min(1.6,max(0.5,sx)); sy=min(1.6,max(0.5,sy))
        if style==ORBIT:
            th=a*math.pi/180; R=ORBIT_R[i]; cs_,sn=math.cos(th),math.sin(th)
            px=R*(DIR_X[i]*(cs_-1)-DIR_Y[i]*sn); py=R*(DIR_X[i]*sn+DIR_Y[i]*(cs_-1))
            vx=vy=0.0
        if (not held and abs(px)<0.05 and abs(py)<0.05 and abs(sx-1)<0.001 and abs(sy-1)<0.001
            and abs(vx)<0.5 and abs(vy)<0.5 and abs(vsx)<0.01 and abs(vsy)<0.01
            and abs(a)<0.05 and abs(va)<0.5 and not casc_active):
            px=py=vx=vy=0.0; sx=sy=1.0; vsx=vsy=0.0; a=va=0.0; r.resting[i]=True
        r.px[i],r.py[i],r.vx[i],r.vy[i]=px,py,vx,vy
        r.sx[i],r.sy[i],r.vsx[i],r.vsy[i]=sx,sy,vsx,vsy
        r.ang[i],r.vang[i]=a,va
        # echo chase
        if style==ECHO:
            for e in range(3):
                n=i*3+e; ke=ECHO_K[e]; ce=2*0.85*math.sqrt(ke)
                ex,ey,esx,evx,evy,evsx=r.ex[n],r.ey[n],r.esx[n],r.evx[n],r.evy[n],r.evsx[n]
                for _ in range(steps):
                    evx+=(-ke*(ex-px)-ce*evx)*h; evy+=(-ke*(ey-py)-ce*evy)*h
                    evsx+=(-ke*(esx-sx)-ce*evsx)*h
                    ex+=evx*h; ey+=evy*h; esx+=evsx*h
                sep=abs(ex-px)+abs(ey-py)+60*abs(esx-sx)
                r.ex[n],r.ey[n],r.esx[n],r.evx[n],r.evy[n],r.evsx[n]=ex,ey,esx,evx,evy,evsx
                r.eact[n]=sep>0.3 or abs(evx)>1 or abs(evy)>1
        r.out[i]=(px,py,sx*csc,sy*csc,a,al)
RECOIL_A=0.05; RECOIL_B=0.17; RECOIL_BACK=7; RECOIL_FWD=6
ORBIT_V=[960,830,830,960]
ECHO_IMP=300; SHOCK_IMP=4.2; CASC_DUR=0.26
