"""Regenerate the routing index fields (plugin, role, engine, content_kind, keywords, aliases) for every skill entry in catalog.yaml.

Run after adding a skill: python tools/skill_index_build.py
Role comes from SKILL.md owners, engine from the section-6 pin rows ("Not available" = other pin only),
plugin from the availability table or the PLUG overrides, keywords from EXTRA plus name and description words, then the Polish phrases in PL.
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
# Plugin-derived and merged skills (2026-11-17): plugin name, content kinds from the skill's own analysis, curated keywords.
PLUG.update({"plugin-accessibility-audio-captions": "AccessibilityToolkit", "plugin-accessibility-input-assists": "AccessibilityToolkit", "plugin-accessibility-visual-options": "AccessibilityToolkit", "plugin-buffsystem-buff-table-design": "BuffSystem", "plugin-buffsystem-component-integration": "BuffSystem", "plugin-buffsystem-ui-widgets": "BuffSystem", "plugin-converttools-sav-json-inspection": "ConvertTools", "plugin-das-shrinking-zone": "DAS", "plugin-dynamicsave-manager-setup": "DynamicSaveSystem", "plugin-dynamicsave-qa-roundtrip": "DynamicSaveSystem", "plugin-easyultrawide-camera-fov": "EasyUltrawide", "plugin-flexible-recoil-patterns": "FlexibleRecoilSystem", "plugin-fuzzylogicx-mamdani-ai": "FuzzyLogicX", "plugin-fuzzylogicx-rule-authoring": "FuzzyLogicX", "plugin-gamepadcoop-local-multiplayer": "GamepadCoOp", "plugin-gas-ability-task-registry": "GASAbilityTaskRegistry", "plugin-interactiveworld-brushes-volumes": "InteractiveWorld", "plugin-interactiveworld-drawing-boards": "InteractiveWorld", "plugin-interactiveworld-rt-budget": "InteractiveWorld", "plugin-objectreplication-uobject-net": "ObjectReplication", "plugin-polygonbutton-shaped-hit-areas": "PolygonButton", "plugin-resourcecomp-damage-modifiers": "ResourceCompPlugin", "plugin-resourcecomp-health-widgets-net": "ResourceCompPlugin", "plugin-resourcecomp-resource-setup": "ResourceCompPlugin", "plugin-simplehttpserver-local-api": "SimpleHttpServer", "plugin-skill-extraction": "none", "plugin-stomp-websockets-client": "STOMPWebSockets", "plugin-tcpclient-binary-protocol": "TCPClientPlugin", "plugin-widgetmanager-layered-hud": "WidgetManagerService", "ue-control-rig-authoring": "ControlRig", "ue-ik-batch-retarget-python": "IKRig", "ue-ik-rig-setup": "IKRig", "ue-learning-agents-inference": "LearningAgents", "ue-learning-agents-inference-perf": "LearningAgents", "ue-learning-agents-npc-bots": "LearningAgents", "ue-learning-agents-recording-imitation": "LearningAgents", "ue-learning-agents-rewards-completions": "LearningAgents", "ue-learning-agents-training": "LearningAgents", "ue-mass-city-population": "MassCrowd", "ue-mass-crowd-zonegraph": "MassCrowd", "ue-mass-fragments-processors": "MassEntity", "ue-mass-perf-budgets": "MassGameplay", "ue-mass-representation-lod": "MassGameplay", "ue-mass-spawning": "MassGameplay", "ue-mass-statetree-smartobjects": "MassAI", "ue-mass-world-partition": "MassGameplay", "ue-metahuman-audio-to-face": "MetaHumanAnimator", "ue-metahuman-character-lods": "MetaHumanCharacter", "ue-metahuman-dna-riglogic": "RigLogic", "ue-metahuman-export-packaging": "MetaHumanCharacter", "ue-metahuman-parametric-body": "MetaHumanCharacter", "ue-metahuman-perf-budgets": "MetaHumanSDK", "ue-metahuman-python-validation": "MetaHumanCharacter", "ue-metahuman-sdk-runtime": "MetaHumanSDK", "ue-pcg-custom-nodes-cpp": "PCG", "ue-pcg-graph-authoring": "PCG", "ue-pcg-landscape-splines": "PCG", "ue-pcg-partitioned-world": "PCG", "ue-pcg-perf-budgets": "PCG", "ue-pcg-python-headless": "PCG", "ue-pcg-runtime-generation": "PCG", "unreal-ml-agents-behavior-training": "UnrealMLAgents", "unreal-ml-agents-blueprints-validation": "UnrealMLAgents", "unreal-ml-agents-commands-checkpoints": "UnrealMLAgents", "unreal-ml-agents-environment-setup": "UnrealMLAgents", "unreal-ml-agents-heuristic-actionmasking": "UnrealMLAgents", "unreal-ml-agents-policy-inference": "UnrealMLAgents", "unreal-ml-agents-reward-design": "UnrealMLAgents", "unreal-ml-agents-sensors-observations": "UnrealMLAgents"})
PLUG.update({"ue-audio-gameplay-volumes": "AudioGameplayVolume", "ue-audio-metasound-cpp-nodes": "Metasound", "ue-audio-import-wav": "Interchange"})  # audio skills; engine-level ones (Quartz, submix, concurrency) stay "none"
PLUG.update({"ue-motion-anim-warping": "AnimationWarping", "ue-motion-chooser": "Chooser", "ue-motion-deformers": "MLDeformerFramework", "ue-motion-import-anim": "Interchange", "ue-motion-mover-proof": "Mover", "ue-motion-pose-search-db": "PoseSearch", "ue-motion-warping": "MotionWarping", "ue-motion-python-validation": "PythonScriptPlugin"})  # motion skills
PLUG.update({"ue-cine-camera-rigs": "CineCameraRigs", "ue-cine-dialogue-subtitles": "LevelSequence", "ue-cine-gameplay-cutscenes": "LevelSequence", "ue-cine-mrq-mrg": "MovieRenderPipeline", "ue-cine-perf-budgets": "MovieRenderPipeline", "ue-cine-sequencer-authoring": "LevelSequence", "ue-cine-sequencer-python": "SequencerScripting", "ue-cine-take-recorder": "Takes", "ue-cine-template-sequences": "TemplateSequence"})  # cinematics skills
PLUG.update({"ue-gas-ability-tasks": "GameplayAbilities"})  # GAS ability tasks
KIND={"plugin-accessibility-audio-captions": ["blueprint", "sound"], "plugin-accessibility-input-assists": ["blueprint"], "plugin-accessibility-visual-options": ["blueprint", "material", "texture"], "plugin-buffsystem-buff-table-design": ["blueprint", "texture"], "plugin-buffsystem-component-integration": ["cpp", "blueprint"], "plugin-buffsystem-ui-widgets": ["blueprint", "texture"], "plugin-converttools-sav-json-inspection": ["cpp", "config"], "plugin-das-shrinking-zone": ["cpp", "blueprint", "mesh", "texture"], "plugin-dynamicsave-manager-setup": ["cpp", "blueprint"], "plugin-dynamicsave-qa-roundtrip": ["blueprint"], "plugin-easyultrawide-camera-fov": ["cpp", "config"], "plugin-flexible-recoil-patterns": ["cpp", "blueprint", "config", "texture"], "plugin-fuzzylogicx-mamdani-ai": ["cpp", "blueprint", "config"], "plugin-fuzzylogicx-rule-authoring": ["config", "blueprint"], "plugin-gamepadcoop-local-multiplayer": ["cpp", "blueprint"], "plugin-gas-ability-task-registry": ["cpp", "blueprint"], "plugin-interactiveworld-brushes-volumes": ["blueprint", "cpp"], "plugin-interactiveworld-drawing-boards": ["material", "texture", "mesh", "blueprint", "cpp"], "plugin-interactiveworld-rt-budget": ["texture", "material", "cpp"], "plugin-objectreplication-uobject-net": ["cpp", "blueprint"], "plugin-polygonbutton-shaped-hit-areas": ["cpp"], "plugin-resourcecomp-damage-modifiers": ["cpp", "blueprint"], "plugin-resourcecomp-health-widgets-net": ["cpp", "material"], "plugin-resourcecomp-resource-setup": ["cpp", "blueprint"], "plugin-simplehttpserver-local-api": ["cpp", "blueprint"], "plugin-skill-extraction": ["cpp", "blueprint", "mesh", "texture", "material", "sound", "animation", "config", "python"], "plugin-stomp-websockets-client": ["cpp", "blueprint"], "plugin-tcpclient-binary-protocol": ["cpp", "blueprint"], "plugin-widgetmanager-layered-hud": ["cpp", "blueprint"], "unreal-ml-agents-behavior-training": ["cpp", "blueprint", "python", "config"], "unreal-ml-agents-blueprints-validation": ["blueprint", "cpp", "config"], "unreal-ml-agents-commands-checkpoints": ["python", "config"], "unreal-ml-agents-environment-setup": ["cpp", "blueprint", "config", "python"], "unreal-ml-agents-heuristic-actionmasking": ["cpp", "blueprint"], "unreal-ml-agents-policy-inference": ["cpp", "blueprint"], "unreal-ml-agents-reward-design": ["cpp", "blueprint", "config"], "unreal-ml-agents-sensors-observations": ["cpp", "blueprint"]}
EXTRA.update({"plugin-accessibility-audio-captions": ["closed captions", "subtitles", "sound classes", "volume sliders", "opendyslexic", "directional captions"], "plugin-accessibility-input-assists": ["aim assist", "coyote time", "ping wheel", "input assists", "bpc_3daimassist", "communication wheel"], "plugin-accessibility-visual-options": ["colour blind", "colour grading lut", "crosshair", "high visibility mode", "camera settings", "accessibility"], "plugin-buffsystem-buff-table-design": ["buff", "debuff", "status effect", "stack", "buffsystem", "fs_buff_information"], "plugin-buffsystem-component-integration": ["uac_buffsystem", "abuffactorbase", "buff replication", "activatebuff", "status effect component"], "plugin-buffsystem-ui-widgets": ["buff bar", "status icons", "uw_buffwidgetbase", "uw_buffwidgetboxbase", "debuff hud"], "plugin-converttools-sav-json-inspection": [".sav to json", "save inspection", "fobjectrecord", "savjsonconverter", "debug save file"], "plugin-das-shrinking-zone": ["das", "death area system", "battle royale zone", "adeatharea", "icharacterdas", "shrinking circle"], "plugin-dynamicsave-manager-setup": ["save game", "adynamicsavemanager", "udynamicsavecomponent", "savegame flag", "autosave"], "plugin-dynamicsave-qa-roundtrip": ["save load test", "round trip", "save corruption", "regression", "dynamicsavesystem qa"], "plugin-easyultrawide-camera-fov": ["ultrawide", "hor+", "fov", "aspect ratio", "pillarbox", "ueasyultrawidecameramodifier"], "plugin-flexible-recoil-patterns": ["recoil pattern", "frecoilsettings", "fpatterndata", "recoilsettings_dt", "euw_recoilsystem_editor", "spray pattern"], "plugin-fuzzylogicx-mamdani-ai": ["fuzzy logic", "mamdani", "defuzzification", "ufuzzylogicxcomponent", "ai decision"], "plugin-fuzzylogicx-rule-authoring": ["fuzzy rules", "membership function", "fuzzy set design", "fuzzylogiclighteditor", "ai tuning"], "plugin-gamepadcoop-local-multiplayer": ["local co-op", "split screen", "gamepad assignment", "fplatformuserid", "finputdeviceid", "ugamepadcoopmanager"], "plugin-gas-ability-task-registry": ["abilitytask", "uabilitytask_inputlock", "instantmovetolocation", "moveindirection", "ontickevent", "gas tasks"], "plugin-interactiveworld-brushes-volumes": ["uinteractbrush", "aworldinteractvolume", "footprint brush", "wheel tracks", "interact volume"], "plugin-interactiveworld-drawing-boards": ["snow deformation", "mud tracks", "interactive water", "render target", "aworlddrawingboard", "footprints"], "plugin-interactiveworld-rt-budget": ["render target memory", "rtsize", "sleeptime", "interactive snow cost", "gpu budget"], "plugin-objectreplication-uobject-net": ["uobject replication", "subobject", "uormanagercomponent", "uorreplicatedobject", "registered subobject list", "blueprint replication"], "plugin-polygonbutton-shaped-hit-areas": ["polygon button", "custom hit area", "upolygonbutton", "map regions", "radial menu", "upolygonoverlay"], "plugin-resourcecomp-damage-modifiers": ["damage modifier", "armor", "headshot", "weak spot", "udamagemodificationdata", "resistance"], "plugin-resourcecomp-health-widgets-net": ["health bar", "overhead widget", "nameplate", "uhealthresourcewithui", "world space widget"], "plugin-resourcecomp-resource-setup": ["health component", "stamina", "mana", "regen", "uresourcecomponentbase", "resourcename"], "plugin-simplehttpserver-local-api": ["http server", "rest endpoint", "usimplehttpserver", "bindroute", "httpserver module", "test automation api"], "plugin-skill-extraction": ["extract skills from plugin", "plugin analysis", "skill per role", "content kinds", "prompt template", "skill growth"], "plugin-stomp-websockets-client": ["stomp", "websocket", "message broker", "subscribe", "ustompwebsocketclient", "authtoken"], "plugin-tcpclient-binary-protocol": ["tcp client", "utcpsessionbase", "packet id", "binary protocol", "utcpclientsubsystem", "socket"], "plugin-widgetmanager-layered-hud": ["widget manager", "hud layers", "ubasewidget", "activatewidgetbyclass", "menu stack", "awidgetmanagerservicehud"], "unreal-ml-agents-behavior-training": ["unrealmlagents", "reward shaping", "curriculum", "maze navigation", "addreward", "ueagents trainer"], "unreal-ml-agents-blueprints-validation": ["unrealmlagents validation", "vectorobservationsize", "observations truncated", "behaviorname", "actionspec", "pre-training check"], "unreal-ml-agents-commands-checkpoints": ["ue-agents-learn", "run-id", "resume", "initialize-from", "checkpoint", "keep_checkpoints"], "unreal-ml-agents-environment-setup": ["unrealmlagents", "uacademy", "mlagentport", "episode reset", "maxstep", "training environment"], "unreal-ml-agents-heuristic-actionmasking": ["heuristic", "action mask", "writediscreteactionmask", "setactionenabled", "factionbuffers", "unrealmlagents"], "unreal-ml-agents-policy-inference": ["unrealmlagents", "inference", "trained model", "heuristiconly", "inferenceonly", "deploy policy"], "unreal-ml-agents-reward-design": ["reward shaping", "setreward", "addreward", "sparse reward", "dense reward", "unrealmlagents"], "unreal-ml-agents-sensors-observations": ["unrealmlagents", "uraysensorcomponent", "vectorsensor", "observations", "raycast sensor", "proprioception"]})
PL={  # Polish trigger phrases (ASCII-folded: tools/skill_index.py folds diacritics in the query too)
 'start':['nowa gra','zacznij','od czego zaczac','nowy projekt'],
 'brainstorm':['pomysl na gre','burza mozgow','koncepcja gry'],
 'setup-engine':['skonfiguruj silnik','wersja silnika','zaloz projekt','projekt unreal'],
 'onboard':['wdrozenie','jak zaczac'],
 'help':['co dalej','pomoc','nastepny krok'],
 'project-stage-detect':['etap projektu','na jakim etapie'],
 'map-systems':['mapa systemow','lista systemow'],
 'design-system':['zaprojektuj system','dokument projektowy','projekt systemu','gdd'],
 'quick-design':['szybki projekt','mala zmiana projektu'],
 'design-review':['przeglad projektu','recenzja gdd'],
 'review-all-gdds':['przeglad wszystkich gdd'],
 'art-bible':['biblia grafiki','styl graficzny'],
 'create-architecture':['architektura','architektura techniczna'],
 'architecture-decision':['decyzja architektoniczna','adr'],
 'create-epics':['epiki','podziel na epiki'],
 'create-stories':['historie','historyjki','zadania do zrobienia','backlog'],
 'story-readiness':['gotowosc historii'],
 'dev-story':['zaimplementuj','napisz kod','zrob historie','implementacja'],
 'story-done':['zamknij historie','historia gotowa'],
 'code-review':['przeglad kodu','recenzja kodu'],
 'sprint-plan':['plan sprintu','zaplanuj sprint'],
 'sprint-status':['stan sprintu'],
 'estimate':['oszacuj','wycena zadania'],
 'gate-check':['bramka','przejscie etapu','czy mozemy przejsc'],
 'prototype':['prototyp','zrob prototyp'],
 'vertical-slice':['pionowy wycinek'],
 'test-setup':['przygotuj testy','konfiguracja testow'],
 'qa-plan':['plan testow'],
 'smoke-check':['test dymny','szybki test'],
 'regression-suite':['testy regresji'],
 'playtest-report':['raport z testow gry','playtest'],
 'bug-report':['zglos blad','raport bledu'],
 'bug-triage':['triage bledow','priorytety bledow'],
 'perf-profile':['wydajnosc','profilowanie','klatki na sekunde'],
 'balance-check':['balans','zbalansuj'],
 'asset-spec':['specyfikacja assetu','zasob graficzny'],
 'localize':['tlumaczenie','lokalizacja'],
 'release-checklist':['lista wydania','przed wydaniem'],
 'launch-checklist':['premiera','lista premierowa'],
 'hotfix':['pilna poprawka'],
 'patch-notes':['notatki do latki','lista zmian'],
 'team-qa':['zespol testow','testy zespolowe'],
 'team-release':['wydanie gry','wydaj gre'],
 'ue-build-package':['zbuduj gre','spakuj gre','paczka gry','kompilacja','zbuduj projekt'],
 'ue-headless-tests':['testy automatyczne','uruchom testy','testy bez okna'],
 'ue-automation-tests':['napisz test automatyczny','test automatyzacji'],
 'ue-unreal-mcp':['polacz z edytorem','steruj edytorem','serwer mcp'],
}


def fold(s):
    """Polish diacritics to ASCII, the same folding tools/skill_index.py applies to queries."""
    return s.translate(str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ"))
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
        kw=kw[:14]+[fold(x) for x in PL.get(s,[]) if fold(x) not in kw]  # Polish phrases ride after the English cap
        kw=kw+[x for x in al if x not in kw]  # an old (merged) skill name still finds its new home
        out[s]=dict(plugin=plug,role=roles,engine=eng,content_kind=KIND.get(s) or kind(s,desc),keywords=kw,aliases=al)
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
