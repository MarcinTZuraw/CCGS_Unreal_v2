#include "__N__GameMode.h"
#include "__N__ExperienceDefinition.h"
#include "__N__WorldSettings.h"
#include "__N__GameState.h"
#include "__N__PlayerState.h"
#include "__N__PlayerController.h"
#include "__N__HUD.h"
#include "__N__FxSubsystem.h"
#include "__N__GenreFeatureComponent.h"
#include "__N__SelfTestPawn.h"
#include "__N__Settings.h"
#include "__N__Log.h"
#include "GameFeaturesSubsystem.h"
#include "GameFeaturePluginOperationResult.h"
#include "GameFramework/SpectatorPawn.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

A__N__GameMode::A__N__GameMode()
{
	GameStateClass = A__N__GameState::StaticClass();
	PlayerStateClass = A__N__PlayerState::StaticClass();
	PlayerControllerClass = A__N__PlayerController::StaticClass();
	HUDClass = A__N__HUD::StaticClass();
	DefaultPawnClass = ASpectatorPawn::StaticClass();
}

void A__N__GameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);

	const FString Option = UGameplayStatics::ParseOption(Options, TEXT("Experience"));
	if (!Option.IsEmpty())
	{
		Experience = LoadObject<U__N__ExperienceDefinition>(nullptr, *Option);
	}
	if (!Experience)
	{
		if (const A__N__WorldSettings* WS = Cast<A__N__WorldSettings>(GetWorldSettings()))
		{
			Experience = WS->DefaultExperience.LoadSynchronous();
		}
	}
	if (!Experience)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_EXPERIENCE none for %s (World Settings > DefaultExperience); spectator defaults"), *MapName);
		bExperienceReady = true;
		return;
	}

	UGameFeaturesSubsystem& Features = UGameFeaturesSubsystem::Get();
	TArray<FString> Plugins = Experience->GameFeaturesToEnable;
	for (const FString& Mod : U__N__Settings::Get()->ActiveModifierPlugins())
	{
		Plugins.AddUnique(Mod);  // modifiers combine with every genre
	}
	for (const FName Other : U__N__Settings::Get()->OtherGenres)
	{
		if (const F__N__GenreEntry* G = U__N__Settings::Get()->FindGenre(Other))
		{
			Plugins.AddUnique(G->Plugin);  // other genres of the preset
		}
	}
	for (const FString& Plugin : Plugins)
	{
		FString Url;
		if (!Features.GetPluginURLByName(FStringView(Plugin), Url))
		{
			UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_EXPERIENCE game feature %s not found"), *Plugin);
			++FailedFeatures;
			continue;
		}
		++PendingFeatures;
		Features.LoadAndActivateGameFeaturePlugin(Url, FGameFeaturePluginLoadComplete::CreateUObject(this, &ThisClass::OnFeatureDone, Plugin));
	}
	bRequestsSent = true;
	if (PendingFeatures == 0)
	{
		FinishExperience();
	}
}

void A__N__GameMode::OnFeatureDone(const UE::GameFeatures::FResult& Result, FString PluginName)
{
	if (Result.HasError())
	{
		++FailedFeatures;
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_EXPERIENCE game feature %s did not activate: %s"), *PluginName, *UE::GameFeatures::ToString(Result));
	}
	else
	{
		UE_LOG(LogCcgsGame, Log, TEXT("CCGS_FEATURE active %s"), *PluginName);
	}
	if (--PendingFeatures == 0 && bRequestsSent)
	{
		FinishExperience();
	}
}

void A__N__GameMode::FinishExperience()
{
	if (bExperienceReady)
	{
		return;
	}
	if (UClass* Pawn = Experience->PawnClass.TryLoadClass<APawn>())
	{
		DefaultPawnClass = Pawn;
	}
	else if (!Experience->PawnClass.IsNull())
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_EXPERIENCE pawn class %s not loaded"), *Experience->PawnClass.ToString());
	}
	bExperienceReady = true;

	PublishExperience();

	for (const TWeakObjectPtr<APlayerController>& PC : WaitingPlayers)
	{
		if (PC.IsValid())
		{
			if (A__N__PlayerController* P = Cast<A__N__PlayerController>(PC.Get()))
			{
				P->ClientApplyExperience(Experience);
			}
			Super::HandleStartingNewPlayer_Implementation(PC.Get());
		}
	}
	WaitingPlayers.Reset();
}

void A__N__GameMode::InitGameState()
{
	Super::InitGameState();
	PublishExperience();
}

void A__N__GameMode::PublishExperience()
{
	A__N__GameState* GS = GetGameState<A__N__GameState>();
	if (bPublished || !bExperienceReady || !Experience || !GS)
	{
		return;  // InitGame runs before the game state exists; InitGameState publishes then
	}
	bPublished = true;
	GS->SetExperience(Experience);
	if (U__N__FxSubsystem* Fx = GetGameInstance()->GetSubsystem<U__N__FxSubsystem>())
	{
		TArray<FName> ActiveSet = Experience->ActiveGenres();
		for (const FName M : U__N__Settings::Get()->ActiveModifiers)
		{
			ActiveSet.AddUnique(M);  // modifier events join the event set of every genre
		}
		for (const FName Other : U__N__Settings::Get()->OtherGenres)
		{
			ActiveSet.AddUnique(Other);
		}
		Fx->SetActiveGenres(ActiveSet);
		Fx->SetMusicState(this, Experience->MusicState);
		Fx->SetAmbientBeds(this, Experience->AmbientBeds);
	}
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_EXPERIENCE genre=%s pawn=%s features=%d failed=%d"),
		*Experience->GenreId.ToString(), *GetNameSafe(DefaultPawnClass), Experience->GameFeaturesToEnable.Num(), FailedFeatures);
	if (FParse::Param(FCommandLine::Get(), TEXT("CcgsSelfTest")))
	{
		GetWorldTimerManager().SetTimer(SelfTestTimer, this, &ThisClass::RunSelfTest, 3.0f, false);
	}
}

void A__N__GameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	if (bExperienceReady && Experience)
	{
		if (A__N__PlayerController* P = Cast<A__N__PlayerController>(NewPlayer))
		{
			P->ClientApplyExperience(Experience);
		}
	}
}

void A__N__GameMode::HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer)
{
	if (!bExperienceReady)
	{
		WaitingPlayers.Add(NewPlayer);
		return;
	}
	Super::HandleStartingNewPlayer_Implementation(NewPlayer);
}

void A__N__GameMode::RunSelfTest()
{
	APlayerController* PC0 = GetWorld()->GetFirstPlayerController();
	I__N__SelfTestPawn* Check = PC0 ? Cast<I__N__SelfTestPawn>(PC0->GetPawn()) : nullptr;
	if (!Check)
	{
		FinishSelfTest();
		return;
	}
	Check->BeginSelfTest();
	GetWorldTimerManager().SetTimer(SelfTestTimer, FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		APlayerController* PC1 = GetWorld()->GetFirstPlayerController();
		I__N__SelfTestPawn* C = PC1 ? Cast<I__N__SelfTestPawn>(PC1->GetPawn()) : nullptr;
		FString Detail = TEXT("pawn lost");
		bPawnCheckOk = C && C->EndSelfTest(Detail);
		PawnCheck = Detail.Replace(TEXT(" "), TEXT("_"));
		FinishSelfTest();
	}), Check->SelfTestSeconds(), false);
}

void A__N__GameMode::FinishSelfTest()
{
	U__N__FxSubsystem* Fx = GetGameInstance()->GetSubsystem<U__N__FxSubsystem>();
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	const FVector Where = Pawn ? Pawn->GetActorLocation() + FVector(150.f, 0.f, 0.f) : FVector::ZeroVector;
	const TArray<FName> Active = Experience ? Experience->ActiveGenres() : TArray<FName>();
	int32 Fired = 0, Found = 0, LoopsOk = 0;
	if (Fx)
	{
		for (const FName Event : Fx->EventSet(Active))
		{
			const F__N__FxEventDef* Def = Fx->FindEvent(Event);
			if (Def->Sync == E__N__FxSync::StateChange)
			{
				continue;  // music: the experience switched it already (CCGS_MUSIC)
			}
			++Fired;
			if (Def->Sync == E__N__FxSync::LoopBound)
			{
				const int32 H = Fx->StartLoop(this, Event, TEXT("default"), Pawn ? Pawn->GetRootComponent() : nullptr);
				Found += H != 0 ? 1 : 0;
				LoopsOk += H != 0 ? 1 : 0;
				Fx->StopLoop(H);
				continue;
			}
			const F__N__FxResult R = Fx->PlayFx(this, Event, Def->bSurfaceDependent ? FName(TEXT("metal")) : NAME_None, Where, FRotator::ZeroRotator);
			Found += (R.bFound && R.bVfx && R.bSfx) ? 1 : 0;
		}
	}
	const TArray<FString> Problems = Fx ? Fx->Validate(true) : TArray<FString>{TEXT("no FX subsystem")};
	const bool bMenu = Experience && Experience->bIsMenu;
	const bool bPawnOk = Experience && (bMenu || (Pawn && Pawn->GetClass() == DefaultPawnClass && DefaultPawnClass != ASpectatorPawn::StaticClass()));
	const bool bFeatureOk = bMenu || (PC && PC->FindComponentByClass<U__N__GenreFeatureComponent>() != nullptr);
	const bool bPass = bPawnOk && bFeatureOk && bPawnCheckOk && Fired == Found && Problems.Num() == 0 && FailedFeatures == 0;
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_SELFTEST %s genre=%s pawn=%s feature_component=%d fx_fired=%d fx_found=%d loops=%d events=%d slots=%d problems=%d features_failed=%d music=%s pawn_check=%s%s"),
		bPass ? TEXT("PASS") : TEXT("FAIL"), Experience ? *Experience->GenreId.ToString() : TEXT("none"), *GetNameSafe(Pawn), bFeatureOk ? 1 : 0,
		Fired, Found, LoopsOk, Fx ? Fx->NumEvents() : 0, Fx ? Fx->NumSlots() : 0, Problems.Num(), FailedFeatures,
		Fx ? *Fx->GetMusicState().ToString() : TEXT("none"), bPawnCheckOk ? TEXT("ok:") : TEXT("FAIL:"), *PawnCheck);
	for (int32 i = 0; i < FMath::Min(Problems.Num(), 40); ++i)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_SELFTEST problem: %s"), *Problems[i]);
	}
	FTimerHandle Quit;
	GetWorldTimerManager().SetTimer(Quit, FTimerDelegate::CreateLambda([]() { FPlatformMisc::RequestExit(false); }), 1.5f, false);
}
