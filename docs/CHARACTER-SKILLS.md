# Character Skills

Checked on 15 November 2026. The Character Skills package is not installed.

Manual 1.0, author ZzGERTzZ, marks the product as an Unreal Engine 4 asset and gives the marketplace page [character-interaction](https://www.unrealengine.com/marketplace/character-interaction). The project pin stays Unreal Engine 5.8. Gap: [production/gaps/GAP-006-character-skills.md](../production/gaps/GAP-006-character-skills.md).

## What stays

The ability constructor and one engine rule stay. The UE4 package does not bring them in: the adaptation is for the 5.8 line (UE 5.8.4), and the constructor's place is the skill tree. The pattern owner is `gameplay-programmer`.

The constructor builds a named ability from successive steps. There is a delay between steps. One ability can call the constructor many times. Each step carries its own target and its own effect.

- An ability has a name. In the tree it can be turned on or off.
- A definition can come from outside the component base, as a struct. The tree holds its own entries.
- A step target is the character that called the ability, a target under the crosshair, or an area. The area is a box or a sphere. A step can skip the caller.
- A step can turn the character toward the target, with a search radius, a tag, and a turn time.
- A step effect is a call of a named function on the target through an interface, damage with a type and a range, a particle, a sound, an impulse, or an extra function in the effect class.
- The effect class gets four events: start, result after the delay, end, and constructor start.
- Duration, interrupt delay, result delay, and whether a restart is allowed are ability fields. Animation is a name. Full body, right hand, left hand, and blend space are switches. Clips from the package do not enter these fields.

Water for the Character Movement component is a Physics Volume with Water Volume enabled. The manual uses only this rule when it describes swimming.

Mana-cost and stamina fields are in the constructor. Scales wait for a separate decision. The `GameplayAbilities` plugin is on the allow list (`engine_plugins`); mana and stamina scales wait for the game project's document. Record: [GAS-POLECENIA.md](GAS-POLECENIA.md).

## What is left out

The rest of the manual does not enter the kit and is not game mechanics.

- Migration of the whole content, replacement of the `UE4_Mannequin_Skeleton` skeleton, retarget of `AnimBP_CS`, and adding the `BP_CharacterSkills` component to the pawn.
- Animation clips, character models, sounds, enemies, and effects from the package. Sound stays with `audio-director`.
- Ready-made abilities: sprint, swimming, flying, super jump, double jump, dodge, teleport, magic, telekinesis.
- The syringe example, a monster, a turret, and separate health components per damage type.
- The `BI_Telekinesis` interface and the example keys from the manual.

This does not change the pin.
