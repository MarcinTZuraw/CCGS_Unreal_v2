#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "__N__FxTypes.h"
#include "__N__FxSubsystem.generated.h"

class UDataTable;
class UAudioComponent;
class UPhysicalMaterial;
class USoundAttenuation;
class USoundConcurrency;
class USoundClass;
class USoundMix;
class A__N__FxBurst;

/** Fires paired VFX + SFX for gameplay events from the effects spec (effects-events.yaml -> DT_FxEvents + DT_FxSlots).
 *  Genre hybrids: the active genre set and the primary genre give the precedence; an event resolves to
 *  <event>@<genre> (override events, music of the primary genre), then <event>.<surface>, then <event>.default / <event>.
 *  Sync, priority, concurrency class, attenuation class and bus come from the event record; ducking is bus based. */
UCLASS()
class __NU___API U__N__FxSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** Loads DT_FxEvents and DT_FxSlots from CCGS Game settings. Returns false when either is missing. */
	bool LoadTables();
	/** Tests: use these tables directly. */
	void SetTables(const UDataTable* Events, const UDataTable* Slots);

	/** Active genre set of the running experience (primary genre = DefaultGenre when in the set). */
	UFUNCTION(BlueprintCallable, Category = "CCGS|FX")
	void SetActiveGenres(const TArray<FName>& Active);

	const TArray<FName>& GetPrecedence() const { return Precedence; }

	/** Pure resolution for any genre set (used by the 255-combination test). */
	/** Primary: the primary genre of the set (None = DefaultGenre of the settings, else the first active genre). */
	F__N__FxResult ResolveFor(const TArray<FName>& Active, FName Event, FName Surface, FName Primary = NAME_None) const;
	F__N__FxResult Resolve(FName Event, FName Surface) const;

	UFUNCTION(BlueprintCallable, Category = "CCGS|FX", meta = (WorldContext = "WorldContext"))
	F__N__FxResult PlayFx(const UObject* WorldContext, FName Event, FName Surface, FVector Location, FRotator Rotation);

	/** loop_bound events (engine, skid, heartbeat, weather): start, then StopLoop with a fade <= 250 ms. */
	UFUNCTION(BlueprintCallable, Category = "CCGS|FX", meta = (WorldContext = "WorldContext"))
	int32 StartLoop(const UObject* WorldContext, FName Event, FName Surface, USceneComponent* AttachTo);
	UFUNCTION(BlueprintCallable, Category = "CCGS|FX")
	void StopLoop(int32 Handle);
	/** Volume/pitch of a running loop (RPM, tension). */
	UFUNCTION(BlueprintCallable, Category = "CCGS|FX")
	void SetLoopIntensity(int32 Handle, float Volume, float Pitch);

	/** One music controller: music_state_<State> of the primary genre, switched on the next quantum. */
	UFUNCTION(BlueprintCallable, Category = "CCGS|FX", meta = (WorldContext = "WorldContext"))
	void SetMusicState(const UObject* WorldContext, FName State);
	FName GetMusicState() const { return MusicState; }

	/** Ambient / weather beds: union, never duplicated. */
	UFUNCTION(BlueprintCallable, Category = "CCGS|FX", meta = (WorldContext = "WorldContext"))
	void SetAmbientBeds(const UObject* WorldContext, const TArray<FName>& Events);

	/** Lowercase surface id of a physical material (Project Settings > Physics names); unknown -> default. */
	static FName SurfaceName(const UPhysicalMaterial* Material);

	const F__N__FxEventDef* FindEvent(FName Event) const;
	const F__N__FxSlot* FindSlot(FName Key) const;
	static FName SlotKey(FName Event, FName Surface, FName Genre);
	/** Events of the genres in Active (union; base events always). */
	TArray<FName> EventSet(const TArray<FName>& Active) const;
	TArray<FName> AllEvents() const;
	int32 NumEvents() const { return Events.Num(); }
	int32 NumSlots() const { return Slots.Num(); }
	int32 LiveImpactBursts() const;
	float LastDuckDb(FName Bus) const;

	/** Paired VFX + SFX present for every event x surface of every genre; assets exist; licence tags known. */
	TArray<FString> Validate(bool bCheckAssets = true) const;
	TArray<FName> SlotsBlockedForShipping() const;
	static const TArray<FName>& KnownLicences();

private:
	struct FLoop
	{
		TWeakObjectPtr<UAudioComponent> Audio;
		TWeakObjectPtr<A__N__FxBurst> Burst;
		FName Event;
	};

	UAudioComponent* PlaySound(UWorld* World, const F__N__FxEventDef& Def, const F__N__FxSlot& Slot, const FVector& Location, USceneComponent* AttachTo, bool bLoop);
	bool SpawnVisual(UWorld* World, const F__N__FxEventDef& Def, const F__N__FxSlot& Slot, const FVector& Location, const FRotator& Rotation, USceneComponent* AttachTo, bool bLoop, A__N__FxBurst** OutBurst = nullptr);
	void ApplyDucking(UWorld* World, FName Event, const F__N__FxEventDef& Def);
	void SwitchMusicNow(UWorld* World);
	float ListenerDistance(UWorld* World, const FVector& Location) const;
	template <class T> T* MixAsset(const TCHAR* Prefix, FName Class) const;

	TMap<FName, F__N__FxEventDef> Events;
	TMap<FName, F__N__FxSlot> Slots;
	TArray<FName> Active;
	TArray<FName> Precedence;
	TMap<int32, FLoop> Loops;
	TMap<FName, int32> AmbientLoops;
	TMap<FName, float> DuckDb;
	TMap<FName, FTimerHandle> DuckTimers;
	TArray<TWeakObjectPtr<A__N__FxBurst>> ImpactBursts;
	TWeakObjectPtr<UAudioComponent> Music;
	FName MusicState;
	FName PendingMusicState;
	FTimerHandle MusicTimer;
	int32 NextLoop = 1;
};
