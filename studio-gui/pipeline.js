window.CCGS_PIPELINE = {
  source: "Schema: How to build games with AI",
  edition: "The engine for this edition is chosen: Unreal 5.7.4 or 5.8.4. Unity, Godot and Roblox from the poster are not the project engine. The poster program list does not enter the toolchain.",
  cannot: [
    { rule: "Creative vision", owners: ["creative-director"] },
    { rule: "Gameplay", owners: ["game-designer", "gameplay-programmer"] },
    { rule: "Balance", owners: ["economy-designer", "systems-designer"] },
    { rule: "Human playtest", owners: ["qa-lead"] },
    { rule: "Original ideas", owners: ["creative-director", "writer", "world-builder"] },
    { rule: "Player opinions", owners: ["community-manager"] }
  ],
  steps: [
    {
      n: 1,
      title: "Game plan",
      mode: "agent",
      owners: ["creative-director", "producer", "game-designer"],
      items: ["Genre, style, audience, mode and monetization come from the directorate card", "An empty field in project.yaml stays empty"],
      rule: "An algorithm does not set the vision or an original idea."
    },
    {
      n: 2,
      title: "GDD",
      mode: "agent",
      owners: ["game-designer", "narrative-director", "systems-designer", "economy-designer"],
      items: ["Loop, story, controls, combat, progression, economy, levels, characters, UI, win condition"],
      rule: "A clear GDD comes before code. An algorithm works only inside the card."
    },
    {
      n: 3,
      title: "Engine",
      mode: "agent",
      owners: ["technical-director", "unreal-specialist"],
      items: ["Pin 5.7.4 or 5.8.4", "Language C++", "Chaos physics"],
      rule: "The engine choice from the poster is not reopened."
    },
    {
      n: 4,
      title: "Code",
      mode: "algorithm",
      owners: ["lead-programmer", "unreal-specialist", "gameplay-programmer", "ai-programmer", "engine-programmer", "network-programmer"],
      algorithms: ["tools-programmer", "ui-programmer", "ue-blueprint-specialist", "ue-gas-specialist", "ue-replication-specialist", "ue-umg-specialist"],
      items: ["Movement, enemy AI, combat, inventory, menu, save, UI and network logic — only when the card names them"],
      rule: "Code from an algorithm is reviewed by lead-programmer or unreal-specialist. An algorithm does not approve its own work."
    },
    {
      n: 5,
      title: "Assets",
      mode: "agent",
      owners: ["art-director", "technical-artist"],
      algorithms: ["ui-programmer", "ue-umg-specialist"],
      items: ["Characters, environment, weapons, icons, UI, textures, props, backgrounds"],
      rule: "art-director holds the style. The UI algorithm does not change the visual direction."
    },
    {
      n: 6,
      title: "Levels",
      mode: "agent",
      owners: ["level-designer"],
      items: ["Maps, dungeons, cities, forests, missions, enemy placement, puzzle layout"],
      rule: "level-designer finishes each level. The algorithm for this post does not run it."
    },
    {
      n: 7,
      title: "NPC",
      mode: "agent",
      owners: ["ai-programmer", "writer", "narrative-director"],
      items: ["Personality, dialogue, questions, background, relationships"],
      rule: "narrative-director reviews conversations for quality and consistency."
    },
    {
      n: 8,
      title: "Animation",
      mode: "agent",
      owners: ["technical-artist"],
      items: ["Walk, run, combat, facial animation, emotes"],
      rule: "Animation is finished before release."
    },
    {
      n: 9,
      title: "Audio",
      mode: "agent",
      owners: ["audio-director", "sound-designer"],
      items: ["Background music, effects, ambience, voices, narration"],
      rule: "audio-director checks the right to use a sound. Generators from the poster are not the toolchain."
    },
    {
      n: 10,
      title: "Test",
      mode: "algorithm",
      owners: ["qa-lead"],
      algorithms: ["qa-tester"],
      items: ["Bugs, crashes, missing assets, performance, textures, gameplay problems"],
      rule: "The algorithm detects these fault classes. A human playtest stays with qa-lead and does not close the gate alone."
    },
    {
      n: 11,
      title: "Optimization",
      mode: "algorithm",
      owners: ["technical-director"],
      algorithms: ["performance-analyst"],
      items: ["FPS, load time, memory, lighting, textures, file size"],
      rule: "Measurement comes before release. Only technical-director changes a budget. Implementation belongs to the system owner."
    },
    {
      n: 12,
      title: "Release",
      mode: "algorithm",
      owners: ["release-manager"],
      algorithms: ["devops-engineer"],
      items: ["Local build", "Tag on main", "release-manager owns the platform requirements"],
      rule: "No remote, no push, and no stores added from the poster. Player opinions stay with community-manager."
    }
  ],
  limits: {
    "analytics-engineer": "This algorithm does not replace player opinions. They stay with community-manager.",
    "security-engineer": "The review stays in this post's owns and returns to technical-director.",
    "accessibility-specialist": "The result returns to ux-designer. It does not change art-director's direction."
  }
};
