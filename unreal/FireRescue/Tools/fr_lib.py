"""Shared helpers for the re-runnable FireRescue build scripts.
Run a script from the editor: import fr_lib; await fr_lib.run('fr_10_core.py', call_tool)"""
import unreal, ast, os
ROOT='/Game/FireRescue'
TOOLS=os.path.dirname(os.path.abspath(__file__))
EAL=unreal.EditorAssetLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools()
CT=None

async def run(fname, call_tool, src=None):
    global CT
    CT=call_tool
    p=os.path.join(TOOLS,fname)
    if src is not None:
        open(p,'w',encoding='utf-8',newline='\n').write(src)
    code=open(p,encoding='utf-8').read()
    ns={'__name__':'__fr__','call_tool':call_tool,'unreal':unreal}
    exec(compile('import fr_lib\nfrom fr_lib import *','x','exec'),ns)
    co=eval(compile(code,p,'exec',ast.PyCF_ALLOW_TOP_LEVEL_AWAIT),ns)
    if co is not None: await co
    return ns.get('RESULT')

def load(p): return unreal.load_asset(p if p.startswith('/') else ROOT+'/'+p)
def cls(p): return unreal.load_object(None,(p if p.startswith('/') else ROOT+'/'+p)+'.'+p.split('/')[-1]+'_C')
def ref(o): return {'refPath':o.get_path_name()}
def save(a): return EAL.save_loaded_asset(a,False)

async def bp(path,parent):
    """Create (or get) a Blueprint."""
    full=ROOT+'/'+path
    if EAL.does_asset_exist(full): return load(full)
    folder,name=full.rsplit('/',1)
    await CT('BlueprintToolsets.BlueprintToolset.Create',folderPath=folder,assetName=name,assetType=ref(parent))
    return load(full)

async def var(b,name,typ,default=None,cat=None,tip=None,edit=False):
    have=[str(v) for v in unreal.BlueprintEditorLibrary.list_member_variable_names(b)] if hasattr(unreal.BlueprintEditorLibrary,'list_member_variable_names') else []
    if name in have: return
    o={}
    if default is not None: o['defaultValue']=str(default)
    if cat: o['category']=cat
    if tip: o['tooltip']=tip
    try:
        await CT('BlueprintToolsets.BlueprintToolset.AddVariable',blueprint=ref(b),variableName=name,typeName=typ,options=o)
    except Exception as e:
        if 'exist' in str(e).lower() or 'in use' in str(e).lower(): return
        raise
    if edit: await CT('BlueprintToolsets.BlueprintToolset.SetVariableInstanceEditable',blueprint=ref(b),variableName=name,bInstanceEditable=True)

async def fn(b,name,pure=None):
    kw={'blueprint':ref(b),'graphName':name}
    if pure is not None: kw['flags']={'bIsPure':pure}
    return await CT('BlueprintToolsets.BlueprintToolset.AddFunctionGraph',**kw)

async def dsl(b,text,scope=''):
    # '@X' is shorthand for the target pin: :`self` X
    text=text.replace('@(',':`self` (').replace('@_',':`self` _')
    r=await CT('BlueprintToolsets.BlueprintDslToolset.Write',assetPath=b.get_path_name(),dsl=text,scope=scope)
    return r

async def comp(b):
    r=await CT('BlueprintToolsets.BlueprintToolset.CompileBlueprint',blueprint=ref(b))
    save(b)
    return r

_S=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
_L=unreal.SubobjectDataBlueprintFunctionLibrary
def components(b):
    out={}
    for h in _S.k2_gather_subobject_data_for_blueprint(b):
        d=_S.k2_find_subobject_data_from_handle(h)
        o=_L.get_object_for_blueprint(d,b)
        if o: out[str(_L.get_variable_name(d))]=(h,o)
    return out
def component(b,klass,name,parent=None,**props):
    """Add (or get) a component template and set editor properties on it."""
    c=components(b)
    if name not in c:
        ph=c[parent][0] if parent else _S.k2_gather_subobject_data_for_blueprint(b)[0]
        h,fail=_S.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=ph,new_class=klass,blueprint_context=b))
        if str(fail): raise Exception(str(fail))
        _S.rename_subobject(h,unreal.Text(name))
        c=components(b)
    o=c[name][1]
    for k,v in props.items(): o.set_editor_property(k,v)
    return o
