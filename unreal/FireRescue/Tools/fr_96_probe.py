"""Probe: does the survivor's sheltering pose apply in play?"""
import fr_bot,asyncio,importlib; importlib.reload(fr_bot); b=fr_bot.Bot(CT); RESULT={}
try:
    await b.start('PlayMode_InEditorFloating',1.0); s=b.surv; m=s.get_editor_property('mesh')
    RESULT['v']={k:str(s.get_editor_property(k)) for k in ('bSheltering','RiseT','RiseSeconds','SurvivorState')}
    RESULT['w']=[m.get_morph_target('Rise%d'%i) for i in range(6)]; RESULT['flag']=[load('Props/M_FR_Prop').get_editor_property(k) for k in ('used_with_skeletal_mesh','used_with_morph_targets')]
    RESULT['props']=[str(m.get_editor_property(k)) for k in ('disable_morph_target',) if hasattr(m,k)]; RESULT['cvar']=unreal.SystemLibrary.get_console_variable_int_value('r.MorphTarget.Mode')
except Exception as e: RESULT['err']=repr(e)[:600]
await b.stop()
