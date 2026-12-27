"""3 angles nobody tuned for + frames while moving (real W key and turning) + per-frame camera numbers. About 40 s. Writes Saved/FR_Review/motion/*.png
builtins.FR_PARTS='angles' or 'walk' runs one part only."""
import fr_bot,asyncio,math,base64,os,importlib,builtins,time
importlib.reload(fr_bot); PART=getattr(builtins,'FR_PARTS','all'); OUT=TOOLS+'/../Saved/FR_Review/motion'; os.makedirs(OUT,exist_ok=True)
b=fr_bot.Bot(CT); RESULT={'log':[],'files':[]}
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
async def shot(n):
    d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=1280); open(OUT+'/'+n+'.png','wb').write(base64.b64decode(d['image']['data'])); RESULT['files'].append(n)
async def put(x,y,p,yaw,settle):
    b.c.set_actor_location(unreal.Vector(x,y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw)); await asyncio.sleep(settle)
S=[]; T0=time.time()
def tick(dt):
    try: t=b.p('Camera').get_world_transform(); r=t.rotation.rotator(); S.append((time.time()-T0,dt,t.translation.x,t.translation.y,t.translation.z,r.pitch,r.yaw,r.roll,b.c.get_velocity().length()))
    except Exception: pass
H=None
try:
    await b.start('PlayMode_InEditorFloating',1.0); unreal.SystemLibrary.execute_console_command(b.w,'r.ScreenPercentage 100')
    vs=b.pc.get_viewport_size(); b.note('viewport %s'%(vs,))
    if min(vs)<1000: raise Exception('play window is not 1080p')
    await asyncio.sleep(4.5)
    if PART in ('all','angles'):
        await put(1180,30,-14,180,2.0); await shot('n1_look_back'); b.note('n1')
        await put(560,-55,-48,28,1.8); await shot('n2_floor'); b.note('n2')
        await put(930,60,12,-62,1.8); await shot('n3_wall_up'); b.note('n3')
    if PART in ('all','walk'):
        await put(180,-10,-3,0,1.2); H=unreal.register_slate_post_tick_callback(tick)
        k=asyncio.ensure_future(b.key('W',4.0)); await asyncio.sleep(.5)
        for i in range(6): await shot('m%d_walk'%(i+1)); await asyncio.sleep(.12)
        await k; b.note('walk end'); y0=b.pc.get_control_rotation().yaw
        for i in range(3):
            for j in range(4): b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=-3,yaw=y0+(i*4+j+1)*5)); await asyncio.sleep(.016)
            await shot('m%d_turn'%(i+7))
        await asyncio.sleep(1.5); b.note('rest')
except Exception as e: RESULT['err']=repr(e)[:900]
if H: unreal.unregister_slate_post_tick_callback(H)
import json; json.dump(S,open(OUT+'/camera.json','w')); RESULT['samples']=len(S); RESULT['log']=b.log
await b.stop()
