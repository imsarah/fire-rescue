"""Survivor check in PIE from fixed positions: looking up, thermal, getting up, following, plus joint and state numbers. Writes Saved/FR_Review/survivor/*.png"""
import fr_bot,asyncio,math,base64,os,importlib,time
importlib.reload(fr_bot); OUT=TOOLS+'/../Saved/FR_Review/survivor'; os.makedirs(OUT,exist_ok=True); b=fr_bot.Bot(CT); RESULT={'log':[],'files':[]}
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
async def shot(n):
    d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=960); open(OUT+'/'+n+'.png','wb').write(base64.b64decode(d['image']['data'])); RESULT['files'].append(n); st(n)
def st(n):
    s=b.surv; m=s.get_editor_property('mesh'); z=lambda k:round(m.get_socket_location(k).z); l=s.get_actor_location(); b.note('%s | state %d rise %.2f head z %d hand z %d at x%d y%d speed %d'%(n,s.get_editor_property('SurvivorState'),s.get_editor_property('RiseT'),z('head'),z('hand_r'),l.x,l.y,s.get_velocity().length()))
def put(x,y,p,yaw):
    k=math.radians(yaw); b.c.set_actor_location(unreal.Vector(x-8*math.cos(k),y-8*math.sin(k),92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw))
try:
    await b.start('PlayMode_InEditorFloating',1.0); unreal.SystemLibrary.execute_console_command(b.w,'r.ScreenPercentage 100'); await asyncio.sleep(2.2)
    put(1290,-8,-7,1); await asyncio.sleep(.4); st('closet shut')
    for _ in range(3): await b.key('LeftMouseButton',.05); await asyncio.sleep(.85)
    b.a('Door_Closet').set_editor_property('bOpen',True); await asyncio.sleep(1.0)
    put(1800,0,-6,0); await asyncio.sleep(1.2); await shot('1_unaware')
    put(1985,0,-22,0); await asyncio.sleep(2.0); await shot('2_looks_up')
    sv=b.surv; ct_=sv.get_controller(); hit=[]; e0=sv.get_actor_location()+unreal.Vector(0,0,64)
    h=unreal.SystemLibrary.line_trace_single(b.w,e0,b.c.get_actor_location(),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[sv,b.c],unreal.DrawDebugTrace.NONE,True)
    if h: t_=h.to_tuple(); hit=[str(x.get_name()) for x in t_ if isinstance(x,unreal.Object)]
    b.note('sight: controller %s, notice %.0f, distance %.0f, sees %s, first hit %s'%(ct_ and ct_.get_name(),sv.get_editor_property('NoticeDistance'),sv.get_distance_to(b.c),ct_ and ct_.line_of_sight_to(b.c),hit))
    await b.key('T'); await asyncio.sleep(.9); await shot('3_thermal'); await b.key('T')
    b.aim(2150,0,70); await asyncio.sleep(.4); await b.key('E'); await asyncio.sleep(.7); await shot('4_getting_up'); await asyncio.sleep(1.0); await shot('5_nearly_up')
    await asyncio.sleep(.8); put(1700,60,-8,-4); await asyncio.sleep(1.1); await shot('6_follows'); await asyncio.sleep(.5); await shot('7_follows')
    put(1290,-10,-6,4); await asyncio.sleep(1.8); await b.key('T'); await asyncio.sleep(.7); await shot('8_follow_thermal')
except Exception as e: RESULT['err']=repr(e)[:900]
RESULT['log']=b.log
await b.stop()
