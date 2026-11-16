# Unreal skills -> responsible agents (UE 5.7, original skills; sources in THIRD_PARTY_NOTICES.md)

| Skill | Purpose | Responsible agents (hierarchy.json `skills`) |
|---|---|---|
| `/ue-cpp-conventions` | UE C++ conventions: UPROPERTY/GC, TObjectPtr, lifecycle, naming, includes, logging | unreal-specialist, lead-programmer, gameplay-programmer, engine-programmer |
| `/ue-bp-cpp-boundary` | What is C++ vs data-only BP vs graph; exposure specifiers | ue-blueprint-specialist, unreal-specialist, gameplay-programmer |
| `/ue-gas-setup` | GAS setup/audit: ASC placement, attributes, tags, effects, cues, prediction | ue-gas-specialist, gameplay-programmer |
| `/ue-enhanced-input` | Enhanced Input assets, binding, priorities, remapping | gameplay-programmer, ui-programmer, ue-umg-specialist, ux-designer, accessibility-specialist |
| `/ue-umg-commonui` | UMG/CommonUI stacks, focus, binding, UI performance | ue-umg-specialist, ui-programmer, accessibility-specialist |
| `/ue-niagara-vfx` | Niagara reuse, scalability, pooling, spawning, budgets | technical-artist |
| `/ue-world-partition` | World Partition config, data layers, HLOD, OFPA teamwork | world-builder, level-designer |
| `/ue-automation-tests` | Automation Spec/CQTest/Functional/Gauntlet tied to acceptance criteria | qa-lead, qa-tester, devops-engineer, lead-programmer |
| `/ue-build-package` | UBT/Live Coding/BuildCookRun packaging with preflight and verification | devops-engineer, release-manager |
| `/ue-insights-profile` | stat commands + Unreal Insights traces vs budgets | performance-analyst, engine-programmer |
| `/ue-source-control` | Git LFS / Perforce setup and exclusive checkout for binary assets | devops-engineer, release-manager |
| `/ue-asset-pipeline` | Naming, folders, soft references, validation (reuse-first) | technical-artist, tools-programmer, art-director, ue-blueprint-specialist |
| `/ue-plugin-dev` | .uplugin/Build.cs/modules, packaging, allowlist | tools-programmer, engine-programmer, unreal-specialist |
| `/ue-mass-ai` | BT/StateTree/EQS vs Mass Entity decision and design | ai-programmer |
| `/ue-metasounds` | MetaSounds/attenuation/concurrency/submix/Quartz specs on existing assets | sound-designer, audio-director |
| `/ue-physics-chaos` | Collision, Chaos settings, hit events, debugging | engine-programmer, gameplay-programmer |
| `/ue-replication-audit` | Replication/RPC/relevancy/security audit | ue-replication-specialist, network-programmer, security-engineer, ue-gas-specialist |

Team-system skills (`/day-start`, `/day-end`, `/handoff`, `/lock-status`) are assigned to all 39 agents; `/peer-review` and `/gap-fill` to directors and leads;
`/team-status` to directors, `lead-programmer`, `qa-lead`. The per-agent list is in `production/team/hierarchy.json` and in each agent file ("Team workspace and skills").
