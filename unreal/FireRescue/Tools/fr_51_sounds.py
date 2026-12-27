"""Imports the game sounds built by Tools/audio/build_sounds.py (WAVs in Tools/audio_src) and assigns them. Sources and licences: CREDITS.md."""
import os
RESULT={}; D=TOOLS+'/audio_src'
A=ROOT+'/Audio'
def att(n,near,far):
    if not EAL.does_asset_exist(A+'/'+n): AT.create_asset(n,A,unreal.SoundAttenuation,unreal.SoundAttenuationFactory())
    a=load('Audio/'+n); s=a.get_editor_property('attenuation'); s.set_editor_property('attenuation_shape_extents',unreal.Vector(near,0,0)); s.set_editor_property('falloff_distance',far); a.set_editor_property('attenuation',s); save(a); return a
at=att('ATT_FR_Room',250,2200.0)
# the knocking has to be heard from the front door, 21 m away: it is the first thing that tells the player what to do
ak=att('ATT_FR_Knock',250,3800.0)
F=[f for f in sorted(os.listdir(D)) if f.startswith('S_FR_') and f.endswith('.wav')]
tasks=[]
for f in F:
    t=unreal.AssetImportTask(); t.filename=D+'/'+f; t.destination_path=A; t.destination_name=f[:-4]; t.automated=True; t.replace_existing=True; t.save=True; tasks.append(t)
AT.import_asset_tasks(tasks)
FLAT=('Breath','Mask','ThermalOn','ThermalOff','Swing','LowAir','Win','Fail','Step')  # inside the mask: no position in the room
ONE=('Creak','ThermalOn','ThermalOff','Swing','AxeHit','Flare','Knock','LowAir','Cough','Beam')
for f in F:
    n=f[:-4]; k=n[5:].rstrip('0123456789'); w=load('Audio/'+n)
    loop=k in ('Rumble','Breath'); w.set_editor_property('looping',loop)
    # loops keep running when out of earshot, so walking back never restarts them with a jump
    w.set_editor_property('virtualization_mode',unreal.VirtualizationMode.PLAY_WHEN_SILENT if loop else unreal.VirtualizationMode.DISABLED)
    if k in ONE:
        # pressing a key quickly must not pile up copies: the old one fades out under the new one
        c=w.get_editor_property('concurrency_overrides'); c.set_editor_property('max_count',2 if k in('AxeHit','Flare') else 1); c.set_editor_property('resolution_rule',unreal.MaxConcurrentResolutionRule.STOP_OLDEST); c.set_editor_property('voice_steal_release_time',.08); w.set_editor_property('concurrency_overrides',c); w.set_editor_property('override_concurrency',True)
    w.set_editor_property('attenuation_settings',None if k in FLAT else ak if k=='Knock' else at)
    save(w); RESULT[n]=round(w.get_editor_property('duration'),2)
snd=lambda v:[load('Audio/S_FR_'+x) for x in v] if isinstance(v,(list,tuple)) else load('Audio/S_FR_'+v)
def setd(b,**k):
    d=unreal.get_default_object(cls(b))
    for a,v in k.items(): d.set_editor_property(a,snd(v))
    save(load(b)); return {a:str(d.get_editor_property(a))[:60] if not isinstance(v,(list,tuple)) else len(d.get_editor_property(a)) for a,v in k.items()}
RESULT['set']=[setd('Core/BP_FR_Character',SndBreath='Breath',SndSwing='Swing',SndMask='Mask',SndThermal='ThermalOn',SndThermalOff='ThermalOff',SndLowAir='LowAir',SndSteps=['Step%d'%i for i in range(1,7)]),
 setd('Blueprints/BP_FR_Fire',SndRumble='Rumble',SndWarn='FlareWarn',SndFlare='Flare'),
 setd('Blueprints/BP_FR_BreakableDoor',SndHit='AxeHit',SndHit2='AxeHit2',SndHit3='AxeHit3',SndBreak='DoorBreak'),
 setd('Blueprints/BP_FR_Door',SndCreak='Creak'),
 setd('Blueprints/BP_FR_Survivor',SndKnock='Knock',SndKnock2='Knock2',SndKnock3='Knock3',SndCoughs=['Cough1','Cough2','Cough3']),
 setd('Core/BP_FR_GameMode',SndWin='Win',SndFail='Fail',SndBeams=['Beam%d'%i for i in range(1,5)])]
