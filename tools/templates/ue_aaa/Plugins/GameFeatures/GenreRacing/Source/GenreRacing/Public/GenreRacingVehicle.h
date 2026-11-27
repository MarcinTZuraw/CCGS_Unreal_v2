#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "ChaosVehicleWheel.h"
#include "InputActionValue.h"
#include "__N__HudInfo.h"
#include "__N__SelfTestPawn.h"
#include "GenreRacingVehicle.generated.h"

class USpringArmComponent;
class UCameraComponent;
class U__N__GenreFeatureComponent;

UCLASS()
class GENRERACING_API UGenreRacingWheelFront : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UGenreRacingWheelFront();
};

UCLASS()
class GENRERACING_API UGenreRacingWheelRear : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UGenreRacingWheelRear();
};

/** racing pawn: Chaos wheeled vehicle with 4 wheels (ChaosVehiclesPlugin) on the own procedural mesh
 *  /GenreRacing/Vehicle/SK_GenreRacingCar (wlasny_PP); chase and bumper camera; engine / skid loops. */
UCLASS()
class GENRERACING_API AGenreRacingVehicle : public AWheeledVehiclePawn, public I__N__HudInfo, public I__N__SelfTestPawn
{
	GENERATED_BODY()

public:
	AGenreRacingVehicle();
	virtual void PostInitializeComponents() override;
	virtual void PreInitializeComponents() override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;
	/** -CcgsSelfTest: full throttle for SelfTestSeconds(), then the car must have moved forward and be at speed. */
	virtual void BeginSelfTest() override;
	virtual bool EndSelfTest(FString& OutDetail) override;

	/** Applies the vehicle mesh (soft path) and rebuilds the Chaos vehicle. False when the mesh is missing. */
	bool ApplyVehicleMesh();
	void SetThrottle(float V);
	float GetSpeedKmh() const;
	bool IsChaseCamera() const { return bChase; }
	void ToggleCamera();

	UPROPERTY(EditAnywhere, Category = "Vehicle") TSoftObjectPtr<USkeletalMesh> VehicleMesh = TSoftObjectPtr<USkeletalMesh>(FSoftObjectPath(TEXT("/GenreRacing/Vehicle/SK_GenreRacingCar.SK_GenreRacingCar")));
	UPROPERTY(EditAnywhere, Category = "Race") int32 Laps = 3;

protected:
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

private:
	void Throttle(const FInputActionValue& V);
	void Brake(const FInputActionValue& V);
	void Steer(const FInputActionValue& V);
	void HandbrakeOn(const FInputActionValue& V);
	void HandbrakeOff(const FInputActionValue& V);
	void ResetVehicle(const FInputActionValue& V);
	void CameraToggle(const FInputActionValue& V) { ToggleCamera(); }
	UFUNCTION() void OnHit(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, FVector Impulse, const FHitResult& Hit);

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> ChaseArm;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> ChaseCamera;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> BumperCamera;
	UPROPERTY() TObjectPtr<U__N__GenreFeatureComponent> Feature;
	bool bChase = true;
	bool bHandbrake = false;
	int32 EngineLoop = 0;
	int32 SkidLoop = 0;
	double LastCollisionFx = -10.0;
	bool bSelfTestDrive = false;
	FVector SelfTestStart = FVector::ZeroVector;
};
