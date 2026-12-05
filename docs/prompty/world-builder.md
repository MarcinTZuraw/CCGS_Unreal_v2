---
licence: wlasny_PP
agent: world-builder
zrodlo: wlasny_PP
---

# Prompts for agent `world-builder`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-world-builder-01 — Lore guard for one geography or faction record

- **Agent:** `world-builder`
- **Skill:** `lore-guard` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing file about geography, ecology, a faction, or world rules, indicated in the task, for example an approved canon file in `design/narrative/`, if that is the one indicated.
- **Place:** An existing world-lore file indicated in the task.
- **Context:** A sentence without a source is not lore. The prompt does not add sectors, text, or assets of a game that is not in this repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated file: claims about a place, a faction, history, or world rules. Out of scope: a new map, new factions, adding canon, terrain in the editor.
- **Criterion:** Every claim is with a source or without a source. No new lore sentence is added.
- **Large task:**
  1. List the world claims from the indicated file. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Check the source of each claim according to the skill. **Point criterion:** A missing source is a mark, not a content fix.
     A failed point starts over. The next point waits.
  3. Record the report, without editing the canon. **Point criterion:** The file stays untouched.
     A failed point starts over. The next point waits.

## P-world-builder-02 — Bounds of a terrain niche against the World Partition grid

- **Agent:** `world-builder`
- **Skill:** `ue-landscape-and-foliage` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** The name of an existing map with World Partition and an indicated landscape fragment at the join of two grid cells.
- **Place:** The join of two World Partition cells on the indicated landscape.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Measure
- **Scope:** Only the landscape proxy and the foliage instances on both sides of the join: their assignment to cells, height seams, and gaps in coverage. Out of scope: sculpting, new layers, HLOD, the whole map, and world canon.
- **Criterion:** The table gives, for each side of the join, the proxy, the foliage-instance count, and the height difference on the seam; nothing on the map changes in this run.
- **Large task:**
  1. List the landscape proxies and the cells they belong to on both sides of the join. **Point criterion:** Every entry has a proxy name read from the map.
     A failed point starts over. The next point waits.
  2. Measure the height difference on the seam and count the foliage instances on each side. **Point criterion:** Every number has a source in the map or in an editor record.
     A failed point starts over. The next point waits.
  3. Record the table and the seam list for a decision, without fixes. **Point criterion:** The map stays untouched.
     A failed point starts over. The next point waits.

## P-world-builder-03 — Assessment of the density and filters of one PCG biome graph

- **Agent:** `world-builder`
- **Skill:** `ue-pcg-density-biomes` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing PCG graph or an existing use of the official biome samples (PCGBiomeCore / PCGBiomeSample) indicated in the task.
- **Place:** An existing PCG graph indicated in the task, or an existing density record.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Third-party samples, and samples moved in from outside the official ones, are not used.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated graph: density, filters, official biome samples named in the skill. Out of scope: authoring the whole graph from scratch, third-party PCG, the whole planet, a new biome without a source.
- **Criterion:** The assessment concerns the existing density parameters and filters. No new biome is added. Unofficial samples are rejected, not used.
- **Large task:**
  1. Record the existing density parameters, filters, and any biome samples. **Point criterion:** Names come from the graph. A sample outside the skill is marked as out of scope.
     A failed point starts over. The next point waits.
  2. Assess whether the samples used are the official PCGBiomeCore or PCGBiomeSample. **Point criterion:** An unofficial sample is not fixed; it is only rejected from this run.
     A failed point starts over. The next point waits.
  3. Record the assessment, without generating the world and without editing the graph. **Point criterion:** The graph stays untouched.
     A failed point starts over. The next point waits.

## P-world-builder-04 — Check of the native day cycle on an existing map

- **Agent:** `world-builder`
- **Skill:** `ue-sky-time-of-day` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing map with a sky, or an existing day-cycle record, indicated in the task.
- **Place:** An existing map indicated in the task, or an existing sky record.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated map: Sky Atmosphere, directional sun and moon lights (Atmosphere Sun Light index 0/1), Sky Light Real Time Capture, sun-angle control, the night sky, insofar as they are in the input. Out of scope: a new weather system, all precipitation, inventing CVars outside the skill.
- **Criterion:** The report confirms the presence of the skill elements on the map or marks their absence. Sky settings are not changed in this run.
- **Large task:**
  1. Record the existing sky and light components on the indicated map. **Point criterion:** The list comes from the map or from the record.
     A failed point starts over. The next point waits.
  2. Check them against the skill elements, without adding lights. **Point criterion:** A missing element is a gap, not a new actor.
     A failed point starts over. The next point waits.
  3. Record the report, without editing the map. **Point criterion:** The map stays untouched.
     A failed point starts over. The next point waits.

## P-world-builder-05 — Assessment of whether the indicated terrain can use Mesh Terrain

- **Agent:** `world-builder`
- **Skill:** `ue-mesh-terrain` (live)
- **Licence:** wlasny_PP
- **Engine:** ONLY 5.8.4
- **Input:** An existing terrain record or an existing map, indicated in the task, and confirmation that the pin is 5.8.4.
- **Place:** An existing terrain record indicated in the task, or an existing map.
- **Context:** Mesh Terrain is experimental and belongs to pin 5.8.4. Pin 5.7.4 stays untouched.
- **Rule:** This prompt concerns only a feature from pin 5.8.4 (mark: ONLY 5.8.4). Pin 5.7.4 stays untouched. Lack of consent for a script remains lack of consent.
- **Verb:** Determine
- **Scope:** Only the assessment of whether the indicated existing terrain on pin 5.8.4 can use Mesh Terrain (non-destructive modifiers, priority layers, weight channels, PCG Query/Write nodes, World Partition/OFPA, the MeshPartition plugin) according to the skill. Out of scope: building new terrain, pin 5.7.4, the whole world, inventing nodes outside the skill.
- **Criterion:** The verdict is: possible on 5.8.4 / does not apply, because the pin is 5.7.4 / data missing. No Mesh Terrain is created in this run.
- **Large task:**
  1. Determine the engine pin from the input. If it is not 5.8.4, stop with the verdict "does not apply". **Point criterion:** Pin 5.7.4 does not receive an instruction to enable Mesh Terrain.
     A failed point starts over. The next point waits.
  2. On 5.8.4, collate the existing terrain with the skill requirements (the MeshPartition plugin, World Partition/OFPA if the map uses them). **Point criterion:** No features appear outside the skill.
     A failed point starts over. The next point waits.
  3. Record the verdict, without creating Mesh Terrain and without changing the map. **Point criterion:** The map stays untouched.
     A failed point starts over. The next point waits.
