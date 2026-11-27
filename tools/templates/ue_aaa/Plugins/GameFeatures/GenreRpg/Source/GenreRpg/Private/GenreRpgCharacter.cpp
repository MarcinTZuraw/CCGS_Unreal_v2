#include "GenreRpgCharacter.h"
#include "GenreRpgFeature.h"
#include "GenreRpgComponents.h"
#include "GenreRpgNpc.h"
#include "__N__SaveSubsystem.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "EnhancedInputComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/GameInstance.h"

#define LOCTEXT_NAMESPACE "GenreRpg"

AGenreRpgCharacter::AGenreRpgCharacter()
{
	GenreId = TEXT("rpg");
	FeatureClass = UGenreRpgFeature::StaticClass();
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(RootComponent);
	Boom->TargetArmLength = 450.f;
	Boom->bUsePawnControlRotation = true;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom);
	Stats = CreateDefaultSubobject<UGenreRpgStatsComponent>(TEXT("Stats"));
	Inventory = CreateDefaultSubobject<UGenreRpgInventoryComponent>(TEXT("Inventory"));
	Quests = CreateDefaultSubobject<UGenreRpgQuestComponent>(TEXT("Quests"));
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
}

void AGenreRpgCharacter::BeginPlay()
{
	Super::BeginPlay();
	LoadProgress();
}

void AGenreRpgCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* F)
{
	BindMoveLookJump(Input, F);
	Input->BindAction(F->Action(TEXT("IA_Interact")), ETriggerEvent::Started, this, &ThisClass::Interact);
	Input->BindAction(F->Action(TEXT("IA_Inventory")), ETriggerEvent::Started, this, &ThisClass::ToggleInventory);
	Input->BindAction(F->Action(TEXT("IA_QuestLog")), ETriggerEvent::Started, this, &ThisClass::ToggleQuestLog);
	Input->BindAction(F->Action(TEXT("IA_Pause")), ETriggerEvent::Started, this, &ThisClass::TogglePause);
}

void AGenreRpgCharacter::Interact(const FInputActionValue& V)
{
	for (TActorIterator<AGenreRpgNpc> It(GetWorld()); It; ++It)
	{
		if (FVector::Dist(It->GetActorLocation(), GetActorLocation()) > 300.f)
		{
			continue;
		}
		const bool bHasItem = Inventory->Count(It->QuestItem) > 0;
		if (Quests->StateOf(It->QuestId) == EGenreRpgQuestState::NotStarted)
		{
			Quests->Start(It->QuestId);
		}
		else if (bHasItem && Quests->Complete(It->QuestId))
		{
			Stats->AddXp(150);
		}
		Dialogue = It->GetLine(Quests->StateOf(It->QuestId) == EGenreRpgQuestState::Completed);
		FireFx(TEXT("ui_confirm"), GetActorLocation());
		SaveProgress();
		return;
	}
	// pickups in the map carry the tag Pickup and an item id as their second tag
	TArray<AActor*> Found;
	UGameplayStatics::GetAllActorsWithTag(this, TEXT("Pickup"), Found);
	for (AActor* A : Found)
	{
		if (FVector::Dist(A->GetActorLocation(), GetActorLocation()) < 200.f && A->Tags.Num() > 1 && Inventory->Add(A->Tags[1]))
		{
			Stats->AddXp(40);
			Inventory->Equip(A->Tags[1]);
			A->Destroy();
			return;
		}
	}
}

void AGenreRpgCharacter::ToggleInventory(const FInputActionValue& V) { bShowInventory = !bShowInventory; FireFx(TEXT("ui_click"), GetActorLocation()); }
void AGenreRpgCharacter::ToggleQuestLog(const FInputActionValue& V) { FireFx(TEXT("quest_update"), GetActorLocation()); }

void AGenreRpgCharacter::TogglePause(const FInputActionValue& V)
{
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->SetPause(!PC->IsPaused());
	}
}

bool AGenreRpgCharacter::SaveProgress()
{
	U__N__SaveSubsystem* S = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__SaveSubsystem>() : nullptr;
	return S && S->Save(TEXT("rpg_stats"), Stats) && S->Save(TEXT("rpg_quests"), Quests) && S->Save(TEXT("rpg_inventory"), Inventory);
}

bool AGenreRpgCharacter::LoadProgress()
{
	U__N__SaveSubsystem* S = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__SaveSubsystem>() : nullptr;
	return S && S->Load(TEXT("rpg_stats"), Stats) && S->Load(TEXT("rpg_quests"), Quests) && S->Load(TEXT("rpg_inventory"), Inventory);
}

void AGenreRpgCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("dialogue"), Dialogue.IsEmpty() ? FText::FromString(TEXT("-")) : Dialogue);
	if (bShowInventory)
	{
		Out.Add(TEXT("dialogue"), FText::FromString(FString::JoinBy(Inventory->Items, TEXT(", "), [](FName N) { return N.ToString(); })));
	}
}

#undef LOCTEXT_NAMESPACE
