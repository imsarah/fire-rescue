"""Tuning pass: one place that sets the main gameplay numbers."""
d=unreal.get_default_object(cls('Core/BP_FR_Character'))
for k,v in dict(WalkSpeed=200.0,CrouchSpeed=125.0,StrideLength=140.0).items(): d.set_editor_property(k,v)
save(load('Core/BP_FR_Character'))
s=load('Data/DA_FR_Survivor_Closet'); s.set_editor_property('WalkSpeed',195.0); save(s)
RESULT=[d.get_editor_property('WalkSpeed'),s.get_editor_property('WalkSpeed'),d.get_editor_property('SndBreath').get_name()]
