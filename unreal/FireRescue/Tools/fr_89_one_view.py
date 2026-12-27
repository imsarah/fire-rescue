"""Quick look: only the review cameras listed in builtins.FR_VIEWS (0-4) and free poses in builtins.FR_POSES (x,y,pitch,yaw); same positions and settle times as fr_90. Not for scoring."""
import fr_bot,asyncio,math,base64,importlib,builtins,os
importlib.reload(fr_bot); D=load('Data/DA_FR_ReviewCameras'); trs=D.get_editor_property('CameraTransforms'); b=fr_bot.Bot(CT); RESULT={}; out=TOOLS+'/../Saved/FR_Review/quick'; os.makedirs(out,exist_ok=True)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
try:
    await b.start('PlayMode_InEditorFloating',1.0); unreal.SystemLibrary.execute_console_command(b.w,'r.ScreenPercentage 100'); await asyncio.sleep(3.5)
    for i in getattr(builtins,'FR_VIEWS',(4,)):
        t=trs[i]; r=t.rotation.rotator(); l=t.translation; k=math.radians(r.yaw); b.c.set_actor_location(unreal.Vector(l.x-8*math.cos(k),l.y-8*math.sin(k),92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=r.pitch,yaw=r.yaw)); await asyncio.sleep(2.6)
        d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=1920); open(out+'/v%d.png'%(i+1),'wb').write(base64.b64decode(d['image']['data']))
    for j,(x,y,p,yw) in enumerate(getattr(builtins,'FR_POSES',())):
        b.c.set_actor_location(unreal.Vector(x,y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yw)); await asyncio.sleep(2.4)
        d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=1280); open(out+'/p%d.png'%(j+1),'wb').write(base64.b64decode(d['image']['data']))
except Exception as e: RESULT['err']=repr(e)[:600]
await b.stop()
