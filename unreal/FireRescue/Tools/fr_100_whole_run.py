"""Loop B: one whole run at a human pace with the real sound. Frames, game audio and an event log share one clock.
builtins.FR_STEP = 'open' -> 'door' -> 'out' (one play session over three calls, each under 90 s), or 'air' (own session: the last 34 s of air until failing).
Writes Saved/FR_Review/run/<set>/f_<time>.png, log.json and Saved/BouncedWavFiles/FR_Review/run/<set>.wav. The player's save file is put back afterwards."""
import fr_bot,asyncio,importlib,os,time,math,json,base64,builtins,shutil,random
STEP=getattr(builtins,'FR_STEP','open'); SET='air' if STEP=='air' else 'run'; FIRST=STEP in('open','air'); LAST=STEP in('out','air')
OUT=TOOLS+'/../Saved/FR_Review/run/'+SET; SAV=TOOLS+'/../Saved/SaveGames/FireRescue.sav'; CV='au.DisableAppVolume'
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); RESULT={}
AM=unreal.AudioMixerLibrary if hasattr(unreal,'AudioMixerLibrary') else unreal.AudioMixerBlueprintLibrary
def cvar(v): unreal.SystemLibrary.execute_console_command(None,'%s %s'%(CV,v))
if FIRST:
    if LES.is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
    importlib.reload(fr_bot); shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
    b=builtins.FR_B=fr_bot.Bot(CT); b.had=os.path.exists(SAV); b.old=unreal.SystemLibrary.get_console_variable_string_value(CV) or '0'
    if b.had: shutil.copy2(SAV,SAV+'.testcopy')
    b.ev=[]; b.sm=[]; b.last={}; b.iv=1.0; b.h=None; b.t0=None; b.bad=set()
else: b=builtins.FR_B; b.ct=CT
T=lambda: round(time.time()-b.t0,3)
def get(o,n):
    try: return o.get_editor_property(n)
    except Exception: b.bad.add(n); return None
def tick(dt):
    try:
        f1,f2=b.fires['Fire_Branch'],b.fires['Fire_Living']; cam=b.p('Camera').get_world_transform(); r=cam.rotation.rotator(); s=b.surv.get_actor_location()
        st={'run':get(b.gm,'RunState'),'branchfire':get(f1,'FireState'),'livingfire':get(f2,'FireState'),'hits':get(b.door,'Hits'),'broken':get(b.door,'bBroken'),'survivor':get(b.surv,'SurvivorState'),
            'knock':get(b.surv,'KnockCount'),'thermal':get(b.c,'bThermalOn'),'crouched':b.c.get_editor_property('character_movement').is_crouching(),'hint':str(get(b.c,'HintText')),'flarestaken':get(b.c,'FlaresTaken'),'step':get(b.c,'StepCount'),'ending':get(b.c,'bEnding')}
        t=T(); a=get(b.c,'AlarmT')
        for k,v in st.items():
            if b.last.get(k,'?')!=v: b.ev.append((t,k,v)); b.last[k]=v
        if a is not None:
            if a>b.last.get('_a',0)+.3: b.ev.append((t,'airbuzz',round(get(b.c,'Air') or 0,1)))
            b.last['_a']=a
        b.sm.append((t,round(dt,4),round(cam.translation.x,1),round(cam.translation.y,1),round(cam.translation.z,2),round(r.pitch,2),round(r.yaw,2),round(r.roll,2),round(get(b.c,'Air') or 0,2),round(s.x),round(s.y),round(get(f1,'FlareAmount') or 0,2),round(get(f2,'FlareAmount') or 0,2)))
    except Exception as e: b.bad.add(repr(e)[:150])
RUN=[True]
async def sampler():
    while RUN[0]:
        t=T()
        try:
            d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=960); open(OUT+'/f_%06.2f.png'%t,'wb').write(base64.b64decode(d['image']['data']))
        except Exception as e: b.bad.add('shot '+repr(e)[:100])
        await asyncio.sleep(max(.03,b.iv-(T()-t)))
async def turn(yaw,pitch=0,dur=.6):
    r=b.pc.get_control_rotation(); y0,p0=r.yaw,(r.pitch+180)%360-180; dy=(yaw-y0+180)%360-180; t=time.time()
    while True:
        k=min(1,(time.time()-t)/dur); e=k*k*(3-2*k); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p0+(pitch-p0)*e,yaw=y0+dy*e))
        if k>=1: return
        await asyncio.sleep(.012)
def to(x,y,z=None):
    e=b.p('Camera').get_world_location(); r=unreal.MathLibrary.find_look_at_rotation(e,unreal.Vector(x,y,e.z if z is None else z)); return r.yaw,(r.pitch+180)%360-180
async def react():
    """A person: notices a warning about 0.7 s late, then drops; stands up half a second after the flare."""
    d=b.p('bWarnNear') or (bool(b.p('NearFire')) and b.p('NearDist')<430 and b.p('NearFire').get_editor_property('FireState')==2); c=b.c.get_editor_property('character_movement').is_crouching()
    if d and not c: b.ev.append((T(),'bot','notices warning')); await asyncio.sleep(.7); await b.key('C'); b.ev.append((T(),'bot','crouch key')); return True
    if c and not d and not getattr(b,'low',False): await asyncio.sleep(.5); await b.key('C'); return True
    return False
async def walk(x,y,tol=30,limit=22):
    t=time.time()
    while time.time()-t<limit and b.gm.get_editor_property('RunState')==0:
        if await react(): continue
        l=b.c.get_actor_location(); d=math.hypot(l.x-x,l.y-y)
        if d<tol: return True
        dur=min(.8,max(.06,(d-tol*.5)/(125 if b.last.get('crouched') else 200))); yw,_=to(x,y)
        k=asyncio.ensure_future(b.key('W',dur)); await turn(yw,-2,min(.35,dur)); await k
    b.note('walk ended early %d,%d'%(x,y)); return False
async def begin():
    cvar(1); await b.start('PlayMode_InEditorFloating',.05); b.t0=time.time(); AM.start_recording_output(b.w,120.0); b.h=unreal.register_slate_post_tick_callback(tick); vs=b.pc.get_viewport_size(); b.note('viewport %s'%(vs,))
S=None
try:
    if FIRST: await begin()
    S=asyncio.ensure_future(sampler())
    if STEP=='open':
        await asyncio.sleep(5.2); await turn(-38,4,.7); await asyncio.sleep(1.6); await turn(34,2,.9); await asyncio.sleep(1.8); await turn(0,0,.5)
        await walk(420,-10); await asyncio.sleep(.6); await b.key('T'); await asyncio.sleep(2.2); await b.key('T'); await walk(760,-25); await walk(1130,-35); await walk(1262,-10)
    if STEP=='door':
        yw,p=to(1405,0,130); await turn(yw,p,.5); await b.key('T'); await asyncio.sleep(2.0); await b.key('T'); await asyncio.sleep(.6); b.iv=.12
        for i in range(3): await b.key('LeftMouseButton'); await asyncio.sleep(1.15 if i<2 else .1)
        t=time.time()
        while time.time()-t<4.6: await react(); await asyncio.sleep(.05)
        b.iv=1.0; b.note('broken %s'%b.door.get_editor_property('bBroken'))
        for q in((1500,10),(1690,60)): await walk(*q)
        await turn(-35,0,.6); await asyncio.sleep(.6)
        for q in((1850,85),(1935,5)): await walk(*q)
        yw,p=to(2085,0,110); await turn(yw,p,.5); await asyncio.sleep(.5); await b.key('E'); await asyncio.sleep(1.3); await b.go(2010,0); yw,p=to(2150,0,100); await turn(yw,p,.5); await asyncio.sleep(1.0); await b.key('E'); await asyncio.sleep(2.4); b.note('leading %s'%b.gm.get_editor_property('bLeading'))
    if STEP=='out':
        for q in((1850,85),(1700,60),(1500,10)): await walk(*q)
        await b.key('T'); await asyncio.sleep(1.6); await b.key('T')
        for q in((1300,-10),(1120,-55),(860,-60),(500,0)): await walk(*q)
        yw,p=to(b.surv.get_actor_location().x,b.surv.get_actor_location().y,120); await turn(yw,p,.7); await asyncio.sleep(.8)
        for q in((150,0),(-150,0)): await walk(*q)
        b.iv=.5; await walk(-330,0); await asyncio.sleep(9.0); b.note('END RunState %d time %.1f best %.1f flares %d auto %s'%(b.gm.get_editor_property('RunState'),b.gm.get_editor_property('RunTime'),b.gm.get_editor_property('BestTime'),b.p('FlaresTaken'),[f.get_editor_property('bAutoFlare') for f in b.fires.values()]))
    if STEP=='air':
        await asyncio.sleep(3.2); f=b.fires['Fire_Branch'].get_actor_location(); b.c.set_editor_property('FireDrainMultiplier',60.0); b.c.set_actor_location(unreal.Vector(f.x,f.y-60,92),False,False)
        for _ in range(80):
            await asyncio.sleep(.03)
            if b.p('Air')<getattr(builtins,'FR_AIR',36): break
        b.c.set_editor_property('FireDrainMultiplier',1.0); b.c.set_actor_location(unreal.Vector(300,0,92),False,False); b.iv=2.0; b.note('air left')
        t=time.time()
        while b.gm.get_editor_property('RunState')==0 and time.time()-t<45:
            # FR_AIR set = short test: a warning is already running when the air ends
            if hasattr(builtins,'FR_AIR') and b.p('Air')<1.0 and b.last.get('branchfire')==0: b.fires['Fire_Branch'].call_method('TriggerFlare',(2.2,)); b.ev.append((T(),'bot','warning forced')); await asyncio.sleep(.3)
            await asyncio.sleep(.05)
        b.iv=.5; await asyncio.sleep(4.0); b.note('END RunState %d fires auto/state %s'%(b.gm.get_editor_property('RunState'),[(f.get_editor_property('bAutoFlare'),f.get_editor_property('FireState')) for f in b.fires.values()]))
except Exception as e: RESULT['err']=repr(e)[:900]
RUN[0]=False
if S:
    try: await S
    except Exception: pass
if LAST or 'err' in RESULT:
    if b.h: unreal.unregister_slate_post_tick_callback(b.h); b.h=None
    try: b.dur=T(); AM.stop_recording_output(b.w,unreal.AudioRecordingExportType.WAV_FILE,SET,'FR_Review/run'); await asyncio.sleep(1.2)
    except Exception as e: RESULT['rec']=repr(e)[:200]
    json.dump({'events':b.ev,'samples':b.sm,'notes':b.log,'dur':getattr(b,'dur',0),'cols':'t dt x y z pitch yaw roll air sx sy flareBranch flareLiving'},open(OUT+'/log.json','w'))
    try: await b.stop()
    except Exception as e: RESULT['stop']=repr(e)[:200]
    cvar(b.old)
    if b.had: shutil.copy2(SAV+'.testcopy',SAV); os.remove(SAV+'.testcopy')
    elif os.path.exists(SAV): unreal.GameplayStatics.delete_game_in_slot('FireRescue',0)
RESULT['had_save']=b.had; RESULT['log']=b.log; RESULT['bad']=sorted(b.bad); RESULT['events']=len(b.ev); RESULT['shots']=len(os.listdir(OUT))
