#include "GenreActionAdventureActors.h"
#include "GenreActionAdventureFeature.h"
#include "__N__FxSubsystem.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystemGlobals.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "GenreActionAdventure"

namespace GenreAdventure
{
	void Fx(const AActor* A, FName Event, FName Surface)
	{
		UGameInstance* GI = A && A->GetWorld() ? A->GetWorld()->GetGameInstance() : nullptr;
		if (U__N__FxSubsystem* F = GI ? GI->GetSubsystem<U__N__FxSubsystem>() : nullptr)
		{
			F->PlayFx(A, Event, Surface, A->GetActorLocation(), A->GetActorRotation());
		}
	}
}

void UGenreActionAdventureAbilities::Grant(FGameplayTag Tag)
{
	Granted.AddTag(Tag);
	if (UAbilitySystemComponent* ASC = UAbilitySystemGlobals::GetAbilitySystemComponentFromActor(GetOwner()))
	{
		ASC->AddLooseGameplayTag(Tag);
	}
	GenreAdventure::Fx(GetOwner(), TEXT("ability_cast"), NAME_None);
}

AGenreActionAdventureInteractable::AGenreActionAdventureInteractable()
{
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded()) { Mesh->SetStaticMesh(Cube.Object); }
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Mesh->SetGenerateOverlapEvents(true);
	Tags.Add(TEXT("Interactable"));
}

void AGenreActionAdventureInteractable::Fx(FName Event, FName Surface) const
{
	GenreAdventure::Fx(this, Event, Surface);
}

AGenreActionAdventureDoor::AGenreActionAdventureDoor()
{
	Prompt = LOCTEXT("Door", "Door");
	Mesh->SetRelativeScale3D(FVector(0.3f, 2.f, 3.f));
}

void AGenreActionAdventureDoor::SetOpen(bool bInOpen)
{
	if (!bHasClosed)
	{
		ClosedLocation = GetActorLocation();
		bHasClosed = true;
	}
	if (bOpen == bInOpen)
	{
		return;
	}
	bOpen = bInOpen;
	SetActorLocation(ClosedLocation + (bOpen ? FVector(0.f, 0.f, -290.f) : FVector::ZeroVector));
	SetActorEnableCollision(!bOpen);
	if (bOpen) { Fx(TEXT("door_open"), TEXT("stone")); }
}

AGenreActionAdventureGate::AGenreActionAdventureGate()
{
	Prompt = LOCTEXT("Gate", "Sealed gate");
	RequiredTag = TAG_GenreActionAdventure_Ability_Gate;
}

bool AGenreActionAdventureGate::CanOpen(const FGameplayTagContainer& Granted, const FGameplayTag& Required)
{
	return !Required.IsValid() || Granted.HasTag(Required);
}

void AGenreActionAdventureGate::Interact(AActor* User)
{
	FGameplayTagContainer Have;
	if (const UGenreActionAdventureAbilities* A = User ? User->FindComponentByClass<UGenreActionAdventureAbilities>() : nullptr)
	{
		Have = A->Granted;
	}
	if (UAbilitySystemComponent* ASC = UAbilitySystemGlobals::GetAbilitySystemComponentFromActor(User))
	{
		FGameplayTagContainer Owned;
		ASC->GetOwnedGameplayTags(Owned);
		Have.AppendTags(Owned);
	}
	if (CanOpen(Have, RequiredTag))
	{
		SetOpen(true);
	}
	else
	{
		Fx(TEXT("ui_error"));
	}
}

AGenreActionAdventureShrine::AGenreActionAdventureShrine()
{
	Prompt = LOCTEXT("Shrine", "Shrine: receive ability");
	GrantTag = TAG_GenreActionAdventure_Ability_Gate;
	Mesh->SetRelativeScale3D(FVector(1.f, 1.f, 0.5f));
}

void AGenreActionAdventureShrine::Interact(AActor* User)
{
	if (UGenreActionAdventureAbilities* A = User ? User->FindComponentByClass<UGenreActionAdventureAbilities>() : nullptr)
	{
		A->Grant(GrantTag);
	}
}

AGenreActionAdventureSwitch::AGenreActionAdventureSwitch()
{
	Prompt = LOCTEXT("Switch", "Lever");
	Mesh->SetRelativeScale3D(FVector(0.3f, 0.3f, 1.f));
}

void AGenreActionAdventureSwitch::Toggle()
{
	bOn = !bOn;
	Fx(TEXT("ui_click"));
	bool bOpened = false;
	for (AGenreActionAdventureDoor* D : Doors)
	{
		if (D)
		{
			D->SetOpen(!D->IsOpen());
			bOpened |= D->IsOpen();
		}
	}
	if (bOpened) { Fx(TEXT("puzzle_solve")); }
}

AGenreActionAdventureSecret::AGenreActionAdventureSecret()
{
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	RootComponent = Trigger;
	Trigger->SetBoxExtent(FVector(150.f));
	Trigger->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnOverlap);
}

void AGenreActionAdventureSecret::OnOverlap(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (!bFound && Cast<APawn>(Other))
	{
		bFound = true;
		GenreAdventure::Fx(this, TEXT("secret_found"), NAME_None);
	}
}

#undef LOCTEXT_NAMESPACE
