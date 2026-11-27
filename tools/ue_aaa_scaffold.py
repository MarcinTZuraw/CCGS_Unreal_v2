#!/usr/bin/env python3
"""ue_aaa_scaffold.py - technical scaffold of a Game Feature plugin per catalogue entry, stdlib only.

Used by tools/ue_aaa_template.py (render) for every genre of the genre catalogue that has no hand-written plugin in
tools/templates/ue_aaa, and for every modifier (open world, online multiplayer, co-op, ...). Output uses the template
tokens (__N__ project/module, __NU__ API macro); render() replaces them.

Genre scaffold Genre<PascalId>: .uplugin, README (genre_id: <id>), module, feature component (input actions of the
acceptance entry with keyboard/mouse + gamepad keys, HUD keys of its hud values), a pawn on the core character, tests
Genre.<id>.Smoke and Genre.<id>.Input. Modifier scaffold Mod<PascalId>: .uplugin, README (modifier_id: <id>), module,
modifier component added to the core player controller next to any genre, tests Mod.<id>.Smoke and Mod.<id>.Combine.
Only technical scaffolding: genre mechanics come from the acceptance criteria and are implemented later; the README
lists the criteria still open.
"""
import re

# Default keys for well-known action names; anything else takes the next free key of the pools below.
KNOWN_KEYS = {
    "IA_Jump": ("SpaceBar", "Gamepad_FaceButton_Bottom"), "IA_Interact": ("E", "Gamepad_FaceButton_Left"),
    "IA_Crouch": ("LeftControl", "Gamepad_FaceButton_Right"), "IA_Sprint": ("LeftShift", "Gamepad_LeftThumbstick"),
    "IA_Run": ("LeftShift", "Gamepad_LeftThumbstick"), "IA_Fire": ("LeftMouseButton", "Gamepad_RightTriggerAxis"),
    "IA_Attack": ("LeftMouseButton", "Gamepad_RightTrigger"), "IA_Aim": ("RightMouseButton", "Gamepad_LeftTriggerAxis"),
    "IA_Block": ("RightMouseButton", "Gamepad_LeftTrigger"), "IA_Reload": ("R", "Gamepad_FaceButton_Left"),
    "IA_Pause": ("P", "Gamepad_Special_Right"), "IA_Menu": ("Tab", "Gamepad_Special_Left"),
    "IA_Inventory": ("I", "Gamepad_Special_Left"), "IA_Map": ("M", "Gamepad_DPad_Up"),
    "IA_Confirm": ("Enter", "Gamepad_FaceButton_Bottom"), "IA_Cancel": ("BackSpace", "Gamepad_FaceButton_Right"),
    "IA_Select": ("LeftMouseButton", "Gamepad_FaceButton_Bottom"), "IA_Dash": ("LeftAlt", "Gamepad_FaceButton_Right"),
    "IA_Ability": ("Q", "Gamepad_RightShoulder"), "IA_UseAbility": ("Q", "Gamepad_RightShoulder"),
    "IA_Chat": ("T", "Gamepad_DPad_Down"), "IA_Scoreboard": ("Tab", "Gamepad_Special_Left"),
}
KEYBOARD_POOL = ["F", "G", "Q", "R", "T", "V", "X", "Z", "C", "B", "N", "H", "J", "K", "L", "U", "Y",
                 "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Zero",
                 "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"]
GAMEPAD_POOL = ["Gamepad_FaceButton_Top", "Gamepad_LeftShoulder", "Gamepad_RightShoulder", "Gamepad_DPad_Left",
                "Gamepad_DPad_Right", "Gamepad_DPad_Up", "Gamepad_DPad_Down", "Gamepad_RightThumbstick",
                "Gamepad_LeftThumbstick", "Gamepad_FaceButton_Left", "Gamepad_FaceButton_Right", "Gamepad_FaceButton_Bottom",
                "Gamepad_Special_Left", "Gamepad_Special_Right", "Gamepad_LeftTrigger", "Gamepad_RightTrigger"]
AXIS2D = {"IA_Move": "AddMove", "IA_Look": "AddLook"}


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")
    return s[:40] or "value"


def hud_keys(entry):
    keys = []
    for v in entry.get("hud_values") or []:
        k = slug(v)
        if k not in keys:
            keys.append(k)
    return keys or ["status"]


def input_actions(entry):
    acts = []
    for a in entry.get("input_actions") or []:
        a = re.sub(r"[^A-Za-z0-9_]", "", str(a))
        a = a if a.startswith("IA_") else "IA_" + a
        if a not in acts:
            acts.append(a)
    return acts or ["IA_Move", "IA_Look", "IA_Interact"]


def assign_keys(actions):
    """action -> (keyboard key, gamepad key); every non-axis action gets one of each, no key used twice."""
    used_k, used_g, out = set(), set(), {}
    for a in actions:
        if a in AXIS2D:
            continue
        k, g = KNOWN_KEYS.get(a, (None, None))
        if not k or k in used_k:
            k = next(x for x in KEYBOARD_POOL if x not in used_k)
        if not g or g in used_g:
            g = next(x for x in GAMEPAD_POOL if x not in used_g)
        used_k.add(k)
        used_g.add(g)
        out[a] = (k, g)
    return out


def criteria(entry):
    """Acceptance criteria as dicts {id, area, check}; plain strings become checks."""
    out = []
    for i, c in enumerate(entry.get("criteria") or []):
        if isinstance(c, dict):
            out.append({"id": c.get("id", "C%02d" % (i + 1)), "area": c.get("area", "?"), "check": c.get("check", "")})
        else:
            out.append({"id": "C%02d" % (i + 1), "area": "?", "check": str(c)})
    return out


def listed_tests(gid, entry, prefix="Genre"):
    text = " ".join(c["check"] for c in criteria(entry) if c["area"] == "test")
    text += " " + " ".join(str(t) for t in entry.get("listed_tests") or [])
    return sorted(set(re.findall(r"%s\.%s\.\w+" % (prefix, re.escape(gid)), text)))


def _cpp_str(s):
    return str(s).replace("\\", "\\\\").replace('"', '\\"')


def _uplugin(plugin, desc, deps):
    import json
    return json.dumps({
        "FileVersion": 3, "Version": 1, "VersionName": "1.0", "FriendlyName": plugin, "Description": desc,
        "Category": "Game Features", "CreatedBy": "CCGS", "CanContainContent": True, "ExplicitlyLoaded": True,
        "BuiltInInitialFeatureState": "Registered",
        "Modules": [{"Name": plugin, "Type": "Runtime", "LoadingPhase": "Default"}],
        "Plugins": [{"Name": d, "Enabled": True} for d in deps]}, indent="\t") + "\n"


def _build_cs(plugin, what, extra=()):
    mods = ["Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG",
            "ModularGameplay", "__N__"] + list(extra)
    return ("// CCGS AAA skeleton %s module %s (generated scaffold, wlasny_PP).\nusing UnrealBuildTool;\n\n"
            "public class %s : ModuleRules\n{\n\tpublic %s(ReadOnlyTargetRules Target) : base(Target)\n\t{\n"
            "\t\tPCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;\n\t\tPublicDependencyModuleNames.AddRange(new string[] {\n"
            "\t\t\t%s\n\t\t});\n\t}\n}\n") % (what, plugin, plugin, plugin, ", ".join('"%s"' % m for m in mods))


def naming(gid, entry, kind="genre"):
    """(readme line, automation test prefix) from the catalogue entry (readme_line, automation_test_prefix), with the
    CCGS defaults genre_id: <id> / Genre.<id>. and modifier_id: <id> / Mod.<id>."""
    d_line = ("modifier_id: %s" if kind == "modifier" else "genre_id: %s") % gid
    d_pref = ("Mod.%s." if kind == "modifier" else "Genre.%s.") % gid
    line = entry.get("readme_line") or d_line
    pref = entry.get("automation_test_prefix") or d_pref
    return line, pref if pref.endswith(".") else pref + "."


def genre_plugin(gid, plugin, entry, label):
    """{relative path under the project: text} of the scaffold plugin of genre gid."""
    P, PU = plugin, plugin.upper()
    readme_line, prefix = naming(gid, entry)
    acts, keys = input_actions(entry), hud_keys(entry)
    km = assign_keys(acts)
    base = "Plugins/GameFeatures/%s/" % P
    src = base + "Source/%s/" % P
    crit = criteria(entry)
    open_tests = [t for t in listed_tests(gid, entry) if t not in (prefix + "Smoke", prefix + "Input")]
    f = {}
    f[base + P + ".uplugin"] = _uplugin(P, "%s genre of the CCGS AAA skeleton (genre_id %s, generated scaffold, wlasny_PP)."
                                        % (label, gid), ["GameFeatures", "ModularGameplay", "EnhancedInput", "GameplayAbilities"])
    f[base + "Content/.keep"] = ""
    lines = ["# %s" % P, "", readme_line, "",
             "%s genre of the CCGS AAA skeleton, a Game Feature plugin generated from the genre catalogue "
             "(`.claude/docs/genres/genres.json` + `genre-acceptance.json` of the CCGS kit) by `tools/ue_aaa_scaffold.py`." % label,
             "", "## What the plugin adds", "",
             "- U%sFeature: input mapping context (%s) with keyboard/mouse and gamepad keys, HUD values (%s)"
             % (P, ", ".join(acts), ", ".join(keys)),
             "- A%sCharacter: pawn on the core character (health through GAS, footsteps, move/look/jump, follow camera)" % P,
             "- Map %s (made by Scripts/ccgs_aaa_setup.py)" % entry.get("test_map", "/%s/Maps/L_%s_Test" % (P, P)),
             "- Tests: %sSmoke, %sInput" % (prefix, prefix), "",
             "## Status: technical scaffold", "",
             "The genre mechanics of the acceptance criteria are not implemented yet; they are the next work items:", ""]
    lines += ["- %s (%s): %s" % (c.get("id", "?"), c.get("area", "?"), c.get("check", "")) for c in crit] or ["- (no criteria in the catalogue yet)"]
    if open_tests:
        lines += ["", "Automation tests named by the criteria and still to be written: %s" % ", ".join(open_tests)]
    lines += ["", "Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.", ""]
    f[base + "README.md"] = "\n".join(lines)
    f[src + P + ".Build.cs"] = _build_cs(P, "genre")
    f[src + "Private/%sModule.cpp" % P] = '#include "Modules/ModuleManager.h"\n\nIMPLEMENT_MODULE(FDefaultModuleImpl, %s);\n' % P
    f[src + "Public/%sFeature.h" % P] = """#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "%(P)sFeature.generated.h"

/** %(label)s (genre_id %(gid)s): input and HUD of the genre (generated scaffold). */
UCLASS()
class %(PU)s_API U%(P)sFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("%(gid)s"); }
	virtual TArray<FName> HudKeys() const override { return {%(keys)s}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
""" % {"P": P, "PU": PU, "gid": gid, "label": _cpp_str(label), "keys": ", ".join('TEXT("%s")' % k for k in keys)}
    body = []
    for a in acts:
        if a in AXIS2D:
            body.append("\t%s();" % AXIS2D[a])
        else:
            k, g = km[a]
            body.append('\tAddButton(TEXT("%s"), {EKeys::%s, EKeys::%s});' % (a, k, g))
    labels = ", ".join('{TEXT("%s"), LOCTEXT("Hud_%s", "%s")}' % (k, k, _cpp_str(k.replace("_", " ").capitalize())) for k in keys)
    f[src + "Private/%sFeature.cpp" % P] = """#include "%(P)sFeature.h"
#include "__N__Input.h"
#include "InputAction.h"

#define LOCTEXT_NAMESPACE "%(P)s"

void U%(P)sFeature::BuildInput()
{
%(body)s
}

TMap<FName, FText> U%(P)sFeature::HudLabels() const
{
	return {%(labels)s};
}

#undef LOCTEXT_NAMESPACE
""" % {"P": P, "body": "\n".join(body), "labels": labels}
    f[src + "Public/%sCharacter.h" % P] = """#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "%(P)sCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;

/** %(label)s pawn (generated scaffold): core character with a follow camera; genre mechanics come later. */
UCLASS()
class %(PU)s_API A%(P)sCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	A%(P)sCharacter();
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Boom;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
};
""" % {"P": P, "PU": PU, "label": _cpp_str(label)}
    f[src + "Private/%sCharacter.cpp" % P] = """#include "%(P)sCharacter.h"
#include "%(P)sFeature.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EnhancedInputComponent.h"

A%(P)sCharacter::A%(P)sCharacter()
{
	GenreId = TEXT("%(gid)s");
	FeatureClass = U%(P)sFeature::StaticClass();
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(RootComponent);
	Boom->TargetArmLength = 400.f;
	Boom->bUsePawnControlRotation = true;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom);
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
}

void A%(P)sCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature)
{
	BindMoveLookJump(Input, InFeature);
}

void A%(P)sCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Super::GetHudValues(Out);
	for (const FName Key : GetDefault<U%(P)sFeature>()->HudKeys())
	{
		if (!Out.Contains(Key))
		{
			Out.Add(Key, FText::FromString(TEXT("-")));
		}
	}
}
""" % {"P": P, "gid": gid}
    acts_cpp = ", ".join('TEXT("%s")' % a for a in acts)
    f[src + "Private/Tests/%sTests.cpp" % P] = """#include "Misc/AutomationTest.h"
#include "%(P)sFeature.h"
#include "%(P)sCharacter.h"
#include "__N__GenreTestUtils.h"
#include "__N__Settings.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-C01..C09 baseline of a generated genre: feature id, catalogue entry, pawn, HUD values (scaffold). */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(F%(P)sSmokeTest, "%(prefix)sSmoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F%(P)sSmokeTest::RunTest(const FString& Parameters)
{
	const U%(P)sFeature* F = GetDefault<U%(P)sFeature>();
	TestEqual(TEXT("genre id"), F->GetGenreId(), FName(TEXT("%(gid)s")));
	TestEqual(TEXT("HUD keys"), F->HudKeys().Num(), %(nkeys)d);
	const F__N__GenreEntry* Entry = U__N__Settings::Get()->Genres.FindByPredicate([](const F__N__GenreEntry& E) { return E.Id == FName(TEXT("%(gid)s")); });
	if (TestNotNull(TEXT("genre configured in DefaultGame.ini"), Entry))
	{
		TestEqual(TEXT("plugin"), Entry->Plugin, FString(TEXT("%(P)s")));
		TestEqual(TEXT("test map"), Entry->Map.GetLongPackageName(), FString(TEXT("%(map)s")));
	}
	TestTrue(TEXT("pawn on the core character"), A%(P)sCharacter::StaticClass()->IsChildOf(A__N__Character::StaticClass()));
	TMap<FName, FText> Hud;
	GetDefault<A%(P)sCharacter>()->GetHudValues(Hud);
	F__N__GenreTestUtils::CheckHud(*this, U%(P)sFeature::StaticClass(), Hud);
	AddInfo(TEXT("generated scaffold: genre mechanics of the acceptance criteria are not implemented yet (see the plugin README)"));
	return true;
}

/** AC-C06: every input action of the acceptance entry, keyboard/mouse + gamepad. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(F%(P)sInputTest, "%(prefix)sInput", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F%(P)sInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, U%(P)sFeature::StaticClass(), {%(acts)s});
	return true;
}

#endif
""" % {"P": P, "gid": gid, "prefix": prefix, "nkeys": len(keys), "acts": acts_cpp,
       "map": entry.get("test_map", "/%s/Maps/L_%s_Test" % (P, P))}
    return f


def modifier_plugin(mid, plugin, entry, label, genres):
    """{relative path: text} of the modifier plugin mid (combinable with every genre)."""
    P, PU = plugin, plugin.upper()
    readme_line, prefix = naming(mid, entry, "modifier")
    base = "Plugins/GameFeatures/%s/" % P
    src = base + "Source/%s/" % P
    crit = criteria(entry)
    f = {}
    f[base + P + ".uplugin"] = _uplugin(P, "%s modifier of the CCGS AAA skeleton (modifier_id %s, combinable with every genre, "
                                        "generated scaffold, wlasny_PP)." % (label, mid), ["GameFeatures", "ModularGameplay"])
    f[base + "Content/.keep"] = ""
    lines = ["# %s" % P, "", readme_line, "",
             "%s modifier of the CCGS AAA skeleton, a Game Feature plugin generated from the genre catalogue by "
             "`tools/ue_aaa_scaffold.py`. It combines with every genre (%s): the core activates it next to the "
             "genre plugin when `+ActiveModifiers=%s` is set in Config/DefaultGame.ini (`Scripts/ccgs_genre.py mod add %s`)."
             % (label, ", ".join(genres), mid, mid), "", "## What the plugin adds", "",
             "- U%sComponent: modifier component the GameFeatureData adds to the core player controller" % P,
             "- Tests: %sSmoke, %sCombine" % (prefix, prefix), "", "## Status: technical scaffold", ""]
    lines += ["- %s (%s): %s" % (c.get("id", "?"), c.get("area", "?"), c.get("check", "")) for c in crit] or \
             ["- (no criteria in the catalogue yet)"]
    lines += ["", "Licence: wlasny_PP.", ""]
    f[base + "README.md"] = "\n".join(lines)
    f[src + P + ".Build.cs"] = _build_cs(P, "modifier")
    f[src + "Private/%sModule.cpp" % P] = '#include "Modules/ModuleManager.h"\n\nIMPLEMENT_MODULE(FDefaultModuleImpl, %s);\n' % P
    f[src + "Public/%sComponent.h" % P] = """#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "%(P)sComponent.generated.h"

/** %(label)s modifier (modifier_id %(mid)s): added to the core player controller next to any genre feature. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class %(PU)s_API U%(P)sComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	static FName GetModifierId() { return TEXT("%(mid)s"); }
	virtual void BeginPlay() override;
};
""" % {"P": P, "PU": PU, "mid": mid, "label": _cpp_str(label)}
    f[src + "Private/%sComponent.cpp" % P] = """#include "%(P)sComponent.h"
#include "__N__Log.h"

void U%(P)sComponent::BeginPlay()
{
	Super::BeginPlay();
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_MODIFIER %(mid)s active on %%s"), *GetNameSafe(GetOwner()));
}
""" % {"P": P, "mid": mid}
    f[src + "Private/Tests/%sTests.cpp" % P] = """#include "Misc/AutomationTest.h"
#include "%(P)sComponent.h"
#include "__N__PlayerController.h"
#include "__N__GenreFeatureComponent.h"
#include "__N__Settings.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(F%(P)sSmokeTest, "%(prefix)sSmoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F%(P)sSmokeTest::RunTest(const FString& Parameters)
{
	TestEqual(TEXT("modifier id"), U%(P)sComponent::GetModifierId(), FName(TEXT("%(mid)s")));
	const F__N__GenreEntry* Entry = U__N__Settings::Get()->Modifiers.FindByPredicate([](const F__N__GenreEntry& E) { return E.Id == FName(TEXT("%(mid)s")); });
	if (TestNotNull(TEXT("modifier configured in DefaultGame.ini"), Entry))
	{
		TestEqual(TEXT("plugin"), Entry->Plugin, FString(TEXT("%(P)s")));
	}
	return true;
}

/** Combines with every genre: the modifier component and each genre feature component live on one player controller. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(F%(P)sCombineTest, "%(prefix)sCombine", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F%(P)sCombineTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	int32 Genres = 0;
	for (const F__N__GenreEntry& G : U__N__Settings::Get()->Genres)
	{
		const FString Path = FString::Printf(TEXT("/Script/%%s.%%sFeature"), *G.Plugin, *G.Plugin);
		UClass* FeatureClass = LoadClass<U__N__GenreFeatureComponent>(nullptr, *Path);
		if (!FeatureClass)
		{
			AddWarning(FString::Printf(TEXT("genre %%s: feature class %%s not loaded in this session"), *G.Id.ToString(), *Path));
			continue;
		}
		A__N__PlayerController* PC = W.Spawn<A__N__PlayerController>();
		if (!TestNotNull(TEXT("player controller"), PC)) { return false; }
		UActorComponent* Feature = NewObject<UActorComponent>(PC, FeatureClass);
		U%(P)sComponent* Mod = NewObject<U%(P)sComponent>(PC);
		Feature->RegisterComponent();
		Mod->RegisterComponent();
		TestNotNull(*FString::Printf(TEXT("%%s + %(mid)s: genre feature"), *G.Id.ToString()), PC->FindComponentByClass(FeatureClass));
		TestNotNull(*FString::Printf(TEXT("%%s + %(mid)s: modifier"), *G.Id.ToString()), PC->FindComponentByClass<U%(P)sComponent>());
		PC->Destroy();
		++Genres;
	}
	TestTrue(TEXT("combined with at least one genre"), Genres > 0);
	return true;
}

#endif
""" % {"P": P, "mid": mid, "prefix": prefix}
    return f
