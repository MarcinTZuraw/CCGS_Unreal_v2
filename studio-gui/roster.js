window.CCGS_ROSTER = [
  {
    "id": "creative-director",
    "tier": 1,
    "dept": "directorate",
    "reportsTo": "user",
    "peer": "technical-director",
    "domain": "Creative vision, pillars, tone, final design arbitration",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Creative vision, pillars, tone, final design arbitration"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Creative vision, pillars, tone, final design arbitration"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Creative vision, pillars, tone, final design arbitration"
      }
    ]
  },
  {
    "id": "technical-director",
    "tier": 1,
    "dept": "directorate",
    "reportsTo": "user",
    "peer": "creative-director",
    "domain": "Technical vision, architecture, ADR acceptance, performance budgets",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Technical vision, architecture, ADR acceptance, performance budgets"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Technical vision, architecture, ADR acceptance, performance budgets"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Technical vision, architecture, ADR acceptance, performance budgets"
      }
    ]
  },
  {
    "id": "producer",
    "tier": 1,
    "dept": "directorate",
    "reportsTo": "user",
    "peer": "technical-director",
    "domain": "Schedule, scope, risks, cross-team coordination and change propagation",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Schedule, scope, risks, cross-team coordination and change propagation"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Schedule, scope, risks, cross-team coordination and change propagation"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Schedule, scope, risks, cross-team coordination and change propagation"
      }
    ]
  },
  {
    "id": "game-designer",
    "tier": 2,
    "dept": "gameplay",
    "reportsTo": "creative-director",
    "peer": "lead-programmer",
    "domain": "Mechanics, systems, progression and balance design",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Mechanics, systems, progression and balance design"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Mechanics, systems, progression and balance design"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Mechanics, systems, progression and balance design"
      }
    ]
  },
  {
    "id": "lead-programmer",
    "tier": 2,
    "dept": "technical",
    "reportsTo": "technical-director",
    "peer": "qa-lead",
    "domain": "Code architecture, code review, API design, refactoring",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Code architecture, code review, API design, refactoring"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Code architecture, code review, API design, refactoring"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Code architecture, code review, API design, refactoring"
      }
    ]
  },
  {
    "id": "art-director",
    "tier": 2,
    "dept": "world",
    "reportsTo": "creative-director",
    "peer": "lead-programmer",
    "domain": "Visual direction, art bible, asset standards",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Visual direction, art bible, asset standards"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Visual direction, art bible, asset standards"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Visual direction, art bible, asset standards"
      }
    ]
  },
  {
    "id": "audio-director",
    "tier": 2,
    "dept": "audio",
    "reportsTo": "creative-director",
    "peer": "art-director",
    "domain": "Music/sound direction and audio implementation strategy",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Music/sound direction and audio implementation strategy"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Music/sound direction and audio implementation strategy"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Music/sound direction and audio implementation strategy"
      }
    ]
  },
  {
    "id": "narrative-director",
    "tier": 2,
    "dept": "narrative",
    "reportsTo": "creative-director",
    "peer": "game-designer",
    "domain": "Story, world, character and dialogue strategy",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Story, world, character and dialogue strategy"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Story, world, character and dialogue strategy"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Story, world, character and dialogue strategy"
      }
    ]
  },
  {
    "id": "qa-lead",
    "tier": 2,
    "dept": "quality",
    "reportsTo": "producer",
    "peer": "lead-programmer",
    "domain": "Test strategy, bug triage, release readiness, regression planning",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Test strategy, bug triage, release readiness, regression planning"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Test strategy, bug triage, release readiness, regression planning"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Test strategy, bug triage, release readiness, regression planning"
      }
    ]
  },
  {
    "id": "release-manager",
    "tier": 2,
    "dept": "production",
    "reportsTo": "producer",
    "peer": "qa-lead",
    "domain": "Build/release pipeline, versioning, changelogs, rollbacks",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Build/release pipeline, versioning, changelogs, rollbacks"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Build/release pipeline, versioning, changelogs, rollbacks"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Build/release pipeline, versioning, changelogs, rollbacks"
      }
    ]
  },
  {
    "id": "localization-lead",
    "tier": 2,
    "dept": "production",
    "reportsTo": "producer",
    "peer": "narrative-director",
    "domain": "String externalisation, translation pipeline, locale testing",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "String externalisation, translation pipeline, locale testing"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "String externalisation, translation pipeline, locale testing"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "String externalisation, translation pipeline, locale testing"
      }
    ]
  },
  {
    "id": "systems-designer",
    "tier": 3,
    "dept": "gameplay",
    "reportsTo": "game-designer",
    "peer": "economy-designer",
    "domain": "Specific mechanics, formulas, loops",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Specific mechanics, formulas, loops"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Specific mechanics, formulas, loops"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Specific mechanics, formulas, loops"
      }
    ]
  },
  {
    "id": "level-designer",
    "tier": 3,
    "dept": "world",
    "reportsTo": "game-designer",
    "peer": "world-builder",
    "domain": "Level layouts, pacing, encounter design",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Level layouts, pacing, encounter design"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Level layouts, pacing, encounter design"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Level layouts, pacing, encounter design"
      }
    ]
  },
  {
    "id": "economy-designer",
    "tier": 3,
    "dept": "gameplay",
    "reportsTo": "game-designer",
    "peer": "systems-designer",
    "domain": "Resource economies, loot tables, progression curves",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Resource economies, loot tables, progression curves"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Resource economies, loot tables, progression curves"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Resource economies, loot tables, progression curves"
      }
    ]
  },
  {
    "id": "live-ops-designer",
    "tier": 3,
    "dept": "production",
    "reportsTo": "game-designer",
    "peer": "economy-designer",
    "domain": "Seasons, events, battle passes, retention",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Seasons, events, battle passes, retention"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Seasons, events, battle passes, retention"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Seasons, events, battle passes, retention"
      }
    ]
  },
  {
    "id": "gameplay-programmer",
    "tier": 3,
    "dept": "gameplay",
    "reportsTo": "lead-programmer",
    "peer": "ai-programmer",
    "domain": "Gameplay features and systems code",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Gameplay features and systems code"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Gameplay features and systems code"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Gameplay features and systems code"
      }
    ]
  },
  {
    "id": "engine-programmer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "lead-programmer",
    "peer": "performance-analyst",
    "domain": "Core engine systems, rendering, physics, memory",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Core engine systems, rendering, physics, memory"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Core engine systems, rendering, physics, memory"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Core engine systems, rendering, physics, memory"
      },
      {
        "id": "ue-native",
        "title": "Run the engine's native modules",
        "detail": "Core engine systems, rendering, physics, memory"
      }
    ]
  },
  {
    "id": "ai-programmer",
    "tier": 3,
    "dept": "gameplay",
    "reportsTo": "lead-programmer",
    "peer": "gameplay-programmer",
    "domain": "Behavior trees, pathfinding, NPC logic, Mass/StateTree AI",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Behavior trees, pathfinding, NPC logic, Mass/StateTree AI"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Behavior trees, pathfinding, NPC logic, Mass/StateTree AI"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Behavior trees, pathfinding, NPC logic, Mass/StateTree AI"
      }
    ]
  },
  {
    "id": "network-programmer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "lead-programmer",
    "peer": "security-engineer",
    "domain": "Netcode, replication, lag compensation, matchmaking",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Netcode, replication, lag compensation, matchmaking"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Netcode, replication, lag compensation, matchmaking"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Netcode, replication, lag compensation, matchmaking"
      }
    ]
  },
  {
    "id": "tools-programmer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "lead-programmer",
    "peer": "devops-engineer",
    "domain": "Editor extensions, pipeline tools, debug utilities",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Editor extensions, pipeline tools, debug utilities"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Editor extensions, pipeline tools, debug utilities"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Editor extensions, pipeline tools, debug utilities"
      }
    ]
  },
  {
    "id": "ui-programmer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "lead-programmer",
    "peer": "ux-designer",
    "domain": "UI framework, screens, widgets, data binding",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "UI framework, screens, widgets, data binding"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "UI framework, screens, widgets, data binding"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "UI framework, screens, widgets, data binding"
      }
    ]
  },
  {
    "id": "technical-artist",
    "tier": 3,
    "dept": "world",
    "reportsTo": "art-director",
    "peer": "engine-programmer",
    "domain": "Shaders, VFX, optimisation, art pipeline tools",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Shaders, VFX, optimisation, art pipeline tools"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Shaders, VFX, optimisation, art pipeline tools"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Shaders, VFX, optimisation, art pipeline tools"
      },
      {
        "id": "ue-import",
        "title": "Run the asset import",
        "detail": "Shaders, VFX, optimisation, art pipeline tools"
      }
    ]
  },
  {
    "id": "sound-designer",
    "tier": 3,
    "dept": "audio",
    "reportsTo": "audio-director",
    "peer": "level-designer",
    "domain": "SFX design docs, audio event lists, mixing notes",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "SFX design docs, audio event lists, mixing notes"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "SFX design docs, audio event lists, mixing notes"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "SFX design docs, audio event lists, mixing notes"
      }
    ]
  },
  {
    "id": "writer",
    "tier": 3,
    "dept": "narrative",
    "reportsTo": "narrative-director",
    "peer": "world-builder",
    "domain": "Dialogue, lore entries, item descriptions",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Dialogue, lore entries, item descriptions"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Dialogue, lore entries, item descriptions"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Dialogue, lore entries, item descriptions"
      }
    ]
  },
  {
    "id": "world-builder",
    "tier": 3,
    "dept": "narrative",
    "reportsTo": "narrative-director",
    "peer": "writer",
    "domain": "World rules, factions, history, geography",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "World rules, factions, history, geography"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "World rules, factions, history, geography"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "World rules, factions, history, geography"
      }
    ]
  },
  {
    "id": "qa-tester",
    "tier": 3,
    "dept": "quality",
    "reportsTo": "qa-lead",
    "peer": "gameplay-programmer",
    "domain": "Test cases, bug reports, test execution",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Test cases, bug reports, test execution"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Test cases, bug reports, test execution"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Test cases, bug reports, test execution"
      }
    ]
  },
  {
    "id": "performance-analyst",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "technical-director",
    "peer": "engine-programmer",
    "domain": "Profiling, optimisation recommendations, memory analysis",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Profiling, optimisation recommendations, memory analysis"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Profiling, optimisation recommendations, memory analysis"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Profiling, optimisation recommendations, memory analysis"
      },
      {
        "id": "ue-perf",
        "title": "Run the engine profiling",
        "detail": "Profiling, optimisation recommendations, memory analysis"
      }
    ]
  },
  {
    "id": "devops-engineer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "technical-director",
    "peer": "release-manager",
    "domain": "CI/CD, build scripts, version-control workflow",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "CI/CD, build scripts, version-control workflow"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "CI/CD, build scripts, version-control workflow"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "CI/CD, build scripts, version-control workflow"
      },
      {
        "id": "ue-export",
        "title": "Run the build and export",
        "detail": "CI/CD, build scripts, version-control workflow"
      }
    ]
  },
  {
    "id": "analytics-engineer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "technical-director",
    "peer": "live-ops-designer",
    "domain": "Telemetry, dashboards, A/B test design",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Telemetry, dashboards, A/B test design"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Telemetry, dashboards, A/B test design"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Telemetry, dashboards, A/B test design"
      }
    ]
  },
  {
    "id": "ux-designer",
    "tier": 3,
    "dept": "world",
    "reportsTo": "art-director",
    "peer": "ui-programmer",
    "domain": "User flows, wireframes, input handling, accessibility",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "User flows, wireframes, input handling, accessibility"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "User flows, wireframes, input handling, accessibility"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "User flows, wireframes, input handling, accessibility"
      }
    ]
  },
  {
    "id": "prototyper",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "creative-director",
    "peer": "lead-programmer",
    "domain": "Throwaway prototypes and feasibility validation",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Throwaway prototypes and feasibility validation"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Throwaway prototypes and feasibility validation"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Throwaway prototypes and feasibility validation"
      }
    ]
  },
  {
    "id": "security-engineer",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "technical-director",
    "peer": "network-programmer",
    "domain": "Anti-cheat, exploit prevention, save and network security",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Anti-cheat, exploit prevention, save and network security"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Anti-cheat, exploit prevention, save and network security"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Anti-cheat, exploit prevention, save and network security"
      }
    ]
  },
  {
    "id": "accessibility-specialist",
    "tier": 3,
    "dept": "quality",
    "reportsTo": "ux-designer",
    "peer": "ui-programmer",
    "domain": "Accessibility compliance, remapping, text scaling, colourblind modes",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Accessibility compliance, remapping, text scaling, colourblind modes"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Accessibility compliance, remapping, text scaling, colourblind modes"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Accessibility compliance, remapping, text scaling, colourblind modes"
      }
    ]
  },
  {
    "id": "community-manager",
    "tier": 3,
    "dept": "production",
    "reportsTo": "producer",
    "peer": "live-ops-designer",
    "domain": "Patch notes, player feedback, community health",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Patch notes, player feedback, community health"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Patch notes, player feedback, community health"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Patch notes, player feedback, community health"
      }
    ]
  },
  {
    "id": "unreal-specialist",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "lead-programmer",
    "peer": "engine-programmer",
    "domain": "Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions"
      },
      {
        "id": "ue-authority",
        "title": "Hold the Unreal Engine authority",
        "detail": "Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions"
      },
      {
        "id": "ue-language",
        "title": "Keep game code in C++",
        "detail": "Project language: C++",
      },
      {
        "id": "ue-shader",
        "title": "Run the engine-post shaders",
        "detail": "specialists.shader: unreal-specialist"
      }
    ]
  },
  {
    "id": "ue-gas-specialist",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "unreal-specialist",
    "peer": "gameplay-programmer",
    "domain": "Gameplay Ability System",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Gameplay Ability System"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Gameplay Ability System"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Gameplay Ability System"
      }
    ]
  },
  {
    "id": "ue-blueprint-specialist",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "unreal-specialist",
    "peer": "technical-artist",
    "domain": "Blueprint architecture and BP/C++ boundary",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Blueprint architecture and BP/C++ boundary"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Blueprint architecture and BP/C++ boundary"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Blueprint architecture and BP/C++ boundary"
      }
    ]
  },
  {
    "id": "ue-replication-specialist",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "unreal-specialist",
    "peer": "network-programmer",
    "domain": "Property replication, RPCs, prediction, relevancy",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "Property replication, RPCs, prediction, relevancy"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "Property replication, RPCs, prediction, relevancy"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "Property replication, RPCs, prediction, relevancy"
      },
      {
        "id": "ue-net",
        "title": "Run replication and multiplayer",
        "detail": "Property replication, RPCs, prediction, relevancy"
      }
    ]
  },
  {
    "id": "ue-umg-specialist",
    "tier": 3,
    "dept": "technical",
    "reportsTo": "unreal-specialist",
    "peer": "ui-programmer",
    "domain": "UMG/CommonUI widgets, binding, input routing",
    "switchable": false,
    "aiOn": true,
    "tasks": [
      {
        "id": "scope",
        "title": "Take the scope from the supervisor",
        "detail": "UMG/CommonUI widgets, binding, input routing"
      },
      {
        "id": "work",
        "title": "Do the post's primary task",
        "detail": "UMG/CommonUI widgets, binding, input routing"
      },
      {
        "id": "hand",
        "title": "Hand the result to the reviewer",
        "detail": "UMG/CommonUI widgets, binding, input routing"
      },
      {
        "id": "ue-ui",
        "title": "Run the engine-post UI",
        "detail": "UMG/CommonUI widgets, binding, input routing"
      }
    ]
  }
];
