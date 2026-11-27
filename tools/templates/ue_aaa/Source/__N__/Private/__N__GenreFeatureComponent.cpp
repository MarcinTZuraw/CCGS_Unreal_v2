#include "__N__GenreFeatureComponent.h"
#include "__N__HudWidget.h"
#include "__N__Input.h"
#include "__N__Log.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Blueprint/UserWidget.h"

U__N__GenreFeatureComponent::U__N__GenreFeatureComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 0.05f;
}

UInputAction* U__N__GenreFeatureComponent::AddAction(FName Name, EInputActionValueType Type)
{
	UInputAction* A = F__N__Input::Action(this, Name, Type);
	Actions.Add(Name, A);
	return A;
}

UInputAction* U__N__GenreFeatureComponent::AddButton(FName Name, std::initializer_list<FKey> Keys)
{
	UInputAction* A = AddAction(Name, EInputActionValueType::Boolean);
	for (const FKey& K : Keys)
	{
		F__N__Input::Key(Context, A, K);
	}
	return A;
}

UInputAction* U__N__GenreFeatureComponent::AddMove(FName Name)
{
	UInputAction* A = AddAction(Name, EInputActionValueType::Axis2D);
	F__N__Input::WASD(Context, A);
	return A;
}

UInputAction* U__N__GenreFeatureComponent::AddLook(FName Name)
{
	UInputAction* A = AddAction(Name, EInputActionValueType::Axis2D);
	F__N__Input::Key(Context, A, EKeys::Mouse2D);
	F__N__Input::Key(Context, A, EKeys::Gamepad_Right2D);
	return A;
}

void U__N__GenreFeatureComponent::EnsureInput()
{
	if (Context)
	{
		return;
	}
	Context = NewObject<UInputMappingContext>(this, FName(*FString::Printf(TEXT("IMC_%s"), *GetGenreId().ToString())));
	BuildInput();
}

UInputAction* U__N__GenreFeatureComponent::Action(FName Name) const
{
	const TObjectPtr<UInputAction>* A = Actions.Find(Name);
	return A ? A->Get() : nullptr;
}

bool U__N__GenreFeatureComponent::HasFullBindings(TArray<FString>& OutMissing) const
{
	for (const TPair<FName, TObjectPtr<UInputAction>>& It : Actions)
	{
		bool bKbm = false, bPad = false;
		if (Context)
		{
			for (const FEnhancedActionKeyMapping& M : Context->GetMappings())
			{
				if (M.Action == It.Value)
				{
					(M.Key.IsGamepadKey() ? bPad : bKbm) = true;
				}
			}
		}
		if (!bKbm) { OutMissing.Add(It.Key.ToString() + TEXT(" (keyboard/mouse)")); }
		if (!bPad) { OutMissing.Add(It.Key.ToString() + TEXT(" (gamepad)")); }
	}
	return OutMissing.Num() == 0;
}

void U__N__GenreFeatureComponent::BeginPlay()
{
	Super::BeginPlay();
	EnsureInput();
	APlayerController* PC = Cast<APlayerController>(GetOwner());
	if (!PC)
	{
		if (APawn* P = Cast<APawn>(GetOwner()))
		{
			PC = Cast<APlayerController>(P->GetController());
		}
	}
	if (PC && PC->IsLocalController())
	{
		F__N__Input::AddContext(PC, Context, 0);
		bContextAdded = true;
		Hud = CreateWidget<U__N__HudWidget>(PC, U__N__HudWidget::StaticClass());
		if (Hud)
		{
			Hud->SetKeys(HudKeys(), HudLabels());
			Hud->AddToViewport(1);
		}
	}
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_GENRE_FEATURE genre=%s owner=%s actions=%d hud=%d"), *GetGenreId().ToString(), *GetNameSafe(GetOwner()), Actions.Num(), Hud ? 1 : 0);
}

void U__N__GenreFeatureComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Hud)
	{
		Hud->RemoveFromParent();
		Hud = nullptr;
	}
	Super::EndPlay(Reason);
}

TMap<FName, FText> U__N__GenreFeatureComponent::GatherHudValues() const
{
	TMap<FName, FText> Out;
	const AActor* Owner = GetOwner();
	const APawn* Pawn = Cast<APawn>(Owner);
	if (const AController* C = Cast<AController>(Owner))
	{
		Pawn = C->GetPawn();
	}
	if (!Pawn)
	{
		return Out;
	}
	if (const I__N__HudInfo* Info = Cast<I__N__HudInfo>(Pawn))
	{
		Info->GetHudValues(Out);
	}
	for (const UActorComponent* Comp : Pawn->GetComponents())
	{
		if (const I__N__HudInfo* Info = Cast<I__N__HudInfo>(Comp))
		{
			Info->GetHudValues(Out);
		}
	}
	return Out;
}

void U__N__GenreFeatureComponent::RefreshHud()
{
	if (Hud)
	{
		Hud->SetValues(GatherHudValues());
	}
}

void U__N__GenreFeatureComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	RefreshHud();
}

U__N__GenreFeatureComponent* U__N__GenreFeatureComponent::FindOrCreateFor(APawn* Pawn, TSubclassOf<U__N__GenreFeatureComponent> Class)
{
	if (!Pawn || !*Class)
	{
		return nullptr;
	}
	if (AController* C = Pawn->GetController())
	{
		if (U__N__GenreFeatureComponent* F = Cast<U__N__GenreFeatureComponent>(C->FindComponentByClass(Class)))
		{
			F->EnsureInput();
			return F;
		}
	}
	if (U__N__GenreFeatureComponent* F = Cast<U__N__GenreFeatureComponent>(Pawn->FindComponentByClass(Class)))
	{
		F->EnsureInput();
		return F;
	}
	UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_GENRE_FEATURE %s: no %s from the GameFeatureData on the controller; creating it on the pawn"),
		*Pawn->GetName(), *Class->GetName());
	U__N__GenreFeatureComponent* F = NewObject<U__N__GenreFeatureComponent>(Pawn, Class);
	F->RegisterComponent();
	F->EnsureInput();
	return F;
}
