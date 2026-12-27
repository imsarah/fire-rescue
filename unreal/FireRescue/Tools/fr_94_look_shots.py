"""Quick look checks in PIE. builtins.FR_L = {'views':[[name,x,y,pitch,yaw,(opt)eyecrouch]], 'pre':'none|open|broken', 'settle':s, 'res':px, 'cmds':[...]}. Writes Saved/FR_Review/look/*.png"""
import fr_bot,asyncio,math,base64,os,importlib,builtins,time
importlib.reload(fr_bot); F=getattr(builtins,'FR_L',{}); OUT=TOOLS+'/../Saved/FR_Review/look'; os.makedirs(OUT,exist_ok=True); b=fr_bot.Bot(CT); RESULT={'log':[]}
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
async def shot(n):
    d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=F.get('res',960)); open(OUT+'/'+n+'.png','wb').write(base64.b64decode(d['image']['data'])); b.note(n)
def put(x,y,p,yaw):
    k=math.radians(yaw); b.c.set_actor_location(unreal.Vector(x-8*math.cos(k),y-8*math.sin(k),92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw))
try:
    await b.start('PlayMode_InEditorFloating',1.0); cmd=lambda c:unreal.SystemLibrary.execute_console_command(b.w,c)
    for k,v in F.get('mpc',{}).items(): unreal.MaterialLibrary.set_scalar_parameter_value(b.w,load('Materials/MPC_FR_Global'),k,v)
    for c in ['r.ScreenPercentage 100']+F.get('cmds',[]): cmd(c)
    await asyncio.sleep(2.6)
    if F.get('pre')=='broken':
        put(1290,-8,-7,1); await asyncio.sleep(.5)
        for _ in range(3): await b.key('LeftMouseButton',.05); await asyncio.sleep(.9)
        await asyncio.sleep(1.6)
    if F.get('pre') in('open','broken'): b.a('Door_Closet').set_editor_property('bOpen',True)
    for v in F['views']:
        put(*v[1:5])
        if len(v)>5 and 'c' in v[5]: await b.key('C'); 
        if len(v)>5 and 't' in v[5]: await b.key('T')
        await asyncio.sleep(F.get('settle',1.3)); await shot(v[0])
        if len(v)>5 and 'c' in v[5]: await b.key('C')
        if len(v)>5 and 't' in v[5]: await b.key('T')
except Exception as e: RESULT['err']=repr(e)[:900]
RESULT['log']=b.log
await b.stop()
