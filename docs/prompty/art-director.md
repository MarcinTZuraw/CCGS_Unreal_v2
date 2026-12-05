---
licence: wlasny_PP
agent: art-director
zrodlo: wlasny_PP
---

# Prompts for agent `art-director`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-art-director-01 — Recording or checking one chapter of the visual bible

- **Agent:** `art-director`
- **Skill:** `art-bible` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing visual bible or an indicated existing chapter (palette, shape, material, light, or UI style).
- **Place:** An existing visual-bible file indicated in the task; if the chapter does not exist yet, the result is only a list of gaps in `production/team/art-director/notes.md`.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only one indicated chapter of the visual bible. Out of scope: asset production, new locations, the whole project style, image generation.
- **Criterion:** The chapter has the existing decisions recorded, or an explicit list of gaps. Nothing that is not in the input or in `PROJECT_TRUTH.md` is added as a fact.
- **Large task:**
  1. Read the indicated file and cut out only the indicated chapter. **Point criterion:** Quotes come from that file. Other chapters stay out of scope.
     A failed point starts over. The next point waits.
  2. Record the decisions of that chapter and the places where a decision is missing. **Point criterion:** Every gap is a question, not a new art decision.
     A failed point starts over. The next point waits.
  3. Hand the record to review before writing. Do not change the bible without confirmation. **Point criterion:** The bible file stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-art-director-02 — Audit of one category of existing assets

- **Agent:** `art-director`
- **Skill:** `asset-audit` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing asset category (for example materials or textures) and an existing naming convention or budget, if one is in the repository.
- **Place:** An existing asset list, naming convention, or catalog indicated in the task, that already exists.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Review
- **Scope:** Only one indicated asset category. Criteria: names, size budget, format, licence, orphaned references. Out of scope: deleting files, importing new assets, the whole Content.
- **Criterion:** The report lists matching, non-matching, and orphaned items only from that category, with a repository-relative path. No permanent deletion.
- **Large task:**
  1. Determine the naming convention and budget in force from an existing file. **Point criterion:** The source is an existing file. A missing convention is recorded, not invented.
     A failed point starts over. The next point waits.
  2. Review the indicated category and mark agreement, a violation, a missing licence, or an orphan. **Point criterion:** Every item has a relative path and one state. No drive letters.
     A failed point starts over. The next point waits.
  3. Write the report for review. Do not move or delete files in this run. **Point criterion:** The asset repository stays untouched.
     A failed point starts over. The next point waits.

## P-art-director-03 — Specification of one asset type before production

- **Agent:** `art-director`
- **Skill:** `asset-spec` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing visual bible or an existing GDD, and an indicated asset type that is to be specified (a mesh, texture, material, or animation already named in the document).
- **Place:** An existing record of the asset type in the bible or in the GDD, indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Specify
- **Scope:** Only one indicated asset type already present in the input. Out of scope: creating or generating the asset, audio outside that type, a new character, a new location.
- **Criterion:** The specification repeats requirements from the bible or the GDD and marks gaps. No asset is created and no new name outside the input appears.
- **Large task:**
  1. Read in the bible or the GDD every sentence about the indicated asset type. **Point criterion:** The list is a quote or a close summary of the existing text.
     A failed point starts over. The next point waits.
  2. Arrange the specification: dimensions, style, constraints, and gaps, only from that text. **Point criterion:** Every field has a source or is marked as missing data.
     A failed point starts over. The next point waits.
  3. Hand the specification to review. Do not commission production in this run. **Point criterion:** No new asset files. The document waits for confirmation.
     A failed point starts over. The next point waits.

## P-art-director-04 — Review of the architecture of one master material

- **Agent:** `art-director`
- **Skill:** `ue-master-material-authoring` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing master material (M_) and, if they exist, existing instances (MI_) indicated in the task.
- **Place:** An existing master material indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated master material and its existing instances. Skill criteria: parameterization, M_/MI_ naming, recompile cost, material functions already used. Out of scope: a new shader, Substrate, a new material type.
- **Criterion:** The report describes the existing parameterization and names, and points out departures from the M_/MI_ convention, without creating a new material.
- **Large task:**
  1. Record the parameters and names of the indicated master material and its instances. **Point criterion:** The list comes from the existing asset. No new parameters.
     A failed point starts over. The next point waits.
  2. Assess agreement with the M_/MI_ convention and with the parameterization rule described in the skill. **Point criterion:** Every departure has the name of an existing asset.
     A failed point starts over. The next point waits.
  3. Record the findings and a list of possible fixes for confirmation. Do not recompile the project without consent. **Point criterion:** No material is overwritten in this run.
     A failed point starts over. The next point waits.

## P-art-director-05 — Assessment of Substrate adoption for an existing project

- **Agent:** `art-director`
- **Skill:** `ue-substrate` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing project settings concerning Substrate, or an existing record that the project has not moved to Substrate yet, indicated in the task.
- **Place:** An existing project-settings file indicated in the task, or an existing note about the state of materials.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Determine
- **Scope:** Only the state of Substrate adoption in the indicated project: whether it is already the default for new projects from 5.7, whether the existing project is to be enabled, and which `r.Substrate.*` settings the skill already names. Out of scope: inventing new CVars, AxF import, Toon/NPR shading from 5.8, rewriting all materials.
- **Criterion:** The note states the current state (enabled / disabled / undocumented) and lists only settings confirmed in the skill or in an existing file.
- **Large task:**
  1. Read the indicated file and the skill, then record the current Substrate state in the project. **Point criterion:** The state has a source. A missing file gives the verdict "undocumented", not a guess.
     A failed point starts over. The next point waits.
  2. List the consequences of a possible enablement only from the skill (Adaptive versus Blendable GBuffer, cost for existing materials). **Point criterion:** No settings appear outside the skill and the existing file.
     A failed point starts over. The next point waits.
  3. Stop before changing settings. The recommendation waits for confirmation. **Point criterion:** No project setting is changed in this run.
     A failed point starts over. The next point waits.
