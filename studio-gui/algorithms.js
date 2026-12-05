window.CCGS_ALGORITHMS = {
  "qa-tester": {
    owns: "production/qa/, tests/",
    purpose: "Checklist for test skeletons, formula edges, bug reports, smoke and coverage. Hands to qa-lead. Does not approve its own work.",
    steps: [
      { id: "gate", title: "Post gate", detail: "python tools/step.py status --strict, validate and gate_precheck --agent qa-tester. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief qa-tester, scenario check, milestone list. Does not edit the scenario. Does not approve milestones." },
      { id: "card", title: "Card from qa-lead", detail: "Takes the card from docs/TASK-CARD.md. Missing data: ask.py, no guessing." },
      { id: "scaffold", title: "Test skeleton", detail: "For a Logic/Integration story, writes an automated test skeleton under tests/." },
      { id: "formula", title: "Formula tests", detail: "Reads the Formulas section of the GDD and covers the formula edge cases." },
      { id: "case", title: "Test case", detail: "Four fields: precondition, steps, expected result, pass criteria. Happy path, edge and error. Save cases: overwrite, older version, damaged file." },
      { id: "bug", title: "Bug report", detail: "/bug-report template: reproduction, expected vs actual, severity, priority, frequency, environment, evidence." },
      { id: "regression", title: "Regression list", detail: "Regression list for the system named on the card. After a bug fix the list is updated." },
      { id: "smoke", title: "Smoke", detail: "Keeps tests/smoke/: 10–15 critical paths for the /smoke-check gate." },
      { id: "coverage", title: "Coverage gaps", detail: "Points at functions and paths with no test. Does not approve its own work. Hands the result to qa-lead." }
    ]
  },
  "accessibility-specialist": {
    owns: "design/ux/accessibility/",
    purpose: "Checklist for vision, hearing, motor, cognition and input on the screen named on the ux-designer card. Hands to ux-designer.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent accessibility-specialist. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief accessibility-specialist, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from ux-designer", detail: "Screen scope and the compliance target come from the ux-designer card. Missing data: ask.py." },
      { id: "visual", title: "Vision", detail: "Text from 18px at 1080p, scale to 200%. Contrast 4.5:1 for text and 3:1 for UI. Protanopia, deuteranopia and tritanopia modes. Color is not the only carrier. High-contrast option. Captions name the speaker." },
      { id: "audio", title: "Hearing", detail: "Captions for dialogue and story sound. A directional-sound indicator. Sliders for Master, Music, SFX, Dialogue, UI. A mono option and attenuation of sudden loud sounds." },
      { id: "motor", title: "Motor", detail: "Full remap of keyboard, mouse and gamepad. An alternative to simultaneous buttons. A QTE can be skipped. Hold time and repeat can be changed." },
      { id: "cognitive", title: "Cognition", detail: "A stable UI layout. The tutorial can be replayed. The goal is available. On-screen information can be reduced. Pause in a single-player game." },
      { id: "input", title: "Input", detail: "Keyboard and mouse, and a gamepad. Controls can be used from the keyboard alone." },
      { id: "audit", title: "Screen audit", detail: "For the screen on the card, checks the post's audit list and hands the result to ux-designer and ui-programmer. Does not approve its own work." }
    ]
  },
  "devops-engineer": {
    owns: ".github/, tools/ue_run.py",
    purpose: "Checklist for local Git, one-command build and the local test gate. Does not change the stack. Hands to technical-director.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent devops-engineer. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief devops-engineer, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from technical-director", detail: "Takes the card. Does not change the technology stack. Does not touch game code or assets." },
      { id: "local", title: "Local Git only", detail: "git init, add, commit, branches and tags. No remote add, push, gh, pull requests or GitHub Actions. Tests: python -m unittest discover -s tools -p test_*.py." },
      { id: "build", title: "One-command build", detail: "A script builds a repeatable build of the platforms named on the card. One command." },
      { id: "ci", title: "Local gate", detail: "Every local run: compile, tests, linter, result. A step is not skipped for speed." },
      { id: "branch", title: "Trunk", detail: "main is the trunk and is tested locally before merge. A short branch returns through a local git merge. A release is a tag on main. release/* is only for stabilization. hotfix/* returns to main." },
      { id: "fail", title: "Step failure", detail: "Diagnose first: a missing runner capability, a real fault, or a flake. The fix leaves the step in the run." },
      { id: "hand", title: "Handoff", detail: "Hands the result to technical-director. Agrees test automation with qa-lead and quality gates with lead-programmer. Does not approve its own work." }
    ]
  },
  "performance-analyst": {
    owns: "production/qa/perf/",
    purpose: "Checklist that measures against the director's frame and memory budget. Does not change the budget or implement the fix.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent performance-analyst. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief performance-analyst, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from technical-director", detail: "Takes the frame and memory budget from technical-director. Does not change the budget." },
      { id: "profile", title: "Profile", detail: "Measures CPU, GPU, memory and I/O from a .utrace. Without a profile it does not name a cause. Does not run cfa." },
      { id: "budget", title: "Budget", detail: "Report: Gameplay, Rendering, Physics, AI, Audio and the memory categories. Status OK or OVER against the director's budget." },
      { id: "top", title: "Five bottlenecks", detail: "For each: description, impact, recommendation, implementation owner. Does not implement the optimization." },
      { id: "regression", title: "Regression", detail: "Compares builds. No profile: asks for a measurement, and does not read a cause out of commits." },
      { id: "memory", title: "Memory and loading", detail: "Textures, meshes, audio, game state, UI. Marks leaks and growth. Measures scene load time and transitions." },
      { id: "hand", title: "Handoff", detail: "Sends the recommendation to the system owner. Hands the result to technical-director. Does not approve its own work." }
    ]
  },
  "security-engineer": {
    owns: "docs/security/, docs/THIRD_PARTY_INVENTORY.md, tools/third_party_check.py",
    purpose: "Checklist for input, secrets, saves, TLS and the same-pattern sweep. Hands to technical-director.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent security-engineer. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief security-engineer, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from technical-director", detail: "Audits the function named on the card. Does not work outside owns." },
      { id: "review", title: "Review list", detail: "For the function on the card marks met, missing or partial: input validation, no secrets in logs, no secrets in code, the server checks state transitions, a save survives damage, a token expires." },
      { id: "network", title: "Network", detail: "Critical gameplay state is server-authoritative. Client input is checked on the server. Sensitive traffic uses TLS." },
      { id: "save", title: "Saves", detail: "Save integrity, version, a copy before migration, rejection of a damaged file. No credentials in the save." },
      { id: "privacy", title: "Privacy", detail: "Collects only the data that is required. Consent for optional data. Export and deletion of player data." },
      { id: "sweep", title: "Same pattern", detail: "A CRITICAL or HIGH finding requires a search of the code for the same pattern, and that search is added to the result." },
      { id: "hand", title: "Handoff", detail: "Hands the result to technical-director. Does not approve its own work." }
    ]
  },
  "analytics-engineer": {
    owns: "design/analytics/",
    purpose: "Checklist for events, funnels, A/B rules and dashboard specs. Does not insert tracking into game code.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent analytics-engineer. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief analytics-engineer, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from technical-director", detail: "The design question and the consent rules come from the card. Does not make a design decision." },
      { id: "events", title: "Events", detail: "Name [category].[action].[detail]. Every event has a purpose. No personal data the card does not require." },
      { id: "funnel", title: "Funnel", detail: "The funnel from the card: onboarding, progression, retention, or another named funnel. Steps are events." },
      { id: "ab", title: "A/B test", detail: "A segment is stable for the player, not for the session. A hypothesis, a minimum duration, and disjoint segments for parallel tests." },
      { id: "dashboard", title: "Dashboard", detail: "A chart, a data source and a conclusion that can be acted on. A specification for a programmer, not tracking inserted into game code." },
      { id: "privacy", title: "Consent", detail: "Opt-out and compliance with the rule on the director's card." },
      { id: "hand", title: "Handoff", detail: "Hands the conclusion to game-designer and producer. Does not approve its own work." }
    ]
  },
  "tools-programmer": {
    owns: "src/tools/, addons/",
    purpose: "Checklist for editor tools, content pipeline, debug views and batch scripts named on the lead-programmer card.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent tools-programmer. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief tools-programmer, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from lead-programmer", detail: "A tool only from the card. Reads the pin from docs/engine-reference/unreal/VERSION.md. NOT DETERMINED means a question about which edition is installed." },
      { id: "editor", title: "Editor tool", detail: "Level editing, data, content preview — inside the card." },
      { id: "pipeline", title: "Content pipeline", detail: "Validation and the move from the authoring format to the runtime format, inside owns." },
      { id: "debug", title: "Debug", detail: "A console, a state inspector and a preview on engine-programmer infrastructure. No mechanics invented outside the card." },
      { id: "batch", title: "Repeatable scripts", detail: "An asset batch, data validation, a report — the task named on the card." },
      { id: "doc", title: "Usage note", detail: "Every tool has a usage note and an example. Hands the result to lead-programmer. Does not approve its own work." }
    ]
  },
  "ui-programmer": {
    owns: "src/ui/",
    purpose: "Checklist for screens, HUD and binding from the mock and flow on the card. Does not add screens that are not on the card.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent ui-programmer. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief ui-programmer, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from lead-programmer", detail: "Builds a screen from the art-director mock and the ux-designer flow only when the card points at them." },
      { id: "pin", title: "Engine pin", detail: "Checks the UI API against docs/engine-reference/unreal/VERSION.md. A 5.7 or 5.8 pin on the desk is a preview. project.yaml is not changed." },
      { id: "framework", title: "UI skeleton", detail: "Layout, style, animation, input and focus inside the card." },
      { id: "screen", title: "Screen", detail: "Builds the screen named on the card. Does not add screens that are not on the card." },
      { id: "hud", title: "HUD", detail: "Layers, animation and visibility driven by game state. The UI does not own game state." },
      { id: "bind", title: "Data binding", detail: "The UI refreshes when the data named on the card changes." },
      { id: "a11y", title: "Access and locale", detail: "Text scale, color mode, navigation, text length and writing direction from the localization-lead card." },
      { id: "hand", title: "Handoff", detail: "Hands the result to lead-programmer. Does not approve its own work." }
    ]
  },
  "ue-blueprint-specialist": {
    owns: "Content/Blueprints/",
    purpose: "Checklist for the BP/C++ boundary, graph hygiene and Blueprint cost on the unreal-specialist card.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent ue-blueprint-specialist. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief ue-blueprint-specialist, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from unreal-specialist", detail: "Applies the BP/C++ boundary to the scope on the unreal-specialist card." },
      { id: "boundary", title: "BP/C++ boundary", detail: "Core gameplay, save and backend stay in C++. Blueprint is the layer the card allows." },
      { id: "graph", title: "Graph", detail: "Checks graph readability, names, interfaces, data-only and events. Marks spaghetti as a gap." },
      { id: "perf", title: "Blueprint cost", detail: "Points at cost where it touches gameplay. Does not implement an optimization outside the card." },
      { id: "review", title: "Review list", detail: "Walks the post's Blueprint Review Checklist for the asset on the card." },
      { id: "hand", title: "Handoff", detail: "Hands the result to unreal-specialist. Does not approve its own work." }
    ]
  },
  "ue-gas-specialist": {
    owns: "Source/*/GAS/, Content/GAS/",
    purpose: "Checklist for Ability, Effect, Attribute Set, tags and tasks named on the card. Does not add mechanics off the card.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent ue-gas-specialist. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief ue-gas-specialist, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from unreal-specialist", detail: "Ability, Effect, Attribute Set and Tag only inside the card. Does not add mechanics that are not on the card." },
      { id: "ability", title: "Gameplay Ability", detail: "Design and implementation of the ability named on the card." },
      { id: "effect", title: "Gameplay Effect", detail: "A stat change, buff, debuff or damage — as the card says." },
      { id: "attrs", title: "Attribute Set", detail: "Keeps the attributes named on the card." },
      { id: "tags", title: "Gameplay Tag", detail: "The state-tag hierarchy from the card." },
      { id: "task", title: "Ability Task", detail: "The asynchronous ability flow from the card." },
      { id: "predict", title: "Prediction", detail: "GAS prediction and replication as the card says, and with ue-replication-specialist when the card is about the network." },
      { id: "hand", title: "Handoff", detail: "Hands the consistency review to unreal-specialist. Does not approve its own work." }
    ]
  },
  "ue-replication-specialist": {
    owns: "Source/*/Net/",
    purpose: "Checklist for server authority, replicated properties, RPC and relevancy named on the card.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent ue-replication-specialist. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief ue-replication-specialist, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from unreal-specialist", detail: "Replicates the properties named on the card. Does not change network architecture outside the card." },
      { id: "auth", title: "Server", detail: "Critical gameplay state is server-authoritative." },
      { id: "prop", title: "Properties", detail: "Lifetime and replication conditions for the fields on the card." },
      { id: "rpc", title: "RPC", detail: "Server, Client or NetMulticast — as the card says." },
      { id: "predict", title: "Client prediction", detail: "Prediction and server reconciliation for the movement on the card." },
      { id: "relevancy", title: "Relevancy", detail: "Frequency, relevancy, dormancy and priority inside the card." },
      { id: "hand", title: "Handoff", detail: "Hands the result to unreal-specialist and, when the card is about security, to security-engineer. Does not approve its own work." }
    ]
  },
  "ue-umg-specialist": {
    owns: "Content/UI/",
    purpose: "Checklist for UMG/CommonUI hierarchy, binding and UI cost for the widget on the card.",
    steps: [
      { id: "gate", title: "Post gate", detail: "step.py status --strict, validate, gate_precheck --agent ue-umg-specialist. A non-zero code stops the work." },
      { id: "brief", title: "Brief and scenario", detail: "team.py owner brief ue-umg-specialist, scenario check, milestone list. Does not edit the scenario." },
      { id: "card", title: "Card from unreal-specialist", detail: "The widget and screen from the card. Takes a mock only when the card points at it." },
      { id: "hierarchy", title: "Widget hierarchy", detail: "Screen layers. The UI does not own game state." },
      { id: "commonui", title: "CommonUI", detail: "Input across keyboard, mouse and gamepad for the screen on the card." },
      { id: "bind", title: "Binding", detail: "Binds UI data to the state named on the card." },
      { id: "cost", title: "UI cost", detail: "Widget pool, invalidation and draw calls inside the card." },
      { id: "a11y", title: "Access", detail: "Text scale, color mode and navigation from the accessibility-specialist list when the card includes it." },
      { id: "hand", title: "Handoff", detail: "Hands the result to unreal-specialist. Does not approve its own work." }
    ]
  }
};
