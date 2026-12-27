"""Frame time in PIE at 1080p, uncapped, with the thermal camera on: at the door and in the closet, plus thermal off at the same spots."""
import fr_bot,asyncio,importlib
importlib.reload(fr_bot); b=fr_bot.Bot(CT); RESULT={'log':[]}
def cmd(c): unreal.SystemLibrary.execute_console_command(b.w,c)
async def pose(x,y,p,yaw): b.c.set_actor_location(unreal.Vector(x,y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw)); await asyncio.sleep(.6)
async def sample(n,secs=2.5):
    r=[]; t0=asyncio.get_event_loop().time()
    while asyncio.get_event_loop().time()-t0<secs: r.append(await CT('PerfToolset.StatsToolset.GetFrameTimings')); await asyncio.sleep(.03)
    o={'n':len(r),'battery':round(b.p('ThermalBattery'),1)}
    for k in('frameMs','gpuMs'): v=sorted(q[k] for q in r); o[k]='med %.1f p95 %.1f max %.1f'%(v[len(v)//2],v[int(len(v)*.95)],v[-1])
    RESULT[n]=o
try:
    await b.start('PlayMode_InEditorFloating',1.5); cap=unreal.SystemLibrary.get_console_variable_float_value('t.MaxFPS')
    cmd('r.ScreenPercentage 100'); cmd('t.MaxFPS 0'); cmd('r.VSync 0'); await asyncio.sleep(3)
    for n,q in(('mid',(620,-25,-3,7)),('door',(1290,-8,-7,1))):
        await pose(*q); await sample(n+'_off'); await b.key('T'); await asyncio.sleep(.6); await sample(n+'_thermal'); await b.key('T'); await asyncio.sleep(.6)
except Exception as e: RESULT['err']=repr(e)[:700]
finally:
    try: cmd('t.MaxFPS %s'%cap)
    except Exception: pass
    await b.stop()
