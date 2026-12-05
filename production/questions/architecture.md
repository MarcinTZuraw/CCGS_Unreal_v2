# Questions: architecture

Questions and answers for this section. Write only through `python tools/ask.py` (format: tools/ask.py --help).

## Q-ARCHITECTURE-001
- id: Q-ARCHITECTURE-001
- section: architecture
- question: engine_plugins: enable these 37 engine plugins (Epic, present in UE 5.7.4 and 5.8.4) for both pins: GameplayAbilities, EnhancedInput, CommonUI, ModelViewViewModel, GameFeatures, ModularGameplay, DataValidation, Interchange, ControlRig, IKRig, PoseSearch, MotionWarping, ContextualAnimation, GameplayCameras, Mover, ChaosVehiclesPlugin, StateTree, SmartObjects, MassGameplay, ZoneGraph, TargetingSystem, PCG, Water, LandscapePatch, GeometryCollectionPlugin, Niagara, Metasound, AudioModulation, Harmonix, ChaosCloth, HairStrands, MetaHumanCharacter, Mutable, Iris, NetworkPrediction, OnlineServicesEOS, Gauntlet ?
- asked_by: producer
- why: CCGS requirement: min. 30 engine plugins for the AAA template genres; inventory from installed engines UE_5.7 and UE_5.8
- status: answered
- answer: user 2026-11-28: approved all, both pins (approve_all). Experimental (EXP) plugins need owner risk acceptance before a Shipping package.
- date: 2026-11-28

## Q-ARCHITECTURE-002
- id: Q-ARCHITECTURE-002
- section: architecture
- question: engine_plugins: add PythonScriptPlugin and EditorScriptingUtilities (Epic, Beta, present in UE 5.7.4 and 5.8.4) to both pins?
- asked_by: producer
- why: Skill execution packs use editor Python audits; without these plugins every Python step is not applicable
- status: answered
- answer: user 2026-11-28: approved both, both pins (add_both). Used for editor-side audits in skills; both are Beta in the installed engines.
- date: 2026-11-28
