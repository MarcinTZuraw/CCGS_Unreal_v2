#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "__N__FxTypes.generated.h"

class UNiagaraSystem;
class USoundBase;
class UCameraShakeBase;
class UMaterialInterface;

/** Sync rules of the effects-events spec (sync_rules). */
UENUM(BlueprintType)
enum class E__N__FxSync : uint8
{
	SameTrigger,	// VFX and SFX in the same frame
	AnimNotify,		// both from one animation notify, offset 0
	DistanceDelay,	// VFX now, SFX after distance / 343 m/s, capped at 400 ms
	SfxLead,		// SFX now, VFX after OffsetMs
	LoopBound,		// looping VFX + SFX start and stop together, fade out <= 250 ms
	StateChange,	// music / ambient switch on a quantised boundary
	BeatQuantised	// on the audio clock, quantised to the beat (rhythm events)
};

/** One event record (DT_FxEvents, generated from effects-events.yaml): one priority, one concurrency class,
 *  one attenuation class and one bus per event, independent of the genre. Row name = event id. */
USTRUCT(BlueprintType)
struct __NU___API F__N__FxEventDef : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") FName Category;
	/** Genres whose event set contains this event. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") TArray<FName> Genres;
	/** Modifiers (open world, online, co-op, ...) whose event set contains this event; modifiers never define variants. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") TArray<FName> Modifiers;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") bool bBase = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") bool bSurfaceDependent = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Event") bool bGenreOverrideAllowed = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sync") E__N__FxSync Sync = E__N__FxSync::SameTrigger;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sync") float OffsetMs = 0.f;
	/** 0-100, fixed per event; voice stealing: higher wins, then nearer, then newer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix") int32 Priority = 50;
	/** cc_* class -> /Game/FX/Mix/SCON_<class>. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix") FName Concurrency;
	/** att_* class -> /Game/FX/Mix/ATT_<class>; att_2d and att_bed play unspatialised. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix") FName Attenuation;
	/** Bus -> sound class /Game/FX/Mix/SCL_<bus> (ducking target). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix") FName Bus;
};

/** One slot <event>[.<surface>][@<genre>] -> paired VFX + SFX (+ optional shake and decal) (DT_FxSlots).
 *  Defaults are own procedural content (wlasny_PP); tools/wgl_fx_import.py writes overrides. */
USTRUCT(BlueprintType)
struct __NU___API F__N__FxSlot : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Key") FName Event;
	/** Surface id (concrete, metal, ... default); None for events that do not depend on the surface. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Key") FName Surface;
	/** Genre variant (<event>@<genre>); None = shared slot. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Key") FName VariantGenre;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") TSoftObjectPtr<UNiagaraSystem> Niagara;
	/** Own procedural burst (wlasny_PP) when Niagara is empty. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") FLinearColor BurstColor = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") int32 BurstCount = 6;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") float BurstSize = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") float BurstSpeed = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") float BurstLifetime = 0.6f;
	/** UI / post-process visual named by the spec instead of a world particle (vfx_intent says UI). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "VFX") bool bScreenVfx = false;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "SFX") TSoftObjectPtr<USoundBase> Sound;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "SFX") float Volume = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "SFX") float Pitch = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "SFX") float PitchJitter = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Optional") TSoftClassPtr<UCameraShakeBase> CameraShake;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Optional") float ShakeRadius = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Optional") TSoftObjectPtr<UMaterialInterface> Decal;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Optional") FVector DecalSize = FVector(8.f, 24.f, 24.f);

	/** wlasny_PP | producent_1_1 | pochodny_od_producenta | licencja_nieznana | cc0 | mit */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Provenance") FName Licence = TEXT("wlasny_PP");
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Provenance") FString Source;
};

/** Ducking rule: a voice on TriggerBus (or of event TriggerBus) lowers DuckedBus by Db for HoldSeconds. */
USTRUCT(BlueprintType)
struct __NU___API F__N__FxDuck
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Duck") FName Trigger;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Duck") FName Ducked;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Duck") float Db = -6.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Duck") float HoldSeconds = 1.5f;
};

USTRUCT(BlueprintType)
struct __NU___API F__N__FxResult
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "FX") bool bFound = false;
	/** Event belongs to the union of the active genres' event sets. */
	UPROPERTY(BlueprintReadOnly, Category = "FX") bool bInEventSet = false;
	/** Resolved slot key, e.g. hit.metal, shot@fps, footstep.default. */
	UPROPERTY(BlueprintReadOnly, Category = "FX") FName Slot;
	/** 0 variant, 1 shared with the surface, 2 shared default surface / surface-free. -1 none. */
	UPROPERTY(BlueprintReadOnly, Category = "FX") int32 FallbackLevel = -1;
	UPROPERTY(BlueprintReadOnly, Category = "FX") bool bVfx = false;
	UPROPERTY(BlueprintReadOnly, Category = "FX") bool bSfx = false;
	UPROPERTY(BlueprintReadOnly, Category = "FX") bool bCulled = false;
	UPROPERTY(BlueprintReadOnly, Category = "FX") FName Licence;
};
