# Studio structure (AAA view)

Data: `scenario-pipeline.yaml` keys `departments`, `department_notes`, `milestones`, `milestone_rule`,
`criterion_types`, and per stage `milestone`. Existing team data `production/team/departments.json` is the
source this view is aligned to (`aligned_from_departments_json` per department); team.py keeps reading it.

## Authority
The human author approves the scenario, every scenario change and the author sign-offs (concept, gold).
No department, director or approval chain approves on the author's behalf; agents propose and ask.

## Departments
| id | Department | Lead | Members | Approval chain |
|---|---|---|---|---|
| direction | Direction | creative-director | creative-director, technical-director | creative-director > technical-director > producer |
| production | Production | producer | producer, localization-lead | producer > creative-director |
| game_design | Game Design | game-designer | game-designer, systems-designer, economy-designer, level-designer, ux-designer | game-designer > creative-director |
| narrative | Narrative | narrative-director | narrative-director, writer, world-builder | narrative-director > creative-director |
| art | Art | art-director | art-director, technical-artist | art-director > creative-director |
| audio | Audio | audio-director | audio-director, sound-designer | audio-director > creative-director |
| engineering | Engineering | lead-programmer | 17 engineers and UE specialists (see YAML) | lead-programmer > technical-director |
| qa | QA | qa-lead | qa-lead, qa-tester, accessibility-specialist, wugiel | qa-lead > producer |
| release_liveops | Release / LiveOps | release-manager | release-manager, live-ops-designer, community-manager | release-manager > producer |

Every one of the 40 agents is in exactly one department. wugiel keeps its independent reporting line.

## Milestones
| # | Milestone | Stages | Exit (summary) |
|---|---|---|---|
| 1 | concept | author.scenario ... concept.map-systems | whole-scenario gate, concept stages done, direction review, author sign-off |
| 2 | pre_production | systems-design.*, technical-setup.*, pre-production.* | all done, every scene id covered by an epic, review |
| 3 | vertical_slice | production.implement, production.content (start) | slice scope, slice stories done, genre tests pass, review |
| 4 | alpha | polish.perf-profile | all MVP stories done, every scene playable, review |
| 5 | beta | polish.playtest-polish, polish.security-audit | all stories done, no open S1 bug, review |
| 6 | release_candidate | polish.release-checklist | Shipping package, clean packaged launch, no open S1/S2, checklist signed |
| 7 | gold | (none) | gold master record, gold review, author sign-off |

Rule: nobody enters milestone N+1 until every `exit_criteria` item of milestone N is met. Criterion types
(`stage_done`, `scenario_gate`, `exit_review`, `author_signoff`, `file_glob`, `story_status`, `coverage`,
`command`, `glob_none_with`, `milestone_exit`) are defined in `criterion_types`.
