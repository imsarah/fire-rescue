"""HUD widget (mask edge, air gauge, hint, survivor icon, end/fail card) and placeholder sounds we synthesise ourselves."""
import math, wave, struct, random
RESULT={}
MEL=unreal.MaterialEditingLibrary
# --- mask edge UI material
p=ROOT+'/Materials/M_FR_UI_Mask'
m=load(p) if EAL.does_asset_exist(p) else AT.create_asset('M_FR_UI_Mask',ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(m)
m.set_editor_property('material_domain',unreal.MaterialDomain.MD_UI); m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
c=MEL.create_material_expression(m,unreal.MaterialExpressionCustom,-300,0)
c.set_editor_property('code','float2 p=(UV-0.5)*2; p.y=p.y*0.92-0.03; float r=pow(pow(abs(p.x),3.2)+pow(abs(p.y),3.6),1/3.4); return smoothstep(0.93,1.12,r)*0.97;')
c.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT1)
i=unreal.CustomInput(); i.set_editor_property('input_name','UV'); c.set_editor_property('inputs',[i])
t=MEL.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-600,0); MEL.connect_material_expressions(t,'',c,'UV')
k=MEL.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-300,-200); k.set_editor_property('constant',unreal.LinearColor(0.002,0.002,0.002,1))
MEL.connect_material_property(k,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR); MEL.connect_material_property(c,'',unreal.MaterialProperty.MP_OPACITY)
MEL.recompile_material(m); save(m)

# --- widget tree
WS=unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem)
W=load('UI/WBP_FR_HUD')
def allw(): return {str(x.get_editor_property('widget').get_name()):x.get_editor_property('widget') for x in WS.get_widgets(W).get_editor_property('widgets')}
RESULT['fields']=[x for x in dir(WS.get_widgets(W)) if not x.startswith('_')][:20]
def add(k,n,parent=None):
    a=allw()
    if n in a: return a[n]
    info=WS.create_and_add_widget(W,k,n,parent,-1)
    w=allw()[n]
    try: WS.toggle_widget_as_variable(W,w,True)
    except Exception as e: RESULT['tog']=str(e)[:200]
    return w
root=add(unreal.CanvasPanel,'Root')
def place(w,ax,ay,ox,oy,sx,sy,al=(0.5,0.5),z=0,full=False,auto=False):
    s=w.get_editor_property('slot')
    if full: s.set_anchors(unreal.Anchors(unreal.Vector2D(0,0),unreal.Vector2D(1,1))); s.set_offsets(unreal.Margin(0,0,0,0))
    else:
        s.set_anchors(unreal.Anchors(unreal.Vector2D(ax,ay),unreal.Vector2D(ax,ay))); s.set_alignment(unreal.Vector2D(*al)); s.set_position(unreal.Vector2D(ox,oy)); s.set_size(unreal.Vector2D(sx,sy)); s.set_auto_size(auto)
    s.set_z_order(z)
def text(n,s,size,x,y,ax,ay,al,z=5,op=1.0,col=(0.86,0.84,0.78)):
    w=add(unreal.TextBlock,n,root); w.set_editor_property('text',unreal.Text(s))
    f=w.get_editor_property('font'); f.set_editor_property('size',size); f.set_editor_property('letter_spacing',60); ol=f.get_editor_property('outline_settings'); ol.set_editor_property('outline_size',2); ol.set_editor_property('outline_color',unreal.LinearColor(0,0,0,.75)); f.set_editor_property('outline_settings',ol); w.set_editor_property('font',f)
    w.set_editor_property('color_and_opacity',unreal.SlateColor(unreal.LinearColor(*col,1)))
    w.set_editor_property('shadow_offset',unreal.Vector2D(1,1)); w.set_editor_property('shadow_color_and_opacity',unreal.LinearColor(0,0,0,.7))
    w.set_editor_property('justification',unreal.TextJustify.CENTER if al[0]==.5 else unreal.TextJustify.LEFT)
    place(w,ax,ay,x,y,10,10,al,z,auto=True); w.set_editor_property('render_opacity',op); return w
def image(n,tint,z,**k):
    w=add(unreal.Image,n,root); w.set_editor_property('color_and_opacity',unreal.LinearColor(*tint)); place(w,z=z,**k); return w
mk=image('MaskEdge',(1,1,1,1),1,ax=0,ay=0,ox=0,oy=0,sx=1,sy=1,full=True)
b=mk.get_editor_property('brush'); b.set_editor_property('resource_object',m); mk.set_editor_property('brush',b)
def bar(n,fill,**k):
    w=add(unreal.ProgressBar,n,root); w.set_editor_property('bar_fill_type',fill); w.set_editor_property('percent',1.0); w.set_editor_property('fill_color_and_opacity',unreal.LinearColor(.75,.72,.62,1)); place(w,**k); return w
bar('AirBar',unreal.ProgressBarFillType.BOTTOM_TO_TOP,ax=0,ay=.5,ox=58,oy=40,sx=7,sy=230,z=4)
text('AirText','120',15,62,172,0,.5,(.5,.5))
bar('BatteryBar',unreal.ProgressBarFillType.LEFT_TO_RIGHT,ax=1,ay=.5,ox=-78,oy=150,sx=60,sy=5,z=4)
text('GoalText','Someone is inside. Bring them out.',26,0,-170,.5,1,(.5,.5))
text('HintText','',20,0,-110,.5,1,(.5,.5))
for n,ox,oy,sx,sy in [('IconHead',-62,-34,17,17),('IconBody',-62,-11,30,22)]:
    im=image(n,(.86,.84,.78,1),4,ax=1,ay=.5,ox=ox,oy=oy,sx=sx,sy=sy)
    b=im.get_editor_property('brush'); b.set_editor_property('draw_as',unreal.SlateBrushDrawType.ROUNDED_BOX)
    o=b.get_editor_property('outline_settings'); o.set_editor_property('rounding_type',unreal.SlateBrushRoundingType.FIXED_RADIUS); o.set_editor_property('corner_radii',unreal.Vector4(9,9,9 if n=='IconHead' else 2,9 if n=='IconHead' else 2)); b.set_editor_property('outline_settings',o); im.set_editor_property('brush',b)
image('Blackout',(0,0,0,1),8,ax=0,ay=0,ox=0,oy=0,sx=1,sy=1,full=True)
text('EndTitle','',34,0,-40,.5,.5,(.5,.5),z=9); text('EndLines','',20,0,40,.5,.5,(.5,.5),z=9); text('EndRestart','R   again',16,0,-110,.5,1,(.5,.5),z=9)
for n,t,d in [('IconT','Float',0.0),('LastKey','Integer',0),('Chr','/Game/FireRescue/Core/BP_FR_Character Object Reference',None),('Gm','/Game/FireRescue/Core/BP_FR_GameMode Object Reference',None),('BlackA','Float',1.0)]: await var(W,n,t,d,'State')
RESULT['w1']=await comp(W)
C='/Game/FireRescue/Core/BP_FR_Character'; G='/Game/FireRescue/Core/BP_FR_GameMode'
mr=lambda v,a,b,c,d:'(`KismetMathLibrary.MapRangeClamped` %s %s %s %s %s)'%(v,a,b,c,d)
cv=lambda n:'(`%s.%s` (`self.Chr`))'%(C,n)
gv=lambda n:'(`%s.%s` (`self.Gm`))'%(G,n)
op=lambda w,v:'(`Widget.SetRenderOpacity` @(`self.%s`) :`InOpacity` %s)'%(w,v)
tx=lambda w,v:'(`TextBlock.SetText` @(`self.%s`) :`InText` (`KismetTextLibrary.Conv_StringToText` %s))'%(w,v)
secs=lambda v:'(`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` %s))'%v
cat=lambda a,b:'(`KismetStringLibrary.Concat_StrStr` %s %s)'%(a,b)
await dsl(W,"""
(event `self.Construct`
  (bind _c (cast `%s` (`UserWidget.GetOwningPlayerPawn`)))
  (set `self.Chr` _c)
  (bind _g (cast `%s` (`GameplayStatics.GetGameMode`)))
  (set `self.Gm` _g))
(event `self.Tick` (params (MyGeometry) (InDeltaTime))
  (if (and (`KismetSystemLibrary.IsValid` (`self.Chr`)) (`KismetSystemLibrary.IsValid` (`self.Gm`)))
    ; Opening: black, then vision clears. End and fail fade to dark
    (set `self.BlackA` (`KismetMathLibrary.FMax` (- 1.0 (`KismetMathLibrary.FClamp` (/ (- %s %s) %s) 0.0 1.0)) (select `int` %s :`0` 0.0 :`1` %s :`2` %s)))
    %s
    ; Mask edge comes off in the ending
    %s
    ; Air gauge: quiet until it matters
    (`ProgressBar.SetPercent` @(`self.AirBar`) :`InPercent` (/ %s %s))
    (`ProgressBar.SetFillColorAndOpacity` @(`self.AirBar`) :`InColor` (`KismetMathLibrary.SelectColor` (struct :`R` 0.8 :`G` 0.12 :`B` 0.05 :`A` 1.0) (struct :`R` 0.75 :`G` 0.72 :`B` 0.62 :`A` 1.0) (< %s %s)))
    %s
    %s
    %s
    (`ProgressBar.SetPercent` @(`self.BatteryBar`) :`InPercent` (/ %s %s))
    %s
    ; Goal once, then hints one at a time
    %s
    %s
    %s
    ; Survivor icon wakes on change, then fades
    (bind _key (+ (* 2 %s) (select `bool` %s :`false` 0 :`true` 1)))
    (if (!= _key (`self.LastKey`)) (set `self.LastKey` _key) (set `self.IconT` 5.0))
    (set `self.IconT` (- (`self.IconT`) InDeltaTime))
    %s
    %s
    (switch `int` %s
      (:`0` %s %s)
      (:`1`
        %s
        %s
        %s
        %s)
      (:`2`
        %s
        %s
        %s
        %s))
    %s))
"""%(C,G,cv('PlayTime'),cv('BlackTime'),cv('FadeTime'),gv('RunState'),mr(gv('EndTime'),'3.6','5.0','0.0','0.72'),mr(gv('EndTime'),'0.0','1.2','0.0','0.94'),op('Blackout','(`self.BlackA`)'),
 op('MaskEdge',mr(cv('EndingT'),'0.2','1.0','1.0','0.0')),cv('Air'),cv('AirMax'),cv('Air'),cv('LowAirSeconds'),
 op('AirBar','(* (- 1.0 (`self.BlackA`)) %s %s)'%(mr(cv('Air'),'40.0','90.0','0.95','0.5'),mr(cv('EndingT'),'0.2','1.0','1.0','0.0'))),op('AirText','(* (- 1.0 (`self.BlackA`)) %s %s)'%(mr(cv('Air'),'40.0','90.0','0.95','0.5'),mr(cv('EndingT'),'0.2','1.0','1.0','0.0'))),tx('AirText',secs(cv('Air'))),
 cv('ThermalBattery'),cv('ThermalBatteryMax'),op('BatteryBar','(* 0.85 %s)'%cv('ThermalAmount')),
 op('GoalText','(* %s %s)'%(mr(cv('PlayTime'),'1.4','2.2','0.0','1.0'),'(`KismetMathLibrary.FClamp` (- %s %s) 0.0 1.0)'%(cv('GoalShowTime'),cv('PlayTime')))),tx('HintText',cv('HintText')),op('HintText','0.85'),
 gv('RunState'),gv('bLeading'),op('IconHead','(`KismetMathLibrary.FClamp` (`self.IconT`) 0.0 0.9)'),op('IconBody','(`KismetMathLibrary.FClamp` (`self.IconT`) 0.0 0.9)'),
 gv('RunState'),op('EndTitle','0.0'),op('EndLines','0.0'),
 tx('EndTitle',cat(cat(cat('"People saved   "',secs(gv('SurvivorsSaved'))),'" of "'),secs(gv('SurvivorsTotal')))),
 tx('EndLines',cat(cat(cat(cat('"Time   "',secs(gv('RunTime'))),'" s      Best   "'),secs(gv('BestTime'))),'(select `bool` %s :`false` " s" :`true` " s   new best")'%gv('bNewBest'))),
 op('EndTitle',mr(gv('EndTime'),'4.4','5.2','0.0','1.0')),op('EndLines',mr(gv('EndTime'),'4.8','5.6','0.0','1.0')),
 tx('EndTitle','"Out of air"'),tx('EndLines','"They are still inside."'),op('EndTitle',mr(gv('EndTime'),'0.6','1.2','0.0','1.0')),op('EndLines',mr(gv('EndTime'),'0.9','1.5','0.0','1.0')),
 op('EndRestart','(select `int` %s :`0` 0.0 :`1` %s :`2` %s)'%(gv('RunState'),mr(gv('EndTime'),'5.4','6.0','0.0','0.8'),mr(gv('EndTime'),'0.6','1.2','0.0','0.8')))),'EventGraph')
RESULT['w2']=await comp(W)
