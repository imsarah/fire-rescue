"""Records the game's real audio output while the bot does the loudest things and mashes keys, then fails and restarts. WAVs go to Saved/FR_Review/audio."""
import fr_bot,asyncio,importlib,os,time,builtins
PARTS=getattr(builtins,'FR_PARTS','all')  # 'all', 'loop' (1-2), 'fail' (3-4) or 'new' (5-7: opening + steps, low air, cough + win), 'solo' (8: boots and beams alone), 'creak' (9: closet door)
importlib.reload(fr_bot); b=fr_bot.Bot(CT); RESULT={'log':[],'files':[]}; OUT='FR_Review/audio'  # relative to Saved/BouncedWavFiles
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise Exception('a play session is already running - not touching it')
AM=unreal.AudioMixerLibrary if hasattr(unreal,'AudioMixerLibrary') else unreal.AudioMixerBlueprintLibrary
# A window without focus is muted by Unreal, which made the first recordings all zeros. Switched back at the end.
HAD_SAVE=unreal.GameplayStatics.does_save_game_exist('FireRescue',0); CV='au.DisableAppVolume'; OLD=unreal.SystemLibrary.get_console_variable_string_value(CV) or '0'
def cvar(v): unreal.SystemLibrary.execute_console_command(None,'%s %s'%(CV,v))
def rec(): AM.start_recording_output(b.w,60.0)
def stop(n): AM.stop_recording_output(b.w,unreal.AudioRecordingExportType.WAV_FILE,n,OUT); RESULT['files'].append(n)
def put(x,y,yaw,p=0): b.c.set_actor_location(unreal.Vector(x,y,92),False,False); b.pc.set_control_rotation(unreal.Rotator(roll=0,pitch=p,yaw=yaw))
try:
    cvar(1); RESULT['cvar']=unreal.SystemLibrary.get_console_variable_string_value(CV); await b.start('PlayMode_InEditorFloating',.1)
    if PARTS=='creak':
        await asyncio.sleep(3.5); put(1940,5,0); await asyncio.sleep(.3); b.aim(2085,0,110); rec(); await asyncio.sleep(1.0); await b.key('E'); await asyncio.sleep(.3); b.note('closet door open %s'%b.a('Door_Closet').get_editor_property('bOpen')); await asyncio.sleep(3.0); stop('9_creak'); await asyncio.sleep(1); raise SystemExit
    if PARTS=='solo':
        # own boots and the building only: everything else silenced in this session
        b.surv.set_actor_location(unreal.Vector(9000,0,92),False,False); b.c.get_editor_property('BreathAudio').set_volume_multiplier(0.0001)
        for f in b.fires.values(): f.set_editor_property('bAutoFlare',False); f.get_editor_property('RumbleAudio').set_volume_multiplier(0.0001)
        await asyncio.sleep(1.5); rec(); t0=time.time(); n0=b.p('StepCount'); await b.key('W',3.0); b.note('stand walk: %d steps, until %.1f'%(b.p('StepCount')-n0,time.time()-t0)); await asyncio.sleep(1.0); await b.key('C'); n0=b.p('StepCount'); await b.key('S',3.0); b.note('crouched: %d steps, until %.1f'%(b.p('StepCount')-n0,time.time()-t0)); await asyncio.sleep(5.0); stop('8_solo'); await asyncio.sleep(1); raise SystemExit
    if PARTS=='new':
        rec(); await asyncio.sleep(6.0); b.note('opening'); 
        for _ in range(8): await b.key('W',.4)
        await b.key('C'); await b.key('W',1.2); await b.key('C'); b.note('walked, StepCount %d'%b.p('StepCount')); stop('5_opening_steps'); await asyncio.sleep(.4)
        # low air: touch the fire until the warning starts, then stand clear of it
        f=b.fires['Fire_Branch'].get_actor_location(); b.c.set_editor_property('FireDrainMultiplier',60.0); put(f.x,f.y-60,90)
        for _ in range(60):
            await asyncio.sleep(.05)
            if b.p('Air')<27: break
        b.c.set_editor_property('FireDrainMultiplier',1.0); put(400,0,0); b.note('air low'); rec(); await asyncio.sleep(7); b.note('buzzing'); stop('6_low_air'); await asyncio.sleep(.4)
        b.surv.set_actor_location(unreal.Vector(300,0,92),False,False); put(190,0,0); b.aim(300,0,110); await asyncio.sleep(.3); rec(); await b.key('E'); b.note('survivor state %d'%b.surv.get_editor_property('SurvivorState')); await asyncio.sleep(4.5)
        b.c.set_actor_location(unreal.Vector(-330,0,92),False,False); b.surv.set_actor_location(unreal.Vector(-250,60,92),False,False); await asyncio.sleep(4.5); b.note('end: RunState %d'%b.gm.get_editor_property('RunState')); stop('7_cough_win'); await asyncio.sleep(1)
        raise SystemExit
    if PARTS!='fail':
     rec(); await asyncio.sleep(5); put(900,-20,0); await asyncio.sleep(3)
     for _ in range(4): await b.key('T',.04); await asyncio.sleep(.12)
     b.note('hall'); stop('1_hall'); await asyncio.sleep(.5)
     put(1290,-8,1,-7); rec(); await asyncio.sleep(1)
     for _ in range(3): await b.key('LeftMouseButton',.05); await asyncio.sleep(.85)
     await asyncio.sleep(3.2); b.note('door broken %s'%b.door.get_editor_property('bBroken')); stop('2_door'); await asyncio.sleep(.5)
    put(1700,60,0); rec(); await asyncio.sleep(.4)
    for _ in range(6): await b.key('E',.04); await asyncio.sleep(.1)
    await asyncio.sleep(1.5); 
    # 'Air' is private state: drain it the way the game does, by touching fire, with this session's multiplier raised
    b.c.set_editor_property('FireDrainMultiplier',400.0); f=b.fires['Fire_Living'].get_actor_location(); b.note('fire at %s'%f)
    for _ in range(30):
        l=b.c.get_actor_location(); b.aim(f.x,f.y); await b.key('W',.12)
        if b.gm.get_editor_property('RunState')!=0: break
    await asyncio.sleep(3.0); b.note('fail: RunState %d'%b.gm.get_editor_property('RunState')); stop('3_fail'); await b.key('R'); await b.key('R')  # restart destroys the world, so stop recording first
    await asyncio.sleep(2.5); b.bind(); rec(); b.note('after restart: RunState %d door broken %s'%(b.gm.get_editor_property('RunState'),b.door.get_editor_property('bBroken'))); await asyncio.sleep(4); stop('4_after_restart'); await asyncio.sleep(1)
except SystemExit: pass
except Exception as e: RESULT['err']=repr(e)[:900]
RESULT['log']=b.log
try: await b.stop()
except Exception as e: RESULT['stop_err']=repr(e)[:300]
cvar(OLD); RESULT['cvar_after']=unreal.SystemLibrary.get_console_variable_string_value(CV)
# 'new' wins the run: only clean up the test's own save, never a player's best time
if PARTS=='new' and not HAD_SAVE: unreal.GameplayStatics.delete_game_in_slot('FireRescue',0)
