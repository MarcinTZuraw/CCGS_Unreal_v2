---
name: ue-cpp-conventions
description: "Unreal Engine 5.8 C++ conventions for this studio: naming (A/U/F/E/I), modules, Include-What-You-Use, TObjectPtr, and Blueprint exposure hygiene. Use when writing or reviewing UE C++."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [lead-programmer, unreal-specialist, gameplay-programmer]
source: CCGS_Unreal_v2
license: MIT
engine-pin: "Unreal Engine 5.8"
---

> **Właściciele / owners:** lead-programmer, unreal-specialist, gameplay-programmer
> Pin: **UE 5.8**. Pełny gameplay framework → `ue5-cpp-programmer`.

# UE C++ conventions (studio)

## Naming

| Prefix | Use |
|---|---|
| `A` | Actors |
| `U` | UObjects (components, data assets, subsystems) |
| `F` | structs / non-UObject types |
| `E` | enums |
| `I` | interfaces |
| `b` | bool members (`bIsAlive`) |

Files: `Something.h` / `Something.cpp` matching the primary type. Modules: game module + optional `*Editor` / `*Tests`.

## Musts

- Prefer `TObjectPtr<U…>` for UObject pointers in UPROPERTY; raw `UObject*` only with a documented lifetime.
- No gameplay in constructors beyond default subobject creation; use `BeginPlay` / init functions.
- Expose to BP only what designers need (`BlueprintReadOnly` by default; `BlueprintCallable` sparingly).
- Keep `*.Build.cs` minimal; no engine-module bloat.
- Automation tests for pure logic live under a tests module; run via command-line when possible.

## Includes

- IWYU: include what you use; forward-declare in headers when enough.
- Never `#include` a monolithic `Engine.h` in new code.

## Related

- Boundary BP/C++ → `ue-bp-cpp-boundary`
- Input → `ue-enhanced-input`
- Packaging → `ue-build-package`
