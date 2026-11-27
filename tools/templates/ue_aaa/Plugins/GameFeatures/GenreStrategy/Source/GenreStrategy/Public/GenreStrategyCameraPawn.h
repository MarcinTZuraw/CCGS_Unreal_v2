#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "InputActionValue.h"
#include "__N__HudInfo.h"
#include "GenreStrategyCameraPawn.generated.h"

class USpringArmComponent;
class UCameraComponent;
class U__N__GenreFeatureComponent;

/** RTS camera pawn (no character): keyboard pan, edge scroll, zoom, rotate, map bounds; top-down perspective camera.
 *  Click / box selection, move orders, grid placement preview. */
UCLASS()
class GENRESTRATEGY_API AGenreStrategyCameraPawn : public APawn, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	AGenreStrategyCameraPawn();
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;
	virtual void PreInitializeComponents() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	UPROPERTY(EditAnywhere, Category = "Camera") float PanSpeed = 2000.f;
	UPROPERTY(EditAnywhere, Category = "Camera") float EdgeScrollPixels = 8.f;
	UPROPERTY(EditAnywhere, Category = "Camera") float MinArm = 600.f;
	UPROPERTY(EditAnywhere, Category = "Camera") float MaxArm = 4000.f;
	UPROPERTY(EditAnywhere, Category = "Camera") FBox2D MapBounds = FBox2D(FVector2D(-5000.f, -5000.f), FVector2D(5000.f, 5000.f));
	UPROPERTY(EditAnywhere, Category = "Build") float GridCell = 200.f;

	/** Clamps a location to the map bounds. */
	FVector ClampToBounds(const FVector& L) const;

protected:
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

private:
	void Pan(const FInputActionValue& V);
	void Zoom(const FInputActionValue& V);
	void Rotate(const FInputActionValue& V);
	void Select(const FInputActionValue& V);
	void BoxStart(const FInputActionValue& V);
	void BoxEnd(const FInputActionValue& V);
	void Command(const FInputActionValue& V);
	void Cancel(const FInputActionValue& V);
	bool CursorGround(FHitResult& Hit) const;
	void Fx(FName Event, const FVector& Where) const;

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Arm;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<U__N__GenreFeatureComponent> Feature;
	FVector2D BoxFrom = FVector2D::ZeroVector;
	TSet<FIntPoint> Occupied;
};
