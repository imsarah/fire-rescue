"""Stage 4 pilot captures in PIE: hallway section and every door state. VIEWS (list) and RES can be preset in builtins by the caller."""
import fr_bot,asyncio,math,base64,os,importlib,builtins
importlib.reload(fr_bot); VIEWS=getattr(builtins,'FR_VIEWS',['mid','smoke','oblique','door','hit1','hit2','break','after','entrance']); RES=getattr(builtins,'FR_RES',1280)
OUT=TOOLS+'/../Saved/FR_Review/pilot'; os.makedirs(OUT,exist_ok=True); b=fr_bot.Bot(CT); RESULT={'log':[]}
async def shot(n):
    d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=RES); open(OUT+'/'+n+'.png','wb').write(base64.b64decode(d['image']['data'])); b.note(n)
async def pose(x,y,p,yaw,settle=1.0):
    k=math.radians(yaw); b.c.set_actor_location(unreal.Vector(x-8*math.cos(k),y-8*math.sin(k),92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw)); await asyncio.sleep(settle)
P={'entrance':(90,10,-1,0),'mid':(620,-25,-3,7),'smoke':(740,-35,32,14),'oblique':(790,-20,-2,20),'door':(1318,8,-8,-4),'wide':(1180,-20,-3,2)}
try:
    await b.start('PlayMode_InEditorFloating',1.5); unreal.SystemLibrary.execute_console_command(b.w,'r.ScreenPercentage 100'); await asyncio.sleep(3.2)
    for n in VIEWS:
        if n in P: await pose(*P[n]); await shot(n)
        elif n=='hit1': await pose(1290,-8,-7,1,1.2); await b.key('LeftMouseButton',.05); await asyncio.sleep(.42); await shot(n+'_impact'); await asyncio.sleep(.5); await pose(1290,-8,-7,1,.5); await shot(n)
        elif n=='hit2': await b.key('LeftMouseButton',.05); await asyncio.sleep(1.4); await shot(n)
        elif n=='break':
            await b.key('LeftMouseButton',.05)
            for _ in range(200):
                if b.door.get_editor_property('bBroken'): break
                await asyncio.sleep(.01)
            await asyncio.sleep(.15); await shot(n); await asyncio.sleep(.75); await shot('flare')
        elif n=='after': await asyncio.sleep(2.2); await shot(n)
except Exception as e: RESULT['err']=repr(e)[:900]
RESULT['log']=b.log
await b.stop()
