"""Full playthrough by the bot with real keys only (no teleports). Crouches for warnings, leads the survivor out."""
import fr_bot, asyncio, importlib
importlib.reload(fr_bot)
HAD_SAVE=unreal.GameplayStatics.does_save_game_exist('FireRescue',0); b=fr_bot.Bot(CT); RESULT={'log':[],'img':{}}
async def shot(n):
    d=await CT('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',world=b.w,maxResolution=960); RESULT['img'][n]=d['image']['data']
cr=lambda: b.c.get_editor_property('character_movement').is_crouching()
async def travel(x,y):
    """Walk, but drop low while a nearby fire warns or flares."""
    def danger():
        f=b.p('NearFire'); return bool(b.p('bWarnNear') or any(f.get_editor_property('FireState')==2 and f.get_distance_to(b.c)<430 for f in b.fires.values()))  # any real fire, not only the nearest one: a decorative fire can be closer
    for _ in range(12):
        r=await b.go(x,y,watch=lambda: danger()!=bool(cr()) and (danger() or cr()))
        if r is not None: return r
        if bool(danger())!=cr(): await b.key('C'); b.note('crouch -> %s (fire %s)'%(cr(),b.p('NearFire').get_actor_label()))
try:
    await b.start('PlayMode_InEditorFloating',3.6); await shot('CAM_11_opening_goal'); b.note('opening')
    await travel(420,-10); await asyncio.sleep(1.2); await shot('CAM_12_smoke_standing'); await b.key('C'); await asyncio.sleep(1.3); await shot('CAM_13_smoke_crouched'); await b.key('C')
    await travel(1250,-10); b.note('door'); b.aim(1405,0,130)
    await b.key('T'); await asyncio.sleep(1.5); await b.key('T')
    for i in range(3): await b.key('LeftMouseButton'); await asyncio.sleep(.85)
    b.note('broken %s'%b.door.get_editor_property('bBroken'))
    for p in ((1500,10),(1700,60),(1850,85),(1935,5)): await travel(*p)
    b.aim(2085,0,110); await asyncio.sleep(.25); await b.key('E'); await asyncio.sleep(1.1); await b.go(2010,0); b.aim(2150,0,120); await asyncio.sleep(.25); await b.key('E'); await asyncio.sleep(.4); b.note('leading %s'%b.gm.get_editor_property('bLeading'))
    for p in ((1850,85),(1700,60),(1500,10)): await travel(*p)
    await b.key('T'); b.aim(1290,-20,60); await asyncio.sleep(.7); await shot('CAM_14_thermal_way_out'); await b.key('T')
    m=0
    for p in ((1300,-10),(1120,-55),(860,-60),(500,0),(150,0),(-150,0),(-330,0)):
        if b.gm.get_editor_property('RunState')!=0: break
        await b.go(*p,watch=lambda: b.gm.get_editor_property('RunState')!=0) if p[0]<200 else await travel(*p)
        m=max(m,b.surv.get_distance_to(b.c))
    await asyncio.sleep(2.5); b.note('END RunState %d saved %d time %.1f flares taken %d max survivor gap %.0f'%(b.gm.get_editor_property('RunState'),b.gm.get_editor_property('SurvivorsSaved'),b.gm.get_editor_property('RunTime'),b.p('FlaresTaken'),m))
except Exception as e: RESULT['err']=repr(e)[:800]
RESULT['log']=b.log
await b.stop()
# only clean up the test's own save, never a player's best time
if not HAD_SAVE: unreal.GameplayStatics.delete_game_in_slot('FireRescue',0)
