"""Play-test bot: drives the real key bindings in PIE and logs state."""
import unreal, asyncio, math, time
U=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
GS=unreal.GameplayStatics
class Bot:
    def __init__(s,ct): s.ct=ct; s.log=[]; s.ft=[]
    async def start(s,mode='PlayMode_InViewPort',warm=2.0):
        await s.ct('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':mode,'warmupSeconds':warm}); s.bind()
    async def stop(s): await s.ct('EditorToolset.EditorAppToolset.StopPIE')
    def bind(s):
        s.w=U.get_game_world(); s.c=GS.get_player_character(s.w,0); s.pc=GS.get_player_controller(s.w,0); s.gm=GS.get_game_mode(s.w)
        g=lambda n: [a for a in GS.get_all_actors_of_class(s.w,unreal.Actor) if a.get_actor_label()==n][0]
        s.a=g; s.surv=g('Survivor_Closet'); s.door=g('Door_Apartment'); s.fires={n:g(n) for n in ('Fire_Branch','Fire_Living')}
    def p(s,n): return s.c.get_editor_property(n)
    def note(s,m):
        l=s.c.get_actor_location(); s.log.append('%5.1fs air %5.1f bat %4.1f x%5d y%4d | %s'%(s.p('PlayTime'),s.p('Air'),s.p('ThermalBattery'),l.x,l.y,m))
    async def key(s,k,d=0.08): await s.ct('InputToolset.InputToolset.ApplyInput',request={'entries':[{'key':{'keyName':k},'value':{'x':1,'y':0,'z':0}}],'durationSeconds':d})
    def aim(s,x,y,z=None):
        e=s.c.get_editor_property('Camera').get_world_location(); r=unreal.MathLibrary.find_look_at_rotation(e,unreal.Vector(x,y,e.z if z is None else z)); s.pc.set_control_rotation(r)
    async def go(s,x,y,tol=28,limit=25,watch=None):
        t=time.time(); hist=0
        while time.time()-t<limit:
            l=s.c.get_actor_location(); d=math.hypot(l.x-x,l.y-y)
            if d<tol: return True
            if watch and watch(): return None
            s.aim(x,y); await s.key('W',min(.35,max(.05,(d-tol*.5)/260)))
        s.note('STUCK going to %d,%d'%(x,y)); return False
