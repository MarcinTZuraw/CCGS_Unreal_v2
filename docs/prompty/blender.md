---
licence: wlasny_PP
---

# Blender prompt pack -> Unreal Engine

Licence: `wlasny_PP`

This is the only prompt pack for an external program attached to CCGS. It covers Blender 5.2 LTS and the path to Unreal Engine 5.7.4 or 5.8.4. Packs for other programs (Maya, Houdini, Substance, ZBrush, Marvelous, and others) the game producer arranges alone, in the same format.

Each prompt has one place, one context, one rule, one verb, a scope, an input, and a measurable criterion. The large task is split into points with their own criterion. A failed point starts over, the next one waits. Each prompt ends with a check in Unreal Engine by the skill that accepts that asset.

## Shared rules (they apply in every prompt)

1. **Program gate.** Before work in Blender: `python tools/toolchain.py require --agent <agent> --category <modeling|animation>`. Code 3 means stop: a gap (`gap add`), a question to the producer, no work. The `animation` category must have Blender assigned; if the producer assigned another program there, the animation prompt does not start and goes to the producer.
2. **Version.** Blender 5.2 LTS (`blender --version` returns 5.2.x). Fact sources: the manual `https://docs.blender.org/manual/en/5.2/`, the API `https://docs.blender.org/api/5.2/`, and the FBX add-on file from the installation (`<Blender 5.2>/5.2/scripts/addons_core/io_scene_fbx/__init__.py`). A fact without a source is NOT SOURCEABLE.
3. **Nothing comes from nothing.** The prompt exports an existing `.blend` file from the task card or from SourceArt/KEEP. It does not model, draw, or animate content the card does not define. A missing source is a gap, not an invented asset.
4. **Explicit parameters.** Export goes through a `bpy` script with every parameter given explicitly and with a restriction (`use_selection=True` or `collection="<name>"`). Operator defaults are not project policy.
5. **Export receipt.** The script in Blender prints one line: `CCGS_BLENDER_EXPORT blender=<5.2.x> blend=<file.blend> op=<fbx|gltf|abc|image> out=<file> objects=<n> unit_scale=<scale_length> sha256=<output-file hash>`. The line goes into the report together with the full list of operator parameters.
6. **Import in UE is not part of the Blender prompt.** Import is done by the skill on the UE side (`ue-import-interchange` and the target skill): a separate terminal process, a file lock, and the question "May I write this to [path]?". The Blender prompt ends with a file and a receipt, and the check in UE is a separate point with evidence from that skill.
7. **Engine versions.** The 5.7.4 and 5.8.4 differences given in the prompts come from the headers of the installed engines. A step described as "only 5.8.4" is not recommended on 5.7.4.

## Shared facts on the UE side (checked in both engine trees)

| Topic | 5.7.4 | 5.8.4 | Source |
|---|---|---|---|
| FBX axis and unit conversion | `bConvertScene=true`, `bConvertSceneUnit=true`, `bForceFrontXAxis=false` | the same; adds `bConsiderClusterBeforePoseForMeshBindPose=false` | `Engine/Plugins/Interchange/Runtime/Source/Import/Public/Fbx/InterchangeFbxTranslator.h` |
| Collision by name | `UBX_`, `UCX_`/`MCDCX_`, `USP_`, `UCP_` + mesh name, optionally `_NN`; `bImportCollisionAccordingToMeshName=true`, `bOneConvexHullPerUCX=true` | the same | `Pipelines/Private/InterchangeGenericStaticMeshPipeline.cpp`, `Pipelines/Public/InterchangeGenericMeshPipeline.h` |
| LOD by name | node `LOD<digit>_...` (case sensitive, character 5 is `_`), siblings under a common parent, the parent has at least 2 children | the same | `Pipelines/Private/InterchangePipelineMeshesUtilities.cpp` (`FindNamedLodGroup`) |
| Sockets | static mesh: `SOCKET_<MeshName>_xx`; skeletal mesh: a leaf under the skeleton root with the prefix `SOCKET_`; `bImportSockets=true` | the same | `Pipelines/Public/InterchangeGenericAssetsPipelineSharedSettings.h` |
| Mesh combine | `bCombineStaticMeshes=false` | `CombineStaticMeshesBehavior` (`All`, `VisibleOnly`, `DoNotCombine`, default `DoNotCombine`), `CombineSkeletalMeshesBehavior` (`BySkeleton`, `BySkeletonVisibleOnly`, `DoNotCombine`, default `BySkeleton`) | `Pipelines/Public/InterchangeGenericMeshPipeline.h` |
| Bone and object names | characters in `INVALID_OBJECTNAME_CHARACTERS` (including `.` and space) become `_`; in a bone, a space becomes `-`, `+` becomes `_` | the same | `Engine/Source/Runtime/Interchange/Core/Private/InterchangeHelper.cpp` (`SanitizeName`), `Core/Public/UObject/NameTypes.h` |
| Animation frame alignment | `bSnapToClosestFrameBoundary=false` | `FrameAlignment` (`None`, `SnapToFloor`, `SnapToClosest`, `SnapToCeiling`, default `None`) | `Pipelines/Public/InterchangeGenericAnimationPipeline.h` |
| IK Rig auto-characterize template "Blender Rigify" | absent | present (root `metarig`, pelvis `spine`, chains `spine_001`..`spine_003`, `thigh_L`..`foot_L`, `upper_arm_L`..`hand_L`, and fingers) | `Engine/Plugins/Animation/IKRig/Source/IKRigEditor/Private/RigEditor/IKRigAutoCharacterizer.cpp` |

Default values of the FBX exporter in Blender 5.2, which the prompts override explicitly: `axis_forward='-Z'`, `axis_up='Y'`, `global_scale=1.0`, `apply_unit_scale=True`, `apply_scale_options='FBX_SCALE_NONE'`, `use_mesh_modifiers=True` (blocks shape-key export), `mesh_smooth_type='OFF'` (normals only), `add_leaf_bones=True`, `use_armature_deform_only=False`, `bake_anim_use_all_bones=True` (description: "needed with some target applications, like UE4"), `bake_anim_use_nla_strips=True`, `bake_anim_use_all_actions=True`, `bake_anim_simplify_factor=1.0`, `bake_space_transform=False` (description: "known to be broken with armatures/animations").

The shared call is `bpy.ops.export_scene.fbx(filepath=..., use_selection=True, **profile)`. The profile is that table. The export point states only the keys that differ from it, and the result `{'FINISHED'}`.

## blender-01

- **Skill:** `ue-import-interchange`
- **Agent:** `technical-artist`
- **Verb:** Export
- **Title:** Static mesh with collision, LODs, and sockets
- **Place:** an existing `.blend` file indicated in the task card; the result in `SourceArt/<category>/<name>.fbx`
- **Context:** Interchange recognizes collision, LOD levels, and sockets only by node names. By default it converts FBX axes and units to the UE coordinate system.
- **Rule:** The gate `--category modeling` returns 0. Every helper name follows from the shared-facts table, not from memory.
- **Scope:** One static mesh with optional collision (`UBX_`, `UCX_`, `USP_`, `UCP_`), optional levels `LOD0_`..`LODn_`, and `SOCKET_` sockets. Out of scope are Substrate materials, Nanite in the project settings, and the import itself.
- **Input:** the `.blend` file, the task card with the asset name, the LOD and socket list, `project.yaml` (`engine.version`).
- **Success criterion:** An FBX file and the line `CCGS_BLENDER_EXPORT`. Every collision, LOD, and socket object has a name that matches the table. After import with the skill `ue-import-interchange`, the collision-primitive count, the LOD count, and the socket count in the asset match the list from the card, and the bounding-box dimensions match the Blender dimensions converted to centimeters (tolerance from the card).

### Points

1. Record the objects to export: the render mesh, collision objects, LOD levels, sockets (Empty objects). Criterion: every name matches the pattern from the table; `UCX_Skrzynia_01` matches the mesh `Skrzynia`, and `LOD1_Skrzynia` has the sibling `LOD0_Skrzynia` under the same parent.
2. Record `scene.unit_settings.system` and `scale_length` in the report. Criterion: the values are in the receipt as `unit_scale`.
3. Run the shared FBX call. Differences from the table: `object_types={'MESH','EMPTY'}`, `use_space_transform=True`, `bake_anim=False`, `use_triangles=False`, `use_tspace=False`, `path_mode='AUTO'`, `embed_textures=False`. Criterion: the command and the result `{'FINISHED'}` are in the report.
4. Compute the SHA-256 of the file and print `CCGS_BLENDER_EXPORT`. Criterion: the line has every field.
5. Pass the file to the skill `ue-import-interchange` with the recorded pipeline-stack name. On 5.8.4 record `CombineStaticMeshesBehavior`, on 5.7.4 `bCombineStaticMeshes`. Criterion: the UE import receipt gives the stack, the importer path (Interchange or legacy), and the FBX flag values. If UE warns about smoothing, repeat point 3 with `mesh_smooth_type='FACE'` and record the reason.

## blender-02

- **Skill:** `ue-skeleton-reimport-compat`
- **Agent:** `technical-artist`
- **Verb:** Prepare
- **Title:** Skeletal mesh and skeleton for import
- **Place:** an existing `.blend` file with an armature and a skinned mesh; the result in `SourceArt/Characters/<name>.fbx`
- **Context:** The skeleton in UE is shared by animations, IK Rig, and Control Rig. A bone-tree change after the first import breaks compatibility (a Skeleton conflict is FAIL in `ue-import-interchange`).
- **Rule:** The gate `--category modeling` returns 0. The bone tree is frozen after the first successful import; every change goes through `ue-skeleton-reimport-compat`.
- **Scope:** One armature and its skinned meshes, without animation. Out of scope are clips (blender-04), IK Rig (blender-03), and cloth (blender-10).
- **Input:** the `.blend` file, the task card with the skeleton name and the deform-bone list, and an existing `USkeleton` in the project if there is one.
- **Success criterion:** An FBX with one armature, without end bones added by the exporter and without control bones. After import, the line `CCGS_SKELETON_COMPAT ... result=PASS`. On reimport `bone_tree_changed=0`, unless the card approves a change.

### Points

1. List the deform bones (`bone.use_deform`) and their parents. Criterion: the list has one root and goes into the report as a bone -> parent table.
2. Check the bone names: a dot and a space will be replaced by UE (`.` -> `_`, space -> `-`). Criterion: the report lists the names after the replacement; two bones must not yield the same name.
3. Check shape keys: with `use_mesh_modifiers=True` the exporter will not write them. Criterion: a mesh with shape keys has its modifiers applied earlier on a copy of the file, or the export goes with `use_mesh_modifiers=False`, and the report states the choice.
4. Run the shared FBX call. Differences from the table: `object_types={'ARMATURE','MESH'}`, `add_leaf_bones=False`, `use_armature_deform_only=True`, `primary_bone_axis='Y'`, `secondary_bone_axis='X'`, `armature_nodetype='NULL'`, `bake_anim=False`. Criterion: `{'FINISHED'}` and the line `CCGS_BLENDER_EXPORT`.
5. After import in UE, read the bone at index 0 and the bone count. Criterion: the bone count equals the list from point 1 plus the armature node, if UE kept it; the result is recorded, not assumed.
6. Pass the skeleton to the skill `ue-skeleton-reimport-compat`. Criterion: the line `CCGS_SKELETON_COMPAT` with `result=PASS`.

## blender-03

- **Skill:** `ue-ik-rig-setup`
- **Agent:** `technical-artist`
- **Verb:** Match
- **Title:** Bone names for IK Rig and retargeting
- **Place:** an existing `.blend` file with an armature (a Rigify metarig or a custom skeleton)
- **Context:** On 5.8.4 `ApplyAutoGeneratedRetargetDefinition` recognizes the template "Blender Rigify" by the metarig bone names. On 5.7.4 that template does not exist and chains are added manually (`AddRetargetChain`).
- **Rule:** The gate `--category modeling` returns 0. Bone names are not changed after the first import without `ue-skeleton-reimport-compat`.
- **Scope:** A chain table (name, start bone, end bone, IK target) for one skeleton, derived from the names in Blender after the UE character substitution. Out of scope are creating the IK Rig asset (`ue-ik-rig-setup` does that) and the retargeter.
- **Input:** the `.blend` file, the blender-02 result, `project.yaml` (`engine.version`).
- **Success criterion:** A chain table in which every bone exists in the exported skeleton. On 5.8.4 the result of `ApplyAutoGeneratedRetargetDefinition` (true or false) is recorded; false means a manual table. The line `CCGS_IK_RIG_SETUP ... result=PASS` from `ue-ik-rig-setup`.

### Points

1. List the bone names after character substitution (`spine.001` -> `spine_001`, `thigh.L` -> `thigh_L`). Criterion: the list is in the report.
2. On 5.8.4 compare the list with the template "Blender Rigify" from `IKRigAutoCharacterizer.cpp` (root `metarig`, pelvis `spine`). Criterion: the report gives the bones missing from the template; a Rigify metarig with `DEF-`, `ORG-`, or `MCH-` bones is not treated as matching without the comparison.
3. On 5.7.4 or when the result is false, arrange the chain table manually. Criterion: every chain from the card has a start bone, an end bone, and an IK target; a missing one is FAIL, not a later fix in the retargeter.
4. Pass the table to the skill `ue-ik-rig-setup`. Criterion: the line `CCGS_IK_RIG_SETUP` names the same chains.

## blender-04

- **Skill:** `ue-motion-import-anim`
- **Agent:** `technical-artist`
- **Verb:** Export
- **Title:** Animation clips for the skeleton from the project
- **Place:** an existing `.blend` file with actions for the armature from blender-02; the result in `SourceArt/Animations/<skeleton>/<clip>.fbx`
- **Context:** The FBX exporter writes each action or NLA strip as a separate AnimStack. Interchange imports frames according to `AnimationRange` (default `Timeline`). 5.8.4 has `FrameAlignment`, 5.7.4 has `bSnapToClosestFrameBoundary`.
- **Rule:** The gate `--category animation` returns 0 and Blender is assigned in that category. The clip skeleton is the same skeleton that passed blender-02.
- **Scope:** Clips of one armature: frame range, FPS, keys of all bones, no mesh. Out of scope are root motion (blender-05) and multi-actor scenes (blender-06).
- **Input:** the `.blend` file, the action list from the card, `scene.render.fps` and `fps_base`, the `USkeleton` from the project.
- **Success criterion:** One FBX file per clip (or one file with an AnimStack list that matches the card). The line `CCGS_MOTION IMPORT pin=... seq=... licence=... frames=...` from `ue-motion-import-anim` for each clip, and `frames` matches the range from Blender.

### Points

1. Record the actions, the frame range, and the scene FPS. Criterion: every action has a start, an end, and an FPS in the report.
2. Run the shared FBX call, one active action per file. Differences from the table: `object_types={'ARMATURE'}`, `add_leaf_bones=False`, `use_armature_deform_only=True`, `bake_anim=True`, `bake_anim_use_nla_strips=False`, `bake_anim_use_all_actions=False`, `bake_anim_force_startend_keying=True`, `bake_anim_step=1.0`, `bake_anim_simplify_factor=0.0`. Criterion: `{'FINISHED'}` and the line `CCGS_BLENDER_EXPORT` per file.
3. Record the frame-import settings: on 5.8.4 `FrameAlignment`, on 5.7.4 `bSnapToClosestFrameBoundary`, and `AnimationRange`. Criterion: the values are in the UE import receipt.
4. Import the clip with the skill `ue-motion-import-anim` onto the existing `USkeleton`. Criterion: the line `CCGS_MOTION IMPORT` with a frame count that matches point 1; a new skeleton created by the import is FAIL.

## blender-05

- **Skill:** `ue-motion-warping`
- **Agent:** `technical-artist`
- **Verb:** Verify
- **Title:** Root motion for Motion Warping and Pose Search
- **Place:** the clips from blender-04 that the card marks as root motion
- **Context:** Motion Warping and the Pose Search database read the root-bone motion from the sequence. Motion recorded on the armature object instead of on the root bone is not bone motion.
- **Rule:** The gate `--category animation` returns 0. Root motion is on the root bone of the skeleton from blender-02, not on the armature object.
- **Scope:** A check and an export of root-motion clips and of the warp windows (frame ranges) written on the card. Out of scope are warp notifies in UE (`ue-motion-warping` does them) and the database schema (`ue-motion-pose-search-db`).
- **Input:** the `.blend` file, the clip list with warp windows, the blender-04 result.
- **Success criterion:** The report shows that the armature object has no location keys in those clips, and the root bone does. In UE the line `CCGS_MOTION MWARP ... applied=1` from `ue-motion-warping`, and for a motion database the line `CCGS_MOTION POSEDB ... index=1` from `ue-motion-pose-search-db`.

### Points

1. Check the action curves: the `location` channels of the armature object and the channels `pose.bones["<root>"].location`. Criterion: the object has no location keys, the root has keys; otherwise the clip returns to the author.
2. Export the clip as in blender-04, point 2. Criterion: the line `CCGS_BLENDER_EXPORT`.
3. After import, enable root motion on the sequence according to `ue-motion-warping` and add the windows from the card. Criterion: the line `CCGS_MOTION MWARP` with `applied=1`.
4. For motion-database clips, pass them to the skill `ue-motion-pose-search-db`. Criterion: the line `CCGS_MOTION POSEDB` with `index=1`.

## blender-06

- **Skill:** `ue-motion-contextual-anim`
- **Agent:** `technical-artist`
- **Verb:** Synchronize
- **Title:** Pair clips and multi-actor scenes
- **Place:** one `.blend` file with all scene actors (for example an attacker and a victim)
- **Context:** A Contextual Animation scene (`UContextualAnimSceneAsset`) joins roles, and each role has its own sequence. Role alignment comes from the actor positions relative to a shared scene point.
- **Rule:** The gate `--category animation` returns 0. All scene roles have the same frame range, the same FPS, and the same reference point in Blender.
- **Scope:** An export of one clip per role from one Blender scene. Out of scope are the scene asset in UE, the selection criteria, and replication (`ue-motion-contextual-anim` does those).
- **Input:** the `.blend` file, the card with the role list, the scene reference point, and the frame range.
- **Success criterion:** One FBX per role, each with the same frame range and FPS, with the receipt `CCGS_BLENDER_EXPORT`. In UE the line `CCGS_MOTION CAS ... joined=1` from `ue-motion-contextual-anim` for each role.

### Points

1. Record the roles, the armatures, and their position relative to the reference point on the first frame. Criterion: a table role -> armature -> offset and rotation.
2. Export each role as in blender-04, point 2, without moving the armatures between exports. Criterion: every receipt has the same frame range and FPS.
3. Pass the clips and the table to the skill `ue-motion-contextual-anim`. Criterion: the line `CCGS_MOTION CAS` for each role; a role mismatch visible in the scene preview is FAIL of that point.

## blender-07

- **Skill:** `ue-chaos-destruction`
- **Agent:** `technical-artist`
- **Verb:** Prepare
- **Title:** Source mesh for a Geometry Collection
- **Place:** an existing `.blend` file with an object to be destroyed
- **Context:** Fracture is done in UE on a Geometry Collection created from a static mesh. Blender supplies only the source mesh.
- **Rule:** The gate `--category modeling` returns 0. Blender does not cut the object into pieces for Chaos; the split is done by UE.
- **Scope:** One static mesh, without named collision, without LODs, with the materials from the card. Out of scope are fracture patterns, damage thresholds, and Chaos events.
- **Input:** the `.blend` file, a destruction card (materials, dimensions, the `bodies` budget).
- **Success criterion:** The mesh is closed (the non-manifold edge count in the report = 0) and passes blender-01 without `UCX_`/`LOD`/`SOCKET_` objects. In UE the line `CCGS_CHAOS pin=... bodies=... time_ms=...` from `ue-chaos-destruction` stays within the card thresholds.

### Points

1. Count the non-manifold edges in edit mode (`bpy.ops.mesh.select_non_manifold`). Criterion: the count is 0, or a list of places for the mesh author to fix.
2. Export the mesh as in blender-01, point 3, without helper objects. Criterion: the line `CCGS_BLENDER_EXPORT` with `objects=1`.
3. Pass the mesh to the skill `ue-chaos-destruction`. Criterion: the line `CCGS_CHAOS` stays within the card thresholds.

## blender-08

- **Skill:** `ue-world-landmass`
- **Agent:** `technical-artist`
- **Verb:** Save
- **Title:** Height texture for a Landscape Texture Patch
- **Place:** an existing terrain height from the `.blend` file on the card, saved as an image
- **Context:** `ULandscapeTexturePatch` reads height from a texture according to `HeightEncoding`: `ZeroToOne` (with `ZeroInEncoding` and `WorldSpaceEncodingScale`), `WorldUnits` (default), or `NativePackedHeight`. Patch logic runs in the editor (`WITH_EDITOR`).
- **Rule:** The gate `--category modeling` returns 0. The height encoding is recorded on the card before export; an image without a described encoding does not go to UE.
- **Scope:** One height image (16-bit PNG or OpenEXR) with the resolution and the height range from the card. The producer chooses how the height is baked in Blender; this prompt guards the format and the encoding. Out of scope are Landmass brushes and weight layers.
- **Input:** the `.blend` file, a terrain card (resolution, minimum and maximum height in meters, encoding).
- **Success criterion:** An image saved with `image_settings.color_depth='16'` (PNG) or as OpenEXR, receipt `CCGS_BLENDER_EXPORT op=image`. In UE the patch has the encoding and the settings from the card, and the line `CCGS_WORLD LANDMASS ... patches=<n>` from `ue-world-landmass` counts that patch.

### Points

1. Record the encoding on the card: for `ZeroToOne` the value `ZeroInEncoding` and `WorldSpaceEncodingScale` (in UE centimeters). Criterion: both fields have numbers.
2. Save the image with the format settings from the criterion. Criterion: the bit depth is in the receipt.
3. Set the patch in UE through `ue-world-landmass` (`SetHeightEncodingMode`, `SetHeightEncodingSettings`). Criterion: the line `CCGS_WORLD LANDMASS`; the height difference at two control points from the card stays within the tolerance.

## blender-09

- **Skill:** `ue-chaos-hair`
- **Agent:** `technical-artist`
- **Verb:** Export
- **Title:** Hair and fur as Alembic for a groom
- **Place:** an existing `.blend` file with a hair Curves object on the character mesh
- **Context:** The Blender 5.2 manual (the Alembic page) says that hair exports as animated curves of zero thickness. The UE translator (`AlembicHairImporter`) reads `ICurves` curves, multiplies the thickness from the `widths` parameter by Scale, and the default `FGroomConversionSettings` is Rotation (0,0,0) and Scale (1,1,1). The groom asset has a `HairWidth` override (in centimeters) in `FHairGeometrySettings`.
- **Rule:** The gate `--category modeling` returns 0. `AlembicHairImporter` is not on the `engine_plugins` list; without an owner decision the groom import does not start.
- **Scope:** One `.abc` file of one character's hair curves, in the rest pose of the mesh the groom will be pinned to. Out of scope are the groom binding (`UGroomBindingAsset`), simulation, and hair cards.
- **Input:** the `.blend` file, a character card (hair groups, the target thickness in cm), the owner's decision on `AlembicHairImporter`.
- **Success criterion:** An `.abc` file with the receipt `CCGS_BLENDER_EXPORT op=abc`. In UE the groom asset has a curve count that matches Blender, the `HairWidth` thickness from the card is set, and `FGroomConversionSettings` is recorded. No plugin decision gives NOT ASSESSED, not a workaround.

### Points

1. Check the owner's decision on `AlembicHairImporter` (`python tools/ask.py find AlembicHairImporter`). Criterion: the decision is recorded; its absence ends the prompt as a gap.
2. Record the curve count per group and the mesh pose. Criterion: the numbers are in the report.
3. Export Alembic with the curves object selected (Selection Only), without flattening the hierarchy, with a one-frame range for a static groom. Criterion: the export settings and the line `CCGS_BLENDER_EXPORT`.
4. After import, record the conversion Rotation and Scale and set `HairWidth` from the card. Criterion: the groom sits on the mesh without offset or rotation; the values are in the import receipt.

## blender-10

- **Skill:** `ue-chaos-cloth`
- **Agent:** `technical-artist`
- **Verb:** Split
- **Title:** Skeletal mesh with a section for cloth
- **Place:** an existing `.blend` file of a character with clothing
- **Context:** On 5.7.4 cloth goes as skeletal-mesh clothing data (render sections) or through the panel Cloth Editor (Beta). On 5.8.4 the panel Cloth Editor is production. Simulation-weight painting happens in UE.
- **Rule:** The gate `--category modeling` returns 0. The simulated part has its own material slot, and therefore a separate render section after import.
- **Scope:** Split the simulated part onto its own material slot and export as in blender-02. Out of scope are cloth weights, constraints, and CLO/Marvelous panels.
- **Input:** the `.blend` file, a clothing card (which parts are simulated, the reference bone), the blender-02 result.
- **Success criterion:** Each simulated part has its own material slot and is skinned to the skeleton. In UE the mesh has a section for each part from the card, and `ue-chaos-cloth` assigns cloth data to it on the active version.

### Points

1. Record the material slots and assign the simulated parts to separate slots. Criterion: a table slot -> part -> simulated yes/no.
2. Export as in blender-02, point 4. Criterion: the line `CCGS_BLENDER_EXPORT`.
3. Pass the mesh to the skill `ue-chaos-cloth`. Criterion: the section count in UE equals the slot count from point 1.

## blender-11

- **Skill:** `ue-chaos-vehicles`
- **Agent:** `technical-artist`
- **Verb:** Name
- **Title:** Vehicle skeleton with wheel bones
- **Place:** an existing `.blend` file of a vehicle
- **Context:** `FChaosWheelSetup.BoneName` points at the mesh bone where the wheel is created (`ChaosWheeledVehicleMovementComponent.h`). The plugin `ChaosVehiclesPlugin` is Experimental and disabled by default.
- **Rule:** The gate `--category modeling` returns 0. Each wheel has its own bone; the bone names are on the card before export.
- **Scope:** A body armature with wheel bones and a skinned mesh, exported as in blender-02. Out of scope are engine, suspension, and control parameters.
- **Input:** the `.blend` file, a vehicle card (wheel count, wheel-bone names).
- **Success criterion:** Each wheel bone from the card exists in the skeleton after import under the name after character substitution. In UE `ue-chaos-vehicles` uses those names in `WheelSetups`, and the line `CCGS_CHAOS` stays within the card thresholds.

### Points

1. Record the wheel bones and their parent. Criterion: the wheel-bone count equals the wheel count from the card.
2. Export as in blender-02, point 4. Criterion: the line `CCGS_BLENDER_EXPORT`.
3. Pass the bone names to the skill `ue-chaos-vehicles`. Criterion: each `BoneName` in `WheelSetups` exists in the skeleton.

## Sources

- Blender 5.2 LTS: `<Blender 5.2>/5.2/scripts/addons_core/io_scene_fbx/__init__.py` (parameters and default values of `ExportFBX`); https://docs.blender.org/manual/en/5.2/files/import_export/alembic.html; https://docs.blender.org/api/5.2/bpy.ops.export_scene.html; https://docs.blender.org/api/5.2/bpy.types.ImageFormatSettings.html.
- Unreal Engine 5.7.4 and 5.8.4 (installed trees): the files named in the shared-facts table; `Engine/Plugins/Editor/LandscapePatch/Source/LandscapePatch/Public/LandscapeTexturePatch.h`; `Engine/Plugins/Importers/AlembicHairImporter/Source/AlembicHairTranslator/Private/AlembicHairTranslator.cpp`; `Engine/Plugins/Runtime/HairStrands/Source/HairStrandsCore/Public/GroomAssetRendering.h` and `GroomSettings.h`; `Engine/Plugins/Experimental/ChaosVehiclesPlugin/Source/ChaosVehicles/Public/ChaosWheeledVehicleMovementComponent.h`.
- CCGS skills on the UE side: `ue-import-interchange`, `ue-skeleton-reimport-compat`, `ue-ik-rig-setup`, `ue-motion-import-anim`, `ue-motion-warping`, `ue-motion-pose-search-db`, `ue-motion-contextual-anim`, `ue-chaos-destruction`, `ue-world-landmass`, `ue-chaos-hair`, `ue-chaos-cloth`, `ue-chaos-vehicles`.
