"""Regenerate the routing index fields (plugin, role, engine, content_kind, keywords, aliases) for every skill entry in catalog.yaml.

Run after adding a skill: python tools/skill_index_build.py
Role comes from SKILL.md owners, engine from the section-6 pin rows ("Not available" = other pin only),
plugin from the availability table or the PLUG overrides, keywords from EXTRA plus name and description words.
"""
import os,re,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=ROOT+'/.claude/skills'; CAT=ROOT+'/CCGS Skill Testing Framework/catalog.yaml'
ROLE={'gameplay-programmer':'programming','engine-programmer':'programming','ai-programmer':'programming','network-programmer':'programming','ui-programmer':'programming','tools-programmer':'programming','lead-programmer':'programming','prototyper':'programming','security-engineer':'programming','unreal-specialist':'programming','ue-blueprint-specialist':'programming','ue-gas-specialist':'programming','ue-replication-specialist':'programming','technical-director':'programming',
 'technical-artist':'tech-art/perf','performance-analyst':'tech-art/perf','art-director':'env-art','world-builder':'env-art','wugiel':'env-art','level-designer':'level-design',
 'game-designer':'game-design','systems-designer':'game-design','economy-designer':'game-design','live-ops-designer':'game-design','creative-director':'game-design',
 'qa-lead':'QA','qa-tester':'QA','audio-director':'audio','sound-designer':'audio','writer':'narrative','narrative-director':'narrative','localization-lead':'narrative',
 'producer':'production','release-manager':'production','community-manager':'production','analytics-engineer':'production','devops-engineer':'build/devops',
 'ux-designer':'ui/ux','accessibility-specialist':'ui/ux','ue-umg-specialist':'ui/ux'}
STOP=set('the and for with use when must from into that this your their any are not via per its all one two new etc than then over only also uses using used unreal engine skill skills project projects agent agents does what which where while each been have has will can like make made more most such them they these those other through about before after under ue cpp ccgs 5.7 5.8 5.7.4 5.8.4 never always run runs every should would could task tasks'.split())
PLUG={'ue-sky-time-of-day':'none','ue-headless-tests':'none','ue-clouds-and-fog-authoring':'none','ue-weather-state-system':'none','ue-weather-precipitation-surfaces':'none','ue-weather-audio-and-gameplay-hooks':'none','ue-sky-weather-performance':'none','ue-smart-objects':'SmartObjects','ue-interchange-58':'Interchange','ue-pie-python':'PythonScriptPlugin','ue-metahuman-runtime':'MetaHumanSDK','ue-xr-openxr':'OpenXR','ue-niagara-flamethrower':'Niagara','ue-niagara-sequenced-effects':'Niagara','ue-niagara-custom-modules':'Niagara','ue-niagara-mesh-disintegration':'Niagara','ue-niagara-vfx':'Niagara','ue-metahuman-crowds':'MetaHumanCrowd','ue-metahuman-creator':'MetaHumanCharacter','ue-metahuman-animator':'MetaHumanAnimator','ue-pcg-framework':'PCG','ue-gas-setup':'GameplayAbilities','ue-cpp-gameplay-abilities':'GameplayAbilities','ue-enhanced-input':'EnhancedInput','ue-metasounds':'Metasound','ue-metasound-node-config':'Metasound','ue-mass-ai':'MassAI','ue-cpp-state-trees':'StateTree','ue-umg-commonui':'CommonUI','ue-unreal-mcp':'UnrealMCP','ue-import-interchange':'Interchange','ue-mutable':'Mutable','ue-editor-bridge-574':'PythonScriptPlugin','ue-landscape-rvt-and-grass':'none','ue-mesh-terrain':'MeshPartition','ue-mover':'Mover','ue-cpp-game-features':'GameFeatures','ue-cpp-module-build-system':'none'}
EXTRA={  # curated trigger keywords (lower case) merged with derived ones
 'ue-navigating-engine-source':['engine source','header','build.cs','module','directory structure','where is'],
 'ue-core-types-and-containers':['fname','ftext','fstring','tarray','tmap','tset','container','string type'],
 'ue-pie-python':['python','pie','play in editor','editor script','pythonscript','automation script'],
 'ue-debugging-techniques':['debug','gameplay debugger','visual logger','vislog','stat unit','stat commands','bug'],
 'ue-material-graph-effects':['material effect','material function','world position offset','panner','dissolve','shader graph'],
 'ue-master-material-authoring':['master material','parent material','material instance','mi_','material library'],
 'ue-landscape-and-foliage':['landscape','terrain','heightmap','sculpt','foliage','edit layers'],
 'ue-auto-landscape-materials':['landscape material','auto material','slope','layer blend','terrain material'],
 'ue-landscape-rvt-and-grass':['runtime virtual texture','rvt','grass','landscape grass','ground cover'],
 'ue-niagara-flamethrower':['flamethrower','fire stream','spray','flame','continuous stream'],
 'ue-niagara-sequenced-effects':['sequencer','cinematic effect','sim cache','pre-roll','event handler','niagara sequence'],
 'ue-niagara-custom-modules':['custom module','niagara module','niagara script','module versioning'],
 'ue-niagara-mesh-disintegration':['disintegrate','disintegration','dissolves','dissolve','dissolve into particles','mesh particles','teleport effect'],
 'ue-metahuman-runtime':['metahuman','lodsync','metahuman lod','digital human','assembly'],
 'ue-sky-time-of-day':['time of day','day night','day/night','sun','moon','sky atmosphere','skyatmosphere','real time capture','sun position'],
 'ue-clouds-and-fog-authoring':['clouds','volumetric cloud','cloud shadows','height fog','volumetric fog','fog','overcast'],
 'ue-weather-state-system':['weather','weather state','weather transition','weather preset','material parameter collection','mpc','wind','storm'],
 'ue-weather-precipitation-surfaces':['rain','snow','wetness','puddles','puddle','lightning','seasons','season','precipitation','wet surfaces'],
 'ue-weather-audio-and-gameplay-hooks':['weather audio','rain sound','thunder','ambience','weather gameplay','wet traction'],
 'ue-sky-weather-performance':['sky performance','cloud cost','weather performance','sky scalability','fog cost','atmosphere lut'],
 'ue-headless-tests':['run tests','headless','automation run','gauntlet','boot test','test verdict','runtests','testexit','packaged build test','both engines'],
 'ue-smart-objects':['smart object','smart objects','claim slot','npc interaction','reservation'],
 'ue-interchange-58':['interchange','import pipeline','fbx import','usd import','gltf','reimport'],
 'ue-platform-targets':['device profile','platform','android','ios','arm64','autosdk','memory bucket'],
 'ue-xr-openxr':['vr','xr','openxr','headset','quest','stereo layer','ar'],
}
def fm(t):
    m=re.match(r'---\r?\n(.*?)\r?\n---',t,re.S); return m.group(1) if m else ''
def field(f,k):
    m=re.search(r'^%s:\s*(.*)$'%k,f,re.M); return m.group(1).strip().strip('"') if m else ''
def kind(s,txt):
    t=(s+' '+txt).lower(); k=[]
    for key,pat in [('cpp',r'c\+\+|\bcpp\b|ubt|header|module'),('blueprint',r'blueprint'),('mesh',r'\bmesh|nanite|foliage|landscape|terrain|geometry'),('texture',r'texture|\brvt\b'),('material',r'material|shader'),('vfx',r'niagara|vfx|particle'),('sound',r'audio|sound|metasound|music'),('animation',r'\banim|\brig\b|rigging|sequencer|metahuman|mocap'),('level',r'\blevel|world partition|pcg|landscape'),('config',r'\.ini|device profile|cvar|config'),('python',r'python')]:
        if re.search(pat,t): k.append(key)
    return k or ['docs']
def words(s,desc):
    w=[x for x in s.split('-') if x not in STOP and len(x)>1]
    for x in re.findall(r'[A-Za-z][A-Za-z0-9+]{3,}',desc):
        x=x.lower()
        if x not in STOP and x not in w: w.append(x)
    return w
def build():
    out={}
    for s in sorted(os.listdir(S)):
        p=os.path.join(S,s,'SKILL.md')
        if not os.path.isfile(p): continue
        t=open(p,encoding='utf-8').read(); f=fm(t); desc=field(f,'description')
        owners=[x.strip() for x in re.search(r'^owners:\s*\[(.*)\]',f,re.M).group(1).split(',')]
        roles=[]
        for o in owners:
            r=ROLE.get(o,'production')
            if r not in roles: roles.append(r)
        if re.search(r'anim|metahuman-animator|sequencer',s) and 'animation' not in roles: roles.append('animation')
        r57=re.search(r'^\| (?:UE )?5\.7\.4 \| (.*)$',t,re.M); r58=re.search(r'^\| (?:UE )?5\.8\.4 \| (.*)$',t,re.M)
        eng=['5.7','5.8']
        if r57 and re.match(r'(?i)not available',r57.group(1)): eng=['5.8']
        if r58 and re.match(r'(?i)not available',r58.group(1)): eng=['5.7']
        plug=PLUG.get(s)
        if plug is None:
            m0=re.search(r'^\| `([A-Z][A-Za-z0-9]+)` \|[^\n]*\b(?:true|false)\b',t,re.M) if s.startswith('ue-') else None
            m=m0 or (s.startswith('ue-') or None) and re.search(r'(?:[Pp]lugin\s+`?([A-Z][A-Za-z0-9]+)`?\s*\()|(?:\([Pp]lugin\s+`?([A-Z][A-Za-z0-9]+)`?)',desc+' '+t[:3000])
            plug=(m.group(1) if m0 else (m.group(1) or m.group(2))) if m else 'none'
        kw=[]
        for x in EXTRA.get(s,[])+words(s,desc):
            if x not in kw and not re.search(r'(?i)prote|\bwgl\b',x): kw.append(x)  # personal/canon terms stay out of the shared index
        am=re.search(r'^aliases:\s*\[(.*)\]',f,re.M)
        al=[x.strip() for x in am.group(1).split(',') if x.strip()] if am else []
        kw=kw[:14]+[x for x in al if x not in kw]  # an old (merged) skill name still finds its new home
        out[s]=dict(plugin=plug,role=roles,engine=eng,content_kind=kind(s,desc),keywords=kw,aliases=al)
    return out
def q(x): return '"%s"'%x.replace('"','')
def apply(idx):
    c=open(CAT,encoding='utf-8').read(); head,agents=c.split('\nagents:',1)
    head=re.sub(r'\n    (plugin|role|engine|content_kind|keywords|aliases): .*','',head)
    def rep(m):
        n=m.group(1); d=idx[n]
        return m.group(0)+'\n    plugin: %s\n    role: [%s]\n    engine: [%s]\n    content_kind: [%s]\n    keywords: [%s]'%(q(d['plugin']),', '.join(q(r) for r in d['role']),', '.join(q(e) for e in d['engine']),', '.join(d['content_kind']),', '.join(q(k) for k in d['keywords']))+('\n    aliases: [%s]'%', '.join(d['aliases']) if d['aliases'] else '')
    head=re.sub(r'(?m)^  - name: (\S+)\n    spec: .*(?:\n    owner: .*\n    consumers: .*)?$',rep,head)
    open(CAT,'w',encoding='utf-8',newline='\n').write(head+'\nagents:'+agents)
if __name__=='__main__':
    idx=build(); apply(idx); print(len(idx),'skills indexed')
