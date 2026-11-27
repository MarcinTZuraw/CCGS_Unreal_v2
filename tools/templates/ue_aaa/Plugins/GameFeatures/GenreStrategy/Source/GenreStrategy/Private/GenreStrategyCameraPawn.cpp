#include "GenreStrategyCameraPawn.h"
#include "GenreStrategyFeature.h"
#include "GenreStrategySelection.h"
#include "GenreStrategyUnit.h"
#include "__N__FxSubsystem.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/PlayerController.h"
#include "EnhancedInputComponent.h"
#include "EngineUtils.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Components/GameFrameworkComponentManager.h"

#define LOCTEXT_NAMESPACE "GenreStrategy"

AGenreStrategyCameraPawn::AGenreStrategyCameraPawn()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
	Arm->SetupAttachment(Root);
	Arm->TargetArmLength = 2000.f;
	Arm->SetRelativeRotation(FRotator(-60.f, 0.f, 0.f));
	Arm->bDoCollisionTest = false;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Arm);
}

void AGenreStrategyCameraPawn::PreInitializeComponents()
{
	Super::PreInitializeComponents();
	UGameFrameworkComponentManager::AddGameFrameworkComponentReceiver(this);
}

void AGenreStrategyCameraPawn::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameFrameworkComponentManager::RemoveGameFrameworkComponentReceiver(this);
	Super::EndPlay(Reason);
}

void AGenreStrategyCameraPawn::Fx(FName Event, const FVector& Where) const
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (U__N__FxSubsystem* F = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			F->PlayFx(this, Event, TEXT("dirt"), Where, FRotator::ZeroRotator);
		}
	}
}

void AGenreStrategyCameraPawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	Feature = U__N__GenreFeatureComponent::FindOrCreateFor(this, UGenreStrategyFeature::StaticClass());
	if (!Input || !Feature)
	{
		return;
	}
	U__N__GenreFeatureComponent* F = Feature;
	Input->BindAction(F->Action(TEXT("IA_CameraPan")), ETriggerEvent::Triggered, this, &ThisClass::Pan);
	Input->BindAction(F->Action(TEXT("IA_CameraZoom")), ETriggerEvent::Triggered, this, &ThisClass::Zoom);
	Input->BindAction(F->Action(TEXT("IA_CameraRotate")), ETriggerEvent::Triggered, this, &ThisClass::Rotate);
	Input->BindAction(F->Action(TEXT("IA_Select")), ETriggerEvent::Started, this, &ThisClass::Select);
	Input->BindAction(F->Action(TEXT("IA_SelectBox")), ETriggerEvent::Started, this, &ThisClass::BoxStart);
	Input->BindAction(F->Action(TEXT("IA_SelectBox")), ETriggerEvent::Completed, this, &ThisClass::BoxEnd);
	Input->BindAction(F->Action(TEXT("IA_Command")), ETriggerEvent::Started, this, &ThisClass::Command);
	Input->BindAction(F->Action(TEXT("IA_Cancel")), ETriggerEvent::Started, this, &ThisClass::Cancel);
}

FVector AGenreStrategyCameraPawn::ClampToBounds(const FVector& L) const
{
	return FVector(FMath::Clamp(L.X, MapBounds.Min.X, MapBounds.Max.X), FMath::Clamp(L.Y, MapBounds.Min.Y, MapBounds.Max.Y), L.Z);
}

void AGenreStrategyCameraPawn::Pan(const FInputActionValue& V)
{
	const FVector2D In = V.Get<FVector2D>();
	const FRotator Yaw(0.f, GetActorRotation().Yaw, 0.f);
	const FVector Delta = (FRotationMatrix(Yaw).GetUnitAxis(EAxis::X) * In.Y + FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y) * In.X) * PanSpeed * GetWorld()->GetDeltaSeconds();
	SetActorLocation(ClampToBounds(GetActorLocation() + Delta));
}

void AGenreStrategyCameraPawn::Zoom(const FInputActionValue& V)
{
	Arm->TargetArmLength = FMath::Clamp(Arm->TargetArmLength - V.Get<float>() * 200.f, MinArm, MaxArm);
}

void AGenreStrategyCameraPawn::Rotate(const FInputActionValue& V)
{
	AddActorWorldRotation(FRotator(0.f, V.Get<float>() * 90.f * GetWorld()->GetDeltaSeconds(), 0.f));
}

void AGenreStrategyCameraPawn::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	APlayerController* PC = Cast<APlayerController>(GetController());
	float MX, MY;
	int32 SX, SY;
	if (!PC || !PC->GetMousePosition(MX, MY))
	{
		return;
	}
	PC->GetViewportSize(SX, SY);
	FVector2D Edge(0.f, 0.f);
	if (MX <= EdgeScrollPixels) { Edge.X = -1.f; } else if (MX >= SX - EdgeScrollPixels) { Edge.X = 1.f; }
	if (MY <= EdgeScrollPixels) { Edge.Y = 1.f; } else if (MY >= SY - EdgeScrollPixels) { Edge.Y = -1.f; }
	if (!Edge.IsZero())
	{
		Pan(FInputActionValue(Edge));
	}
}

bool AGenreStrategyCameraPawn::CursorGround(FHitResult& Hit) const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	return PC && PC->GetHitResultUnderCursor(ECC_Visibility, false, Hit);
}

void AGenreStrategyCameraPawn::Select(const FInputActionValue& V)
{
	UGenreStrategySelection* S = GetWorld()->GetSubsystem<UGenreStrategySelection>();
	FHitResult Hit;
	if (S && CursorGround(Hit))
	{
		if (AGenreStrategyUnit* U = Cast<AGenreStrategyUnit>(Hit.GetActor()))
		{
			S->SelectOnly(U);
			Fx(TEXT("unit_select"), U->GetActorLocation());
		}
	}
}

void AGenreStrategyCameraPawn::BoxStart(const FInputActionValue& V)
{
	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		float X, Y;
		PC->GetMousePosition(X, Y);
		BoxFrom = FVector2D(X, Y);
	}
}

void AGenreStrategyCameraPawn::BoxEnd(const FInputActionValue& V)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	UGenreStrategySelection* S = GetWorld()->GetSubsystem<UGenreStrategySelection>();
	float X, Y;
	if (!PC || !S || !PC->GetMousePosition(X, Y) || FVector2D::Distance(BoxFrom, FVector2D(X, Y)) < 8.f)
	{
		return;  // a click, not a box
	}
	TArray<AGenreStrategyUnit*> Units;
	TArray<FVector2D> Screen;
	for (TActorIterator<AGenreStrategyUnit> It(GetWorld()); It; ++It)
	{
		FVector2D P;
		if (PC->ProjectWorldLocationToScreen(It->GetActorLocation(), P))
		{
			Units.Add(*It);
			Screen.Add(P);
		}
	}
	TArray<AGenreStrategyUnit*> Picked;
	for (const int32 i : UGenreStrategySelection::InRect(Screen, BoxFrom, FVector2D(X, Y)))
	{
		Picked.Add(Units[i]);
	}
	S->SelectMany(Picked);
	if (Picked.Num() > 0)
	{
		Fx(TEXT("unit_select"), Picked[0]->GetActorLocation());
	}
}

void AGenreStrategyCameraPawn::Command(const FInputActionValue& V)
{
	UGenreStrategySelection* S = GetWorld()->GetSubsystem<UGenreStrategySelection>();
	FHitResult Hit;
	if (!S || !CursorGround(Hit))
	{
		return;
	}
	if (S->NumSelected() > 0)
	{
		S->CommandMove(Hit.ImpactPoint);
		Fx(TEXT("unit_order"), Hit.ImpactPoint);
		return;
	}
	// nothing selected: grid placement of a building block
	const FIntPoint Cell(FMath::FloorToInt(Hit.ImpactPoint.X / GridCell), FMath::FloorToInt(Hit.ImpactPoint.Y / GridCell));
	const FIntRect Bounds(FMath::FloorToInt(MapBounds.Min.X / GridCell), FMath::FloorToInt(MapBounds.Min.Y / GridCell),
		FMath::FloorToInt(MapBounds.Max.X / GridCell), FMath::FloorToInt(MapBounds.Max.Y / GridCell));
	if (UGenreStrategySelection::IsPlacementValid(Cell, FIntPoint(2, 2), Occupied, Bounds))
	{
		for (int32 dx = 0; dx < 2; ++dx) { for (int32 dy = 0; dy < 2; ++dy) { Occupied.Add(Cell + FIntPoint(dx, dy)); } }
		Fx(TEXT("build_place"), FVector((Cell.X + 1) * GridCell, (Cell.Y + 1) * GridCell, Hit.ImpactPoint.Z));
		Fx(TEXT("build_complete"), Hit.ImpactPoint);
	}
	else
	{
		Fx(TEXT("ui_error"), Hit.ImpactPoint);
	}
}

void AGenreStrategyCameraPawn::Cancel(const FInputActionValue& V)
{
	if (UGenreStrategySelection* S = GetWorld()->GetSubsystem<UGenreStrategySelection>())
	{
		S->Clear();
	}
}

void AGenreStrategyCameraPawn::GetHudValues(TMap<FName, FText>& Out) const
{
	const UGenreStrategySelection* S = GetWorld() ? GetWorld()->GetSubsystem<UGenreStrategySelection>() : nullptr;
	Out.Add(TEXT("resources"), FText::AsNumber(S ? S->GetResources() : 0));
	Out.Add(TEXT("selected"), FText::AsNumber(S ? S->NumSelected() : 0));
	Out.Add(TEXT("minimap"), FText::FromString(FString::Printf(TEXT("[%.0f, %.0f]"), GetActorLocation().X / 100.f, GetActorLocation().Y / 100.f)));
}

#undef LOCTEXT_NAMESPACE
