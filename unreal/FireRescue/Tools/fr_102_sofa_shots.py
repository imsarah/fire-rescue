"""4 fixed close views of the living room sofa. Breaks the door like fr_90 so the fire on the sofa is lit. Writes Saved/FR_Review/sofa/s1..s4.png"""
import fr_bot,asyncio,math,base64,importlib,os,time
importlib.reload(fr_bot); b=fr_bot.Bot(CT); RESULT={'log':[]}; out=TOOLS+'/../Saved/FR_Review/sofa'; os.makedirs(out,exist_ok=True)
D=load('Data/DA_FR_ReviewCameras'); trs=D.get_editor_property('CameraTransforms')
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
# x, y, pitch, yaw : whole front / unburnt end / burnt end / down on the seat
POSES=(('s1_front',1560,40,-22,90),('s2_clean_end',1450,95,-27,50),('s3_burnt_end',1700,75,-24,128),('s4_seat',1535,125,-42,82))
try:
    await b.start('PlayMode_InEditorFloating',2.0); unreal.SystemLibrary.execute_console_command(b.w,'r.ScreenPercentage 100'); vs=b.pc.get_viewport_size()
    if min(vs)<1000: raise Exception('play window is not 1080p: %s'%(vs,))
    await asyncio.sleep(4)
    t=trs[5]; r=t.rotation.rotator(); l=t.translation; b.c.set_actor_location(unreal.Vector(l.x-8,l.y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=r.pitch,yaw=r.yaw)); await asyncio.sleep(1.2)
    for k in range(5):
        h=b.door.get_editor_property('Hits'); await b.key('LeftMouseButton',0.05); t0=time.time()
        while b.door.get_editor_property('Hits')==h and time.time()-t0<1.2: await asyncio.sleep(.01)
        if b.door.get_editor_property('bBroken'): break
        await asyncio.sleep(max(0,.85-(time.time()-t0)))
    else: raise Exception('door not broken after 5 swings')
    await asyncio.sleep(3)
    for n,x,y,p,yw in POSES:
        b.c.set_actor_location(unreal.Vector(x,y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yw)); await asyncio.sleep(2.6)
        d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=1280); open(out+'/'+n+'.png','wb').write(base64.b64decode(d['image']['data'])); b.note(n)
except Exception as e: RESULT['err']=repr(e)[:700]
RESULT['log']=b.log
await b.stop()
