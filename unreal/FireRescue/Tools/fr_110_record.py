"""Gameplay video: one whole run at a human pace (same moves as fr_100), filmed by ffmpeg's window capture on the graphics card (60 fps, no cursor), game sound by the engine.
builtins.FR_STEP = 'all' (whole run in one call of about 80 s, so no hitches between calls), or 'test' (9 s of the opening only).
The game is paused for the moment ffmpeg needs to attach, so the opening is complete. Writes Saved/FR_Review/video/<set>/raw.mkv, log.json and Saved/BouncedWavFiles/FR_Review/video/<set>.wav.
Nothing in the game is changed; play-window size, console variable and save file are put back. Edit it afterwards with tools/loopa/makevideo.py."""
import subprocess,ctypes,glob,fr_bot,asyncio,importlib,os,time,math,json,base64,builtins,shutil,random
STEP=getattr(builtins,'FR_STEP','all'); SET='test' if STEP=='test' else 'run'; FIRST=LAST=True
OUT=TOOLS+'/../Saved/FR_Review/video/'+SET; SAV=TOOLS+'/../Saved/SaveGames/FireRescue.sav'; CV='au.DisableAppVolume'
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); RESULT={}
AM=unreal.AudioMixerLibrary if hasattr(unreal,'AudioMixerLibrary') else unreal.AudioMixerBlueprintLibrary
def cvar(v): unreal.SystemLibrary.execute_console_command(None,'%s %s'%(CV,v))
if FIRST:
    if LES.is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
    if getattr(getattr(builtins,'FR_B',None),'fl',None): builtins.FR_B.fl.close()
    importlib.reload(fr_bot); shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT,exist_ok=True)
    b=builtins.FR_B=fr_bot.Bot(CT); b.had=os.path.exists(SAV); b.old=unreal.SystemLibrary.get_console_variable_string_value(CV) or '0'
    if b.had: shutil.copy2(SAV,SAV+'.testcopy')
    b.ev=[]; b.sm=[]; b.last={}; b.h=None; b.t0=None; b.bad=set()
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
        t=T(); a=get(b.c,'AlarmT'); st['pcinput']=lastinput()
        for k,v in st.items():
            if b.last.get(k,'?')!=v: b.ev.append((t,k,v)); b.last[k]=v
        if a is not None:
            if a>b.last.get('_a',0)+.3: b.ev.append((t,'airbuzz',round(get(b.c,'Air') or 0,1)))
            b.last['_a']=a
        b.sm.append((t,round(dt,4),round(cam.translation.x,1),round(cam.translation.y,1),round(cam.translation.z,2),round(r.pitch,2),round(r.yaw,2),round(r.roll,2),round(get(b.c,'Air') or 0,2),round(s.x),round(s.y),round(get(f1,'FlareAmount') or 0,2),round(get(f2,'FlareAmount') or 0,2)))
    except Exception as e: b.bad.add(repr(e)[:150])
class LI(ctypes.Structure): _fields_=[('s',ctypes.c_uint),('t',ctypes.c_uint)]
def lastinput(): l=LI(); l.s=8; ctypes.windll.user32.GetLastInputInfo(ctypes.byref(l)); return l.t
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
    d=b.p('bWarnNear') or any(f.get_editor_property('FireState')==2 and f.get_distance_to(b.c)<650 for f in b.fires.values()); c=b.c.get_editor_property('character_movement').is_crouching()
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
PS=unreal.get_default_object(unreal.LevelEditorPlaySettings); PK=('new_window_width','new_window_height','new_window_position')
def window():
    u=ctypes.windll.user32; me=os.getpid(); out=[]
    @ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
    def f(h,_):
        p=ctypes.c_ulong(); u.GetWindowThreadProcessId(ctypes.c_void_p(h),ctypes.byref(p)); t=ctypes.create_unicode_buffer(300); u.GetWindowTextW(ctypes.c_void_p(h),t,300)
        if p.value==me and u.IsWindowVisible(ctypes.c_void_p(h)): out.append((h,t.value))
        return True
    u.EnumWindows(f,None); return out
async def begin():
    ff=TOOLS+'/../Saved/FR_Work/ffmpeg_bin/ffmpeg.exe'  # Gyan.FFmpeg 9.1, checksum checked; a tool only, not part of the repo
    before={h for h,_ in window()}; b.ps=(1920,1080,unreal.IntPoint(640,330)); cvar(1)
    for k,v in zip(PK,(1920,1078,unreal.IntPoint(320,120))): PS.set_editor_property(k,v)
    await b.start('PlayMode_InEditorFloating',.05); unreal.GameplayStatics.set_game_paused(b.w,True); RESULT['paused_at']=unreal.GameplayStatics.get_time_seconds(b.w)
    new=[x for x in window() if x[0] not in before and x[1]]; RESULT['window']=new; h=new[0][0]
    b.fl=open(OUT+'/ffmpeg.log','wb')
    b.ff=subprocess.Popen([ff,'-hide_banner','-y','-filter_complex','gfxcapture=hwnd=%d:capture_cursor=0:capture_border=0:max_framerate=60'%h,'-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','14','-b:v','0','-fps_mode','passthrough','-t','110',OUT+'/raw.mkv'],stdin=subprocess.PIPE,stdout=b.fl,stderr=subprocess.STDOUT,creationflags=0x08000000)
    t=time.time()
    while time.time()-t<8 and not(os.path.exists(OUT+'/raw.mkv') and 'frame=' in open(OUT+'/ffmpeg.log',errors='replace').read()): await asyncio.sleep(.1)
    if b.ff.poll() is not None: raise Exception('ffmpeg stopped: '+open(OUT+'/ffmpeg.log',errors='replace').read()[-900:])
    RESULT['attach_s']=round(time.time()-t,2); await asyncio.sleep(.6)
    b.pc.set_ignore_look_input(True); b.t0=time.time(); AM.start_recording_output(b.w,120.0); unreal.GameplayStatics.set_game_paused(b.w,False); b.h=unreal.register_slate_post_tick_callback(tick); b.note('viewport %s'%(b.pc.get_viewport_size(),))
S=None
try:
    if FIRST: await begin()
    if STEP=='test': await asyncio.sleep(6); await b.key('T'); await asyncio.sleep(1.5); await b.key('T'); await asyncio.sleep(1)
    if STEP=='all':
        await asyncio.sleep(5.2); await turn(-38,4,.7); await asyncio.sleep(1.6); await turn(34,2,.9); await asyncio.sleep(1.8); await turn(0,0,.5)
        await walk(420,-10); await asyncio.sleep(.6); await b.key('T'); await asyncio.sleep(2.2); await b.key('T'); await walk(760,-25); await walk(1130,-35); await walk(1262,-10)
    if STEP=='all':
        yw,p=to(1405,0,130); await turn(yw,p,.5); await b.key('T'); await asyncio.sleep(2.0); await b.key('T'); await asyncio.sleep(.6); pass
        for i in range(3):
            await b.key('LeftMouseButton'); t=time.time(); await asyncio.sleep(1.15 if i<2 else .1)
            while b.door.get_editor_property('Hits')<=i and time.time()-t<2: await asyncio.sleep(.03)
            if b.door.get_editor_property('Hits')<=i: raise Exception('axe hit %d missed, view %s'%(i+1,b.pc.get_control_rotation()))
        t=time.time()
        while time.time()-t<4.6: await react(); await asyncio.sleep(.05)
        b.note('broken %s'%b.door.get_editor_property('bBroken'))
        await walk(1500,10); yw,p=to(1590,246,75); await turn(yw,p,.8); await asyncio.sleep(1.3)  # a look at the burning sofa
        await walk(1690,60)
        await turn(-35,0,.6); await asyncio.sleep(.6)
        for q in((1850,85),(1935,5)): await walk(*q)
        yw,p=to(2085,0,110); await turn(yw,p,.5); await asyncio.sleep(.5); await b.key('E'); await asyncio.sleep(1.3); await b.go(2010,0); yw,p=to(2150,0,100); await turn(yw,p,.5); await asyncio.sleep(1.0); await b.key('E'); await asyncio.sleep(2.4); b.note('leading %s'%b.gm.get_editor_property('bLeading'))
    if STEP=='all':
        for q in((1850,85),(1700,60),(1500,10)): await walk(*q)
        yw,p=to(300,0); await turn(yw,-3,.5); await b.key('T'); await asyncio.sleep(1.6); await b.key('T')
        for q in((1300,-10),(1120,-55),(860,-60),(500,0)): await walk(*q)
        yw,p=to(b.surv.get_actor_location().x,b.surv.get_actor_location().y,120); await turn(yw,p,.7); await asyncio.sleep(.8)
        for q in((150,0),(-150,0)): await walk(*q)
        await walk(-330,0); await asyncio.sleep(9.5); b.note('END RunState %d time %.1f best %.1f flares %d auto %s'%(b.gm.get_editor_property('RunState'),b.gm.get_editor_property('RunTime'),b.gm.get_editor_property('BestTime'),b.p('FlaresTaken'),[f.get_editor_property('bAutoFlare') for f in b.fires.values()]))
except Exception as e: RESULT['err']=repr(e)[:900]
if LAST or 'err' in RESULT:
    if b.h: unreal.unregister_slate_post_tick_callback(b.h); b.h=None
    try: b.dur=T(); AM.stop_recording_output(b.w,unreal.AudioRecordingExportType.WAV_FILE,SET,'FR_Review/video'); await asyncio.sleep(1.2)
    except Exception as e: RESULT['rec']=repr(e)[:200]
    json.dump({'events':b.ev,'samples':b.sm,'notes':b.log,'dur':getattr(b,'dur',0),'cols':'t dt x y z pitch yaw roll air sx sy flareBranch flareLiving'},open(OUT+'/log.json','w'))
    try:
        if getattr(b,'ff',None): b.ff.stdin.write(b'q'); b.ff.stdin.flush()
        for _ in range(60):
            if not getattr(b,'ff',None) or b.ff.poll() is not None: break
            await asyncio.sleep(.1)
        else: b.ff.kill(); RESULT['ffkill']=True
        RESULT['ff']=open(OUT+'/ffmpeg.log',errors='replace').read()[-1500:]
    except Exception as e: RESULT['ffstop']=repr(e)[:200]
    if getattr(b,'fl',None): b.fl.close()
    try: await b.stop()
    except Exception as e: RESULT['stop']=repr(e)[:200]
    await asyncio.sleep(.5)  # closing the window stores its size in the settings, so put ours back afterwards
    for k,v in zip(PK,getattr(b,'ps',())): PS.set_editor_property(k,v)
    cvar(b.old)
    if b.had: shutil.copy2(SAV+'.testcopy',SAV); os.remove(SAV+'.testcopy')
    elif os.path.exists(SAV): unreal.GameplayStatics.delete_game_in_slot('FireRescue',0)
RESULT['had_save']=b.had; RESULT['log']=b.log; RESULT['bad']=sorted(b.bad); RESULT['events']=len(b.ev); RESULT['dt_ms']=(lambda d:[round(d[len(d)//2],1),round(d[int(len(d)*.95)],1),round(d[-1],1)] if d else 0)(sorted(x[1]*1000 for x in b.sm))
