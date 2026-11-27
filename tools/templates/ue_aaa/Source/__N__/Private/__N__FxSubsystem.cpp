#include "__N__FxSubsystem.h"
#include "__N__FxBurst.h"
#include "__N__Settings.h"
#include "__N__Log.h"
#include "Components/AudioComponent.h"
#include "Engine/DataTable.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PhysicsEngine/PhysicsSettings.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundClass.h"
#include "Sound/SoundConcurrency.h"
#include "Sound/SoundMix.h"
#include "Camera/CameraShakeBase.h"
#include "Materials/MaterialInterface.h"
#include "TimerManager.h"
#include "Misc/PackageName.h"

namespace
{
	const FName NAME_CcgsDefaultSurface(TEXT("default"));
	const FName NAME_Music(TEXT("music"));
	const FName NAME_Ui(TEXT("ui"));
	const FName NAME_Impact(TEXT("cc_impact"));
	constexpr float SpeedOfSoundCm = 34300.f;
	constexpr float MaxDistanceDelay = 0.4f;
	constexpr float LoopFadeOut = 0.25f;
	constexpr float MusicCrossfade = 1.0f;

	const TCHAR* SyncName(E__N__FxSync S)
	{
		switch (S)
		{
		case E__N__FxSync::AnimNotify: return TEXT("anim_notify");
		case E__N__FxSync::DistanceDelay: return TEXT("distance_delay");
		case E__N__FxSync::SfxLead: return TEXT("sfx_lead");
		case E__N__FxSync::LoopBound: return TEXT("loop_bound");
		case E__N__FxSync::StateChange: return TEXT("state_change");
		default: return TEXT("same_trigger");
		}
	}

	bool AssetExists(const FSoftObjectPath& P)
	{
		return P.IsNull() || FPackageName::DoesPackageExist(P.GetLongPackageName());
	}
}

void U__N__FxSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	LoadTables();
}

bool U__N__FxSubsystem::LoadTables()
{
	const U__N__Settings* S = U__N__Settings::Get();
	const UDataTable* E = Cast<UDataTable>(S->FxEvents.TryLoad());
	const UDataTable* T = Cast<UDataTable>(S->FxSlots.TryLoad());
	SetTables(E, T);
	if (!E || !T)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_FX tables missing: events=%s slots=%s (run Scripts/ccgs_aaa_setup.py)"),
			*S->FxEvents.ToString(), *S->FxSlots.ToString());
		return false;
	}
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_FX loaded events=%d slots=%d"), Events.Num(), Slots.Num());
	return true;
}

void U__N__FxSubsystem::SetTables(const UDataTable* InEvents, const UDataTable* InSlots)
{
	Events.Reset();
	Slots.Reset();
	if (InEvents && InEvents->GetRowStruct() == F__N__FxEventDef::StaticStruct())
	{
		InEvents->ForeachRow<F__N__FxEventDef>(TEXT("CcgsFx"), [this](const FName& Key, const F__N__FxEventDef& Row) { Events.Add(Key, Row); });
	}
	if (InSlots && InSlots->GetRowStruct() == F__N__FxSlot::StaticStruct())
	{
		InSlots->ForeachRow<F__N__FxSlot>(TEXT("CcgsFx"), [this](const FName&, const F__N__FxSlot& Row)
		{
			Slots.Add(SlotKey(Row.Event, Row.Surface, Row.VariantGenre), Row);
		});
	}
	SetActiveGenres(Active);
}

void U__N__FxSubsystem::SetActiveGenres(const TArray<FName>& InActive)
{
	Active = InActive;
	const U__N__Settings* S = U__N__Settings::Get();
	Precedence = U__N__Settings::Precedence(Active, S->DefaultGenre, S->GenreOrder);
}

FName U__N__FxSubsystem::SlotKey(FName Event, FName Surface, FName Genre)
{
	FString K = Event.ToString();
	if (!Surface.IsNone())
	{
		K += TEXT(".") + Surface.ToString();
	}
	if (!Genre.IsNone())
	{
		K += TEXT("@") + Genre.ToString();
	}
	return FName(*K);
}

const F__N__FxEventDef* U__N__FxSubsystem::FindEvent(FName Event) const { return Events.Find(Event); }
const F__N__FxSlot* U__N__FxSubsystem::FindSlot(FName Key) const { return Slots.Find(Key); }

TArray<FName> U__N__FxSubsystem::AllEvents() const
{
	TArray<FName> Out;
	Events.GetKeys(Out);
	return Out;
}

TArray<FName> U__N__FxSubsystem::EventSet(const TArray<FName>& InActive) const
{
	TArray<FName> Out;
	for (const TPair<FName, F__N__FxEventDef>& It : Events)
	{
		bool bIn = It.Value.bBase;
		for (const FName G : InActive)
		{
			bIn |= It.Value.Genres.Contains(G) || It.Value.Modifiers.Contains(G);
		}
		if (bIn)
		{
			Out.Add(It.Key);
		}
	}
	return Out;
}

F__N__FxResult U__N__FxSubsystem::ResolveFor(const TArray<FName>& InActive, FName Event, FName Surface, FName Primary) const
{
	F__N__FxResult R;
	const F__N__FxEventDef* Def = Events.Find(Event);
	if (!Def)
	{
		return R;
	}
	const U__N__Settings* S = U__N__Settings::Get();
	const TArray<FName> Order = U__N__Settings::Precedence(InActive, Primary.IsNone() ? S->DefaultGenre : Primary, S->GenreOrder);
	R.bInEventSet = Def->bBase;
	for (const FName G : InActive)
	{
		R.bInEventSet |= Def->Genres.Contains(G) || Def->Modifiers.Contains(G);
	}
	FName Surf = NAME_None;
	if (Def->bSurfaceDependent)
	{
		Surf = (Surface.IsNone() || !S->Surfaces.Contains(Surface)) ? NAME_CcgsDefaultSurface : Surface;
	}
	auto Try = [&](FName Key, int32 Level) -> bool
	{
		if (const F__N__FxSlot* Slot = Slots.Find(Key))
		{
			R.bFound = true;
			R.Slot = Key;
			R.FallbackLevel = Level;
			R.bVfx = !Slot->Niagara.IsNull() || Slot->BurstCount > 0 || Slot->bScreenVfx;
			R.bSfx = !Slot->Sound.IsNull();
			R.Licence = Slot->Licence;
			return true;
		}
		return false;
	};
	// Variants: override events take the highest-precedence active genre with a variant; music only the primary genre's set.
	const bool bMusic = Def->Category == NAME_Music;
	if (Def->bGenreOverrideAllowed || bMusic)
	{
		for (int32 i = 0; i < Order.Num(); ++i)
		{
			if (bMusic && i > 0)
			{
				break;
			}
			if (!bMusic && !Def->Genres.Contains(Order[i]))
			{
				continue;  // locality: only active genres that list the event may supply its variant
			}
			if ((!Surf.IsNone() && Try(SlotKey(Event, Surf, Order[i]), 0)) || Try(SlotKey(Event, Surf.IsNone() ? NAME_None : NAME_CcgsDefaultSurface, Order[i]), 0))
			{
				return R;
			}
			if (!Surf.IsNone() && Try(SlotKey(Event, NAME_None, Order[i]), 0))
			{
				return R;
			}
		}
	}
	if (!Surf.IsNone())
	{
		if (Try(SlotKey(Event, Surf, NAME_None), Surf == NAME_CcgsDefaultSurface ? 2 : 1) || Try(SlotKey(Event, NAME_CcgsDefaultSurface, NAME_None), 2))
		{
			return R;
		}
	}
	Try(SlotKey(Event, NAME_None, NAME_None), 2);
	return R;
}

F__N__FxResult U__N__FxSubsystem::Resolve(FName Event, FName Surface) const
{
	return ResolveFor(Active, Event, Surface);
}

template <class T>
T* U__N__FxSubsystem::MixAsset(const TCHAR* Prefix, FName Class) const
{
	if (Class.IsNone())
	{
		return nullptr;
	}
	const FString Name = FString::Printf(TEXT("%s_%s"), Prefix, *Class.ToString());
	const FSoftObjectPath P(FString::Printf(TEXT("%s/%s.%s"), *U__N__Settings::Get()->MixFolder, *Name, *Name));
	return Cast<T>(P.TryLoad());
}

float U__N__FxSubsystem::ListenerDistance(UWorld* World, const FVector& Location) const
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC)
	{
		return 0.f;
	}
	FVector Pos, Front, Right;
	PC->GetAudioListenerPosition(Pos, Front, Right);
	return FVector::Dist(Pos, Location);
}

UAudioComponent* U__N__FxSubsystem::PlaySound(UWorld* World, const F__N__FxEventDef& Def, const F__N__FxSlot& Slot, const FVector& Location, USceneComponent* AttachTo, bool bLoop)
{
	USoundBase* Sound = Slot.Sound.LoadSynchronous();
	if (!Sound || !World || World->GetNetMode() == NM_DedicatedServer)
	{
		return nullptr;
	}
	const float Pitch = Slot.Pitch * (1.f + FMath::FRandRange(-Slot.PitchJitter, Slot.PitchJitter));
	UAudioComponent* AC = UGameplayStatics::CreateSound2D(World, Sound, Slot.Volume, Pitch, 0.f, nullptr, false, !bLoop);
	if (!AC)
	{
		return nullptr;
	}
	const bool b2D = Def.Attenuation.IsNone() || Def.Attenuation == TEXT("att_2d") || Def.Attenuation == TEXT("att_bed");
	AC->bIsUISound = Def.Bus == NAME_Ui;
	AC->bAllowSpatialization = !b2D;
	if (!b2D)
	{
		AC->AttenuationSettings = MixAsset<USoundAttenuation>(TEXT("ATT"), Def.Attenuation);
		if (AttachTo)
		{
			AC->AttachToComponent(AttachTo, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		}
		else
		{
			AC->SetWorldLocation(Location);
		}
	}
	if (USoundConcurrency* C = MixAsset<USoundConcurrency>(TEXT("SCON"), Def.Concurrency))
	{
		AC->ConcurrencySet.Add(C);
	}
	if (USoundClass* SC = MixAsset<USoundClass>(TEXT("SCL"), Def.Bus))
	{
		AC->SoundClassOverride = SC;
	}
	AC->bOverridePriority = true;
	AC->Priority = FMath::Clamp(Def.Priority, 0, 100) / 25.f;  // 0..4 on the engine scale
	if (bLoop)
	{
		AC->FadeIn(0.1f, Slot.Volume);
	}
	else
	{
		AC->Play();
	}
	return AC;
}

bool U__N__FxSubsystem::SpawnVisual(UWorld* World, const F__N__FxEventDef& Def, const F__N__FxSlot& Slot, const FVector& Location, const FRotator& Rotation, USceneComponent* AttachTo, bool bLoop, A__N__FxBurst** OutBurst)
{
	if (!World || World->GetNetMode() == NM_DedicatedServer)
	{
		return false;
	}
	if (Slot.bScreenVfx)
	{
		return true;  // UI / post-process visual owned by the HUD (spec: vfx_intent UI)
	}
	const bool bImpact = Def.Concurrency == NAME_Impact;
	ImpactBursts.RemoveAll([](const TWeakObjectPtr<A__N__FxBurst>& B) { return !B.IsValid(); });
	if (bImpact && ImpactBursts.Num() >= U__N__Settings::Get()->MaxImpactBursts)
	{
		return false;  // global cap of simultaneous impact bursts
	}
	if (UNiagaraSystem* Sys = Slot.Niagara.LoadSynchronous())
	{
		if (AttachTo)
		{
			UNiagaraFunctionLibrary::SpawnSystemAttached(Sys, AttachTo, NAME_None, FVector::ZeroVector, FRotator::ZeroRotator, EAttachLocation::SnapToTarget, true);
		}
		else
		{
			UNiagaraFunctionLibrary::SpawnSystemAtLocation(World, Sys, Location, Rotation);
		}
	}
	else if (Slot.BurstCount > 0)
	{
		A__N__FxBurst* B = A__N__FxBurst::Spawn(World, AttachTo ? AttachTo->GetComponentLocation() : Location, Slot, bLoop);
		if (B && AttachTo)
		{
			B->AttachToComponent(AttachTo, FAttachmentTransformRules::KeepWorldTransform);
		}
		if (B && bImpact)
		{
			ImpactBursts.Add(B);
		}
		if (OutBurst)
		{
			*OutBurst = B;
		}
	}
	else
	{
		return false;
	}
	if (TSubclassOf<UCameraShakeBase> Shake = Slot.CameraShake.LoadSynchronous())
	{
		UGameplayStatics::PlayWorldCameraShake(World, Shake, Location, 0.f, FMath::Max(Slot.ShakeRadius, 100.f));
	}
	if (UMaterialInterface* Decal = Slot.Decal.LoadSynchronous())
	{
		UGameplayStatics::SpawnDecalAtLocation(World, Decal, Slot.DecalSize, Location, Rotation, 10.f);
	}
	return true;
}

void U__N__FxSubsystem::ApplyDucking(UWorld* World, FName Event, const F__N__FxEventDef& Def)
{
	USoundMix* Mix = nullptr;
	for (const F__N__FxDuck& D : U__N__Settings::Get()->Ducking)
	{
		if ((D.Trigger != Def.Bus && D.Trigger != Event) || D.Ducked == NAME_Ui)
		{
			continue;  // ui is never ducked
		}
		USoundClass* Target = MixAsset<USoundClass>(TEXT("SCL"), D.Ducked);
		DuckDb.Add(D.Ducked, D.Db);
		if (!Mix)
		{
			Mix = MixAsset<USoundMix>(TEXT("SMIX"), TEXT("Ducking"));
			if (Mix)
			{
				UGameplayStatics::PushSoundMixModifier(World, Mix);
			}
		}
		if (Mix && Target)
		{
			UGameplayStatics::SetSoundMixClassOverride(World, Mix, Target, FMath::Pow(10.f, D.Db / 20.f), 1.f, 0.05f, true);
		}
		const FName Ducked = D.Ducked;
		TWeakObjectPtr<U__N__FxSubsystem> Self(this);
		TWeakObjectPtr<UWorld> WeakWorld(World);
		World->GetTimerManager().SetTimer(DuckTimers.FindOrAdd(Ducked), FTimerDelegate::CreateLambda([Self, WeakWorld, Ducked, Mix, Target]()
		{
			if (!Self.IsValid())
			{
				return;
			}
			Self->DuckDb.Remove(Ducked);
			if (WeakWorld.IsValid() && Mix && Target)
			{
				UGameplayStatics::SetSoundMixClassOverride(WeakWorld.Get(), Mix, Target, 1.f, 1.f, 0.4f, true);
			}
		}), D.HoldSeconds, false);
	}
}

float U__N__FxSubsystem::LastDuckDb(FName Bus) const
{
	const float* V = DuckDb.Find(Bus);
	return V ? *V : 0.f;
}

F__N__FxResult U__N__FxSubsystem::PlayFx(const UObject* WorldContext, FName Event, FName Surface, FVector Location, FRotator Rotation)
{
	UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	F__N__FxResult R = Resolve(Event, Surface);
	const F__N__FxEventDef* Def = Events.Find(Event);
	const F__N__FxSlot* Slot = R.bFound ? Slots.Find(R.Slot) : nullptr;
	if (!Def || !Slot || !World)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_FX event=%s surface=%s slot=none"), *Event.ToString(), *Surface.ToString());
		return R;
	}
	if (Def->Sync == E__N__FxSync::LoopBound || Def->Sync == E__N__FxSync::StateChange)
	{
		UE_LOG(LogCcgsGame, Verbose, TEXT("CCGS_FX %s is %s: use StartLoop/SetMusicState"), *Event.ToString(), SyncName(Def->Sync));
	}
	TWeakObjectPtr<U__N__FxSubsystem> Self(this);
	TWeakObjectPtr<UWorld> WeakWorld(World);
	const F__N__FxEventDef DefCopy = *Def;
	const F__N__FxSlot SlotCopy = *Slot;
	float SfxDelay = 0.f, VfxDelay = 0.f;
	if (Def->Sync == E__N__FxSync::DistanceDelay)
	{
		SfxDelay = FMath::Min(ListenerDistance(World, Location) / SpeedOfSoundCm, MaxDistanceDelay);
	}
	else if (Def->Sync == E__N__FxSync::SfxLead)
	{
		VfxDelay = Def->OffsetMs / 1000.f;
	}
	if (VfxDelay > 0.f)
	{
		FTimerHandle H;
		World->GetTimerManager().SetTimer(H, FTimerDelegate::CreateLambda([Self, WeakWorld, DefCopy, SlotCopy, Location, Rotation]()
		{
			if (Self.IsValid() && WeakWorld.IsValid())
			{
				Self->SpawnVisual(WeakWorld.Get(), DefCopy, SlotCopy, Location, Rotation, nullptr, false);
			}
		}), VfxDelay, false);
	}
	else
	{
		R.bCulled = !SpawnVisual(World, *Def, *Slot, Location, Rotation, nullptr, false) && R.bVfx;
	}
	if (SfxDelay > 0.f)
	{
		FTimerHandle H;
		World->GetTimerManager().SetTimer(H, FTimerDelegate::CreateLambda([Self, WeakWorld, DefCopy, SlotCopy, Location]()
		{
			if (Self.IsValid() && WeakWorld.IsValid())
			{
				Self->PlaySound(WeakWorld.Get(), DefCopy, SlotCopy, Location, nullptr, false);
			}
		}), SfxDelay, false);
	}
	else
	{
		PlaySound(World, *Def, *Slot, Location, nullptr, false);
	}
	ApplyDucking(World, Event, *Def);
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_FX event=%s surface=%s slot=%s level=%d vfx=%s sfx=%s sync=%s sfx_delay_ms=%.0f vfx_delay_ms=%.0f prio=%d cc=%s att=%s bus=%s licence=%s"),
		*Event.ToString(), *Surface.ToString(), *R.Slot.ToString(), R.FallbackLevel,
		Slot->bScreenVfx ? TEXT("screen") : (!Slot->Niagara.IsNull() ? TEXT("niagara") : (Slot->BurstCount > 0 ? TEXT("burst") : TEXT("none"))),
		Slot->Sound.IsNull() ? TEXT("none") : *Slot->Sound.GetAssetName(), SyncName(Def->Sync), SfxDelay * 1000.f, VfxDelay * 1000.f,
		Def->Priority, *Def->Concurrency.ToString(), *Def->Attenuation.ToString(), *Def->Bus.ToString(), *Slot->Licence.ToString());
	return R;
}

int32 U__N__FxSubsystem::StartLoop(const UObject* WorldContext, FName Event, FName Surface, USceneComponent* AttachTo)
{
	UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	const F__N__FxResult R = Resolve(Event, Surface);
	const F__N__FxEventDef* Def = Events.Find(Event);
	const F__N__FxSlot* Slot = R.bFound ? Slots.Find(R.Slot) : nullptr;
	if (!World || !Def || !Slot)
	{
		return 0;
	}
	FLoop L;
	L.Event = Event;
	A__N__FxBurst* Burst = nullptr;
	const FVector Where = AttachTo ? AttachTo->GetComponentLocation() : FVector::ZeroVector;
	SpawnVisual(World, *Def, *Slot, Where, FRotator::ZeroRotator, AttachTo, true, &Burst);
	L.Burst = Burst;
	L.Audio = PlaySound(World, *Def, *Slot, Where, AttachTo, true);
	const int32 H = NextLoop++;
	Loops.Add(H, L);
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_FX_LOOP start event=%s slot=%s handle=%d"), *Event.ToString(), *R.Slot.ToString(), H);
	return H;
}

void U__N__FxSubsystem::StopLoop(int32 Handle)
{
	FLoop L;
	if (!Loops.RemoveAndCopyValue(Handle, L))
	{
		return;
	}
	if (L.Audio.IsValid())
	{
		L.Audio->bAutoDestroy = true;
		L.Audio->FadeOut(LoopFadeOut, 0.f);
	}
	if (L.Burst.IsValid())
	{
		L.Burst->StopLoop(LoopFadeOut);
	}
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_FX_LOOP stop event=%s handle=%d fade_ms=%.0f"), *L.Event.ToString(), Handle, LoopFadeOut * 1000.f);
}

void U__N__FxSubsystem::SetLoopIntensity(int32 Handle, float Volume, float Pitch)
{
	if (const FLoop* L = Loops.Find(Handle))
	{
		if (L->Audio.IsValid())
		{
			L->Audio->SetVolumeMultiplier(Volume);
			L->Audio->SetPitchMultiplier(Pitch);
		}
	}
}

void U__N__FxSubsystem::SetMusicState(const UObject* WorldContext, FName State)
{
	UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (!World || State == MusicState)
	{
		return;
	}
	PendingMusicState = State;
	const float Q = FMath::Max(U__N__Settings::Get()->MusicQuantumSeconds, 0.01f);
	const double Now = World->GetTimeSeconds();
	float Wait = float(FMath::CeilToDouble(Now / Q) * Q - Now);
	if (MusicState.IsNone() || Wait < KINDA_SMALL_NUMBER)
	{
		SwitchMusicNow(World);
		return;
	}
	TWeakObjectPtr<U__N__FxSubsystem> Self(this);
	TWeakObjectPtr<UWorld> WeakWorld(World);
	World->GetTimerManager().SetTimer(MusicTimer, FTimerDelegate::CreateLambda([Self, WeakWorld]()
	{
		if (Self.IsValid() && WeakWorld.IsValid())
		{
			Self->SwitchMusicNow(WeakWorld.Get());
		}
	}), Wait, false);
}

void U__N__FxSubsystem::SwitchMusicNow(UWorld* World)
{
	const FName Event(*(TEXT("music_state_") + PendingMusicState.ToString()));
	const F__N__FxResult R = Resolve(Event, NAME_None);
	const F__N__FxEventDef* Def = Events.Find(Event);
	const F__N__FxSlot* Slot = R.bFound ? Slots.Find(R.Slot) : nullptr;
	if (!Def || !Slot)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_MUSIC no slot for %s"), *Event.ToString());
		return;
	}
	if (Music.IsValid())
	{
		Music->bAutoDestroy = true;
		Music->FadeOut(MusicCrossfade, 0.f);  // cc_music: one voice, crossfade
	}
	UAudioComponent* AC = PlaySound(World, *Def, *Slot, FVector::ZeroVector, nullptr, true);
	if (AC)
	{
		AC->FadeIn(MusicCrossfade, Slot->Volume);
	}
	Music = AC;
	MusicState = PendingMusicState;
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_MUSIC state=%s slot=%s primary=%s"), *MusicState.ToString(), *R.Slot.ToString(),
		Precedence.Num() ? *Precedence[0].ToString() : TEXT("none"));
}

void U__N__FxSubsystem::SetAmbientBeds(const UObject* WorldContext, const TArray<FName>& InEvents)
{
	TArray<FName> Running;
	AmbientLoops.GetKeys(Running);
	for (const FName E : Running)
	{
		if (!InEvents.Contains(E))
		{
			StopLoop(AmbientLoops.FindAndRemoveChecked(E));
		}
	}
	for (const FName E : InEvents)
	{
		if (!AmbientLoops.Contains(E))
		{
			if (const int32 H = StartLoop(WorldContext, E, NAME_None, nullptr))
			{
				AmbientLoops.Add(E, H);
			}
		}
	}
}

FName U__N__FxSubsystem::SurfaceName(const UPhysicalMaterial* Material)
{
	if (!Material)
	{
		return NAME_CcgsDefaultSurface;
	}
	const EPhysicalSurface Type = Material->SurfaceType;
	for (const FPhysicalSurfaceName& N : UPhysicsSettings::Get()->PhysicalSurfaces)
	{
		if (N.Type == Type)
		{
			const FName Id(*N.Name.ToString().ToLower());
			return U__N__Settings::Get()->Surfaces.Contains(Id) ? Id : NAME_CcgsDefaultSurface;
		}
	}
	return NAME_CcgsDefaultSurface;
}

int32 U__N__FxSubsystem::LiveImpactBursts() const
{
	int32 N = 0;
	for (const TWeakObjectPtr<A__N__FxBurst>& B : ImpactBursts)
	{
		N += B.IsValid() ? 1 : 0;
	}
	return N;
}

const TArray<FName>& U__N__FxSubsystem::KnownLicences()
{
	static const TArray<FName> L = {TEXT("wlasny_PP"), TEXT("producent_1_1"), TEXT("pochodny_od_producenta"), TEXT("licencja_nieznana"), TEXT("cc0"), TEXT("mit")};
	return L;
}

TArray<FString> U__N__FxSubsystem::Validate(bool bCheckAssets) const
{
	TArray<FString> Problems;
	const U__N__Settings* S = U__N__Settings::Get();
	if (Events.Num() == 0 || Slots.Num() == 0)
	{
		Problems.Add(TEXT("effects tables are empty"));
		return Problems;
	}
	TArray<TArray<FName>> Sets;
	for (const FName G : S->GenreOrder)
	{
		Sets.Add({G});
	}
	for (const FName M : S->ModifierOrder)
	{
		if (S->GenreOrder.Num())
		{
			Sets.Add({S->GenreOrder[0], M});  // modifier events with the first genre
		}
	}
	for (const TArray<FName>& One : Sets)
	{
		const FName G = One.Last();
		for (const FName E : EventSet(One))
		{
			const F__N__FxEventDef& Def = Events[E];
			TArray<FName> Surfs = {NAME_None};
			if (Def.bSurfaceDependent)
			{
				Surfs = S->Surfaces;
			}
			for (const FName Sf : Surfs)
			{
				const F__N__FxResult R = ResolveFor(One, E, Sf);
				if (!R.bFound || !R.bVfx || !R.bSfx)
				{
					Problems.Add(FString::Printf(TEXT("genre %s event %s surface %s: slot=%s vfx=%d sfx=%d"), *G.ToString(), *E.ToString(),
						*Sf.ToString(), *R.Slot.ToString(), R.bVfx, R.bSfx));
				}
			}
		}
	}
	for (const TPair<FName, F__N__FxEventDef>& It : Events)
	{
		if (bCheckAssets && !It.Value.Concurrency.IsNone() && !MixAsset<USoundConcurrency>(TEXT("SCON"), It.Value.Concurrency))
		{
			Problems.Add(FString::Printf(TEXT("event %s: concurrency asset SCON_%s missing"), *It.Key.ToString(), *It.Value.Concurrency.ToString()));
		}
	}
	for (const TPair<FName, F__N__FxSlot>& It : Slots)
	{
		const F__N__FxSlot& Row = It.Value;
		if (!KnownLicences().Contains(Row.Licence))
		{
			Problems.Add(FString::Printf(TEXT("slot %s has an unknown licence tag %s"), *It.Key.ToString(), *Row.Licence.ToString()));
		}
		if (!Events.Contains(Row.Event))
		{
			Problems.Add(FString::Printf(TEXT("slot %s names an unknown event"), *It.Key.ToString()));
		}
		if (bCheckAssets)
		{
			for (const FSoftObjectPath& P : {Row.Niagara.ToSoftObjectPath(), Row.Sound.ToSoftObjectPath(), Row.Decal.ToSoftObjectPath()})
			{
				if (!AssetExists(P))
				{
					Problems.Add(FString::Printf(TEXT("slot %s references a missing asset %s"), *It.Key.ToString(), *P.ToString()));
				}
			}
		}
	}
	return Problems;
}

TArray<FName> U__N__FxSubsystem::SlotsBlockedForShipping() const
{
	TArray<FName> Out;
	const TArray<FName>& Allowed = U__N__Settings::Get()->ShippingLicences;
	for (const TPair<FName, F__N__FxSlot>& It : Slots)
	{
		if (!Allowed.Contains(It.Value.Licence))
		{
			Out.Add(It.Key);
		}
	}
	return Out;
}
