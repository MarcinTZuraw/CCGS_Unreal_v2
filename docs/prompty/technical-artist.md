# Prompts for agent `technical-artist`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## technical-artist-01

- **Skill:** `ue-movie-render-graph`
- **Verb:** Verify
- **Place:** `.claude/skills/ue-movie-render-graph/SKILL.md`
- **Context:** The editor catalog is not installed and does not create materials, effects, characters, animations, or sounds. Names from its examples are not project content.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the flags and conditions of a windowless Movie Render Graph render on pins 5.7.4 and 5.8.4: `-RenderOffScreen`, the ban on `-nullrhi` (on 5.8.4 it interrupts MRQ and MRG), `-AllowCommandletRendering`, and for audio `-muteaudio` instead of `-nosound`. Out of scope is starting a render without consent, enabling the MovieRenderPipeline plugin, and creating a shot.
- **Input:** .claude/skills/ue-movie-render-graph/SKILL.md, docs/EDYTOR-POLECENIA.md, and project.yaml (the engine_plugins list, without MovieRenderPipeline).
- **Success criterion:** The report collates the flags from the skill with the rule. The presence of `-nullrhi` or the absence of `-RenderOffScreen` is CONCERNS or FAIL. The plugin is not enabled. A render does not start without consent.

### Points

1. List from the skill the MRG start steps and the flags it names. Criterion: every flag has a quote or a note that it is not in the skill.
2. Compare them with the `-RenderOffScreen` rule and the ban on `-nullrhi` on both pins. Criterion: a mismatch is marked explicitly.
3. Mark the steps that require the MovieRenderPipeline plugin, which is not on the engine_plugins list. Criterion: those steps are blocked pending a user decision.

## technical-artist-02

- **Skill:** `ue-master-material-authoring`
- **Verb:** List
- **Place:** `.claude/skills/ue-master-material-authoring/SKILL.md`
- **Context:** The editor catalog is not installed and does not create materials. The editor rules on the 5.8 line stay, without creating assets from that catalog.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the authoring rules for a master material from the skill ue-master-material-authoring on pins 5.7.4 and 5.8.4. Out of scope is creating a material, changing Content/, and using names from the editor catalog as project content.
- **Input:** .claude/skills/ue-master-material-authoring/SKILL.md, docs/EDYTOR-POLECENIA.md, and docs/engine-reference/unreal/modules/rendering.md.
- **Success criterion:** The rule list has a source or NOT SOURCEABLE. No material was created. Catalog example names are marked as not project content.

### Points

1. List the parameter, instance, and ban rules from the skill. Criterion: every rule has a quote.
2. Mark APIs or nodes that are unconfirmed on one of the pins. Criterion: they are not recommended for use.

## technical-artist-03

- **Skill:** `ue-import-interchange`
- **Verb:** Compare
- **Place:** `.claude/skills/ue-import-interchange/SKILL.md`
- **Context:** The modeling program is Blender 5.2. OpenRouter is not part of the set. Import does not automatically create project content.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the difference of the Interchange path described in the skill ue-import-interchange versus the skill ue-interchange-58, separately for pin 5.7.4 and 5.8.4. Out of scope is importing an asset, writing to Content/, and starting a commandlet without consent.
- **Input:** .claude/skills/ue-import-interchange/SKILL.md, .claude/skills/ue-interchange-58/SKILL.md, and docs/BLENDER-MCP.md as the mesh-source boundary, without starting an import.
- **Success criterion:** The difference table assigns steps to a pin. Steps only for 5.8 are not recommended on 5.7.4. No file was imported.

### Points

1. List the steps of both skills. Criterion: every step has a pin or the note "both".
2. Mark the steps that start Interchange or write Content/. Criterion: they wait for consent and do not start in this prompt.

## technical-artist-04

- **Skill:** `asset-audit`
- **Verb:** Arrange
- **Place:** `.claude/skills/asset-audit/SKILL.md`
- **Context:** MetaHuman content is under the Epic licence and is not tagged `wlasny_PP`. Plugins of unknown licence stay at `licencja_nieznana`, for learning and tests only.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the provenance and licence control list from the skill asset-audit: `wlasny_PP`, `licencja_nieznana`, `pochodny_od_producenta`, MetaHuman content. Out of scope is deleting assets, changing a licence tag without a source, and copying Fab or MetaHuman content as `wlasny_PP`.
- **Input:** .claude/skills/asset-audit/SKILL.md, docs/ASSET_PROVENANCE.csv or tools/ASSET_PROVENANCE.md if the file exists, and THIRD_PARTY_NOTICES.md.
- **Success criterion:** The control list has a criterion for every licence tag. MetaHuman must not receive the tag `wlasny_PP`. This prompt deletes nothing and does not rewrite a licence.

### Points

1. List the audit fields from the skill and from the provenance register, if it exists. Criterion: every field has a source.
2. Record the ban on the tag `wlasny_PP` for MetaHuman content and the ban on deletion. Criterion: both bans are in the list explicitly.

## technical-artist-05

- **Skill:** `ue-niagara-vfx`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-niagara-vfx/SKILL.md`
- **Context:** The editor catalog is not installed and does not create effects. Names from its examples are not project content.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only marking the Niagara types and modules in the skill ue-niagara-vfx that must be confirmed in the pin documentation or in the engine headers; lack of confirmation is NOT SOURCEABLE. Out of scope is creating an emitter, starting Niagara, and using `-nullrhi` for a preview.
- **Input:** .claude/skills/ue-niagara-vfx/SKILL.md, docs/EDYTOR-POLECENIA.md, and docs/engine-reference/unreal/deprecated-apis.md.
- **Success criterion:** Every identifier has CONFIRMED or NOT SOURCEABLE on both pins. No emitter was created. If the skill mentions a windowless start, the report has `-RenderOffScreen`.

### Points

1. List the type and module names from the skill. Criterion: the list comes from the skill, not from memory outside the file.
2. Mark names without an anchor. Criterion: they are not recommended for use in the project.
