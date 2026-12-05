---
licence: wlasny_PP
agent: level-designer
zrodlo: wlasny_PP
---

# Prompts for agent `level-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-level-designer-01 — Check of the World Partition configuration on one map

- **Agent:** `level-designer`
- **Skill:** `ue-world-partition` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing map with World Partition, indicated in the task, and an existing record of the grid, data layers, or HLOD, if one exists.
- **Place:** An existing map indicated in the task, or an existing World Partition configuration record.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated map: grid and streaming, spatially loaded flags, Data Layers, HLOD, One File Per Actor, insofar as they are in the input. Out of scope: a new map, the whole world, PCG, inventing settings outside the skill and the file.
- **Criterion:** The report confirms the existing settings or points out a missing record. The map is not rebuilt without consent for a script and confirmation.
- **Large task:**
  1. Record from the input the existing World Partition settings of the indicated map. **Point criterion:** Names come from the map or from the record. A missing setting is explicit.
     A failed point starts over. The next point waits.
  2. Check them against the skill scope (grid, Data Layers, HLOD, OFPA). **Point criterion:** Every departure points to an existing place. No invented flags.
     A failed point starts over. The next point waits.
  3. Record the verdict. Do not run builders or commandlets without consent. **Point criterion:** The map stays untouched.
     A failed point starts over. The next point waits.

## P-level-designer-02 — Review of terrain and foliage on one map niche

- **Agent:** `level-designer`
- **Skill:** `ue-landscape-and-foliage` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing landscape, or an indicated map niche with terrain and, if it exists, existing foliage.
- **Place:** An existing terrain niche on an existing map, indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Review
- **Scope:** Only the indicated niche: the existing landscape, edit layers, Nanite landscape if it is used, foliage from Foliage mode (static mesh or actor). Out of scope: a new heightmap, the whole map, Mesh Terrain from 5.8, PCG.
- **Criterion:** The note describes what is already on the niche and marks gaps. The terrain is not sculpted or covered again in this run.
- **Large task:**
  1. Record the existing terrain layers and foliage types on the indicated niche. **Point criterion:** The list comes from the map or from the record.
     A failed point starts over. The next point waits.
  2. Review whether Nanite landscape and the foliage type are documented according to the skill. **Point criterion:** No modes appear outside the skill and the input.
     A failed point starts over. The next point waits.
  3. Record the findings for confirmation, without editing the terrain. **Point criterion:** The landscape stays untouched.
     A failed point starts over. The next point waits.

## P-level-designer-03 — Assessment of the pacing and gates of one existing route

- **Agent:** `level-designer`
- **Skill:** `disc-level-design` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing plan of one route, one level, or one ability gate, indicated in the task. If movement metrics from existing control exist, include them.
- **Place:** An existing level plan or route indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated route: pacing, key or ability gates, soft-lock risk. Out of scope: building a new map, a whole metroidvania, art, World Partition.
- **Criterion:** The assessment rests on the existing plan and, if they exist, existing movement metrics. No new geometry is added. The skill is engine-independent; the pins remain 5.7.4 and 5.8.4.
- **Large task:**
  1. Record from the plan the existing gates, goals, and route segments. **Point criterion:** The list comes from the plan.
     A failed point starts over. The next point waits.
  2. Assess soft-lock risk and pacing only on this route. **Point criterion:** Every charge points to a place on the plan. Missing metrics are explicit, not replaced by a guess.
     A failed point starts over. The next point waits.
  3. Record the assessment, without changing the level layout. **Point criterion:** The plan stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-level-designer-04 — Check of one PCG graph on the indicated map

- **Agent:** `level-designer`
- **Skill:** `ue-pcg-graph-authoring` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing PCG graph or subgraph indicated in the task and, if it exists, an existing PCG component on the map.
- **Place:** An existing PCG graph indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only the indicated graph: nodes, pins, graph parameters, the standalone flag, Blueprint elements already present. Out of scope: the status of the whole PCG framework, a biome sample, world partitioning, new nodes outside the graph.
- **Criterion:** The report describes the existing graph structure and marks loose pins or a missing parameter. The graph is not rewritten.
- **Large task:**
  1. Record the nodes, pins, and parameters of the indicated graph. **Point criterion:** The list comes from the graph. No invented nodes.
     A failed point starts over. The next point waits.
  2. Verify whether the connections and parameters are complete according to the skill. **Point criterion:** Every gap points to an existing node or pin.
     A failed point starts over. The next point waits.
  3. Record the result, without generating the world and without editing the graph without confirmation. **Point criterion:** The graph and the map stay untouched.
     A failed point starts over. The next point waits.

## P-level-designer-05 — Inventory of Smart Objects on one niche

- **Agent:** `level-designer`
- **Skill:** `ue-smart-objects` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing map niche and existing Smart Object definitions or components, if they are already placed.
- **Place:** An existing map niche indicated in the task, or an existing Smart Object definition asset.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated niche: definitions, slots and tags, the Smart Object component, persistent collections, if they are in the input. Out of scope: new definitions, AI beyond the inventory, the whole map, inventing APIs outside `USmartObjectSubsystem` and the skill concepts.
- **Criterion:** The inventory lists the existing objects and slots on the niche. Nothing is placed in this run.
- **Large task:**
  1. Record the existing Smart Object definitions and instances on the indicated niche. **Point criterion:** The list comes from the map or from the definition asset.
     A failed point starts over. The next point waits.
  2. Mark missing slots, tags, or definitions against the skill, without adding objects. **Point criterion:** A gap is a question, not a new object.
     A failed point starts over. The next point waits.
  3. Record the inventory for review. **Point criterion:** The niche stays untouched.
     A failed point starts over. The next point waits.
