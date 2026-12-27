"""Stage 4 frame time in PIE at 1080p, uncapped: worst views of the pilot section, a walk, and the flare right after the door breaks."""
import fr_bot,asyncio,math,importlib
importlib.reload(fr_bot); b=fr_bot.Bot(CT); RESULT={'log':[]}
def cmd(c): unreal.SystemLibrary.execute_console_command(b.w,c)
async def pose(x,y,p,yaw): b.c.set_actor_location(unreal.Vector(x,y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw)); await asyncio.sleep(1.0)
async def sample(n,secs=3.0):
    r=[]; t0=asyncio.get_event_loop().time()
    while asyncio.get_event_loop().time()-t0<secs: r.append(await CT('PerfToolset.StatsToolset.GetFrameTimings')); await asyncio.sleep(.03)
    o={'n':len(r)}
    for k in('frameMs','gameThreadMs','renderThreadMs','gpuMs'): v=sorted(q[k] for q in r); o[k]='med %.1f p95 %.1f max %.1f'%(v[len(v)//2],v[int(len(v)*.95)],v[-1])
    RESULT[n]=o
try:
    await b.start('PlayMode_InEditorFloating',1.5)
    RESULT['cap_before']=unreal.SystemLibrary.get_console_variable_float_value('t.MaxFPS'); 
    cmd('r.ScreenPercentage 100'); cmd('t.MaxFPS 0'); cmd('r.VSync 0'); await asyncio.sleep(3.0)
    RESULT['viewport']=str(b.pc.get_viewport_size())
    await pose(620,-25,-3,7); await sample('mid')
    await pose(790,-20,-2,20); await sample('oblique_fire')
    await pose(1290,-8,-7,1); await sample('door')
    RESULT['living']={k:str(b.fires['Fire_Living'].get_editor_property(k)) for k in('bEnabled','FireState','LightIntensity')}
    for _ in range(3): await b.key('LeftMouseButton',.05); await asyncio.sleep(.9)
    await sample('break_and_flare',4.0); RESULT['broken']=b.door.get_editor_property('bBroken')
    await pose(1500,10,-3,10); await sample('apartment')
except Exception as e: RESULT['err']=repr(e)[:700]
finally:
    try: cmd('t.MaxFPS %s'%RESULT.get('cap_before',0))
    except Exception: pass
    await b.stop()
