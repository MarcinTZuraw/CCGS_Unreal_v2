#include "GenreRacingVehicle.h"
#include "GenreRacingFeature.h"
#include "GenreRacingRace.h"
#include "GenreRacingCheckpoint.h"
#include "__N__FxSubsystem.h"
#include "__N__Log.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "EnhancedInputComponent.h"
#include "EngineUtils.h"
#include "Engine/GameInstance.h"
#include "Components/GameFrameworkComponentManager.h"
#include "Misc/PackageName.h"
#include "Engine/CollisionProfile.h"

#define LOCTEXT_NAMESPACE "GenreRacing"

UGenreRacingWheelFront::UGenreRacingWheelFront()
{
	AxleType = EAxleType::Front;
	WheelRadius = 35.f;
	WheelWidth = 25.f;
	bAffectedBySteering = true;
	MaxSteerAngle = 40.f;
	bAffectedByHandbrake = false;
	bAffectedByEngine = false;
}

UGenreRacingWheelRear::UGenreRacingWheelRear()
{
	AxleType = EAxleType::Rear;
	WheelRadius = 35.f;
	WheelWidth = 25.f;
	bAffectedBySteering = false;
	bAffectedByHandbrake = true;
	bAffectedByEngine = true;
	MaxHandBrakeTorque = 3000.f;
}

AGenreRacingVehicle::AGenreRacingVehicle()
{
	PrimaryActorTick.bCanEverTick = true;
	UChaosWheeledVehicleMovementComponent* M = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	M->ChassisHeight = 80.f;
	M->Mass = 1200.f;
	M->WheelSetups.SetNum(4);
	const TCHAR* Bones[] = {TEXT("wheel_fl"), TEXT("wheel_fr"), TEXT("wheel_rl"), TEXT("wheel_rr")};
	for (int32 i = 0; i < 4; ++i)
	{
		M->WheelSetups[i].WheelClass = i < 2 ? UGenreRacingWheelFront::StaticClass() : UGenreRacingWheelRear::StaticClass();
		M->WheelSetups[i].BoneName = Bones[i];
	}
	M->EngineSetup.MaxRPM = 6000.f;
	M->EngineSetup.MaxTorque = 600.f;
	FRichCurve* Torque = M->EngineSetup.TorqueCurve.GetRichCurve();
	Torque->Reset();
	Torque->AddKey(0.f, 400.f);
	Torque->AddKey(3000.f, 500.f);
	Torque->AddKey(6000.f, 400.f);

	ChaseArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("ChaseArm"));
	ChaseArm->SetupAttachment(GetMesh());
	ChaseArm->TargetArmLength = 650.f;
	ChaseArm->SocketOffset = FVector(0.f, 0.f, 180.f);
	ChaseArm->bEnableCameraLag = true;
	ChaseArm->bEnableCameraRotationLag = true;
	ChaseArm->bInheritPitch = false;
	ChaseArm->bInheritRoll = false;
	ChaseCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ChaseCamera"));
	ChaseCamera->SetupAttachment(ChaseArm);
	BumperCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("BumperCamera"));
	BumperCamera->SetupAttachment(GetMesh());
	BumperCamera->SetRelativeLocation(FVector(220.f, 0.f, 70.f));
	BumperCamera->SetAutoActivate(false);

	GetMesh()->SetCollisionProfileName(UCollisionProfile::Vehicle_ProfileName);
	GetMesh()->SetSimulatePhysics(true);
	GetMesh()->SetNotifyRigidBodyCollision(true);
	if (FPackageName::DoesPackageExist(VehicleMesh.ToSoftObjectPath().GetLongPackageName()))
	{
		GetMesh()->SetSkeletalMesh(VehicleMesh.LoadSynchronous());
	}
}

void AGenreRacingVehicle::PreInitializeComponents()
{
	Super::PreInitializeComponents();
	UGameFrameworkComponentManager::AddGameFrameworkComponentReceiver(this);
}

void AGenreRacingVehicle::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (U__N__FxSubsystem* Fx = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			Fx->StopLoop(EngineLoop);
			Fx->StopLoop(SkidLoop);
		}
	}
	UGameFrameworkComponentManager::RemoveGameFrameworkComponentReceiver(this);
	Super::EndPlay(Reason);
}

bool AGenreRacingVehicle::ApplyVehicleMesh()
{
	USkeletalMesh* SK = VehicleMesh.LoadSynchronous();
	if (!SK)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("GenreRacing: vehicle mesh %s missing (run Scripts/ccgs_aaa_setup.py)"), *VehicleMesh.ToString());
		return false;
	}
	if (GetMesh()->GetSkeletalMeshAsset() != SK)
	{
		GetMesh()->SetSkeletalMesh(SK);
	}
	GetMesh()->SetSimulatePhysics(true);
	GetVehicleMovement()->RecreatePhysicsState();
	return true;
}

void AGenreRacingVehicle::PostInitializeComponents()
{
	Super::PostInitializeComponents();
	ApplyVehicleMesh();
	GetMesh()->OnComponentHit.AddDynamic(this, &ThisClass::OnHit);
}

void AGenreRacingVehicle::BeginPlay()
{
	Super::BeginPlay();
	int32 Gates = 0;
	for (TActorIterator<AGenreRacingCheckpoint> It(GetWorld()); It; ++It) { ++Gates; }
	if (UGenreRacingRace* R = GetWorld()->GetSubsystem<UGenreRacingRace>())
	{
		R->Setup(FMath::Max(Gates, 1), Laps, GetWorld()->GetTimeSeconds());
	}
	if (UGameInstance* GI = GetGameInstance())
	{
		if (U__N__FxSubsystem* Fx = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			EngineLoop = Fx->StartLoop(this, TEXT("vehicle_engine"), NAME_None, GetMesh());
		}
	}
}

void AGenreRacingVehicle::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	Feature = U__N__GenreFeatureComponent::FindOrCreateFor(this, UGenreRacingFeature::StaticClass());
	if (!Input || !Feature)
	{
		return;
	}
	U__N__GenreFeatureComponent* F = Feature;
	Input->BindAction(F->Action(TEXT("IA_Throttle")), ETriggerEvent::Triggered, this, &ThisClass::Throttle);
	Input->BindAction(F->Action(TEXT("IA_Throttle")), ETriggerEvent::Completed, this, &ThisClass::Throttle);
	Input->BindAction(F->Action(TEXT("IA_Brake")), ETriggerEvent::Triggered, this, &ThisClass::Brake);
	Input->BindAction(F->Action(TEXT("IA_Brake")), ETriggerEvent::Completed, this, &ThisClass::Brake);
	Input->BindAction(F->Action(TEXT("IA_Steer")), ETriggerEvent::Triggered, this, &ThisClass::Steer);
	Input->BindAction(F->Action(TEXT("IA_Steer")), ETriggerEvent::Completed, this, &ThisClass::Steer);
	Input->BindAction(F->Action(TEXT("IA_Handbrake")), ETriggerEvent::Started, this, &ThisClass::HandbrakeOn);
	Input->BindAction(F->Action(TEXT("IA_Handbrake")), ETriggerEvent::Completed, this, &ThisClass::HandbrakeOff);
	Input->BindAction(F->Action(TEXT("IA_ResetVehicle")), ETriggerEvent::Started, this, &ThisClass::ResetVehicle);
	Input->BindAction(F->Action(TEXT("IA_CameraToggle")), ETriggerEvent::Started, this, &ThisClass::CameraToggle);
}

void AGenreRacingVehicle::SetThrottle(float V)
{
	const UGenreRacingRace* R = GetWorld() ? GetWorld()->GetSubsystem<UGenreRacingRace>() : nullptr;
	const bool bLocked = R && R->GetState() == EGenreRacingState::Countdown && R->GetCheckpoints() > 1;
	GetVehicleMovement()->SetThrottleInput(bLocked ? 0.f : V);
}

void AGenreRacingVehicle::Throttle(const FInputActionValue& V) { SetThrottle(V.Get<float>()); }
void AGenreRacingVehicle::Brake(const FInputActionValue& V) { GetVehicleMovement()->SetBrakeInput(V.Get<float>()); }
void AGenreRacingVehicle::Steer(const FInputActionValue& V) { GetVehicleMovement()->SetSteeringInput(V.Get<float>()); }
void AGenreRacingVehicle::HandbrakeOn(const FInputActionValue& V) { bHandbrake = true; GetVehicleMovement()->SetHandbrakeInput(true); }
void AGenreRacingVehicle::HandbrakeOff(const FInputActionValue& V) { bHandbrake = false; GetVehicleMovement()->SetHandbrakeInput(false); }

void AGenreRacingVehicle::ResetVehicle(const FInputActionValue& V)
{
	FTransform Where = GetActorTransform();
	if (const UGenreRacingRace* R = GetWorld()->GetSubsystem<UGenreRacingRace>())
	{
		for (TActorIterator<AGenreRacingCheckpoint> It(GetWorld()); It; ++It)
		{
			if (It->Index == R->LastCheckpoint())
			{
				Where = It->GetActorTransform();
			}
		}
	}
	GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	SetActorLocationAndRotation(Where.GetLocation() + FVector(0.f, 0.f, 120.f), FRotator(0.f, Where.Rotator().Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
}

void AGenreRacingVehicle::ToggleCamera()
{
	bChase = !bChase;
	ChaseCamera->SetActive(bChase);
	BumperCamera->SetActive(!bChase);
}

float AGenreRacingVehicle::GetSpeedKmh() const
{
	return FMath::Abs(GetVehicleMovement()->GetForwardSpeed()) * 0.036f;
}

void AGenreRacingVehicle::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (bSelfTestDrive)
	{
		// direct input (no countdown lock): the self-test checks the vehicle physics, not the race rules
		GetVehicleMovement()->SetHandbrakeInput(false);
		GetVehicleMovement()->SetBrakeInput(0.f);
		GetVehicleMovement()->SetThrottleInput(1.f);
	}
	UWorld* W = GetWorld();
	if (UGenreRacingRace* R = W->GetSubsystem<UGenreRacingRace>())
	{
		R->Update(W->GetTimeSeconds());
	}
	U__N__FxSubsystem* Fx = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__FxSubsystem>() : nullptr;
	if (!Fx)
	{
		return;
	}
	const float Kmh = GetSpeedKmh();
	Fx->SetLoopIntensity(EngineLoop, 0.6f + FMath::Min(Kmh / 200.f, 0.6f), 0.8f + FMath::Min(Kmh / 150.f, 1.2f));
	const FVector V = GetVelocity();
	const float Lateral = FMath::Abs(FVector::DotProduct(V, GetActorRightVector()));
	const bool bSkid = (bHandbrake && Kmh > 20.f) || Lateral > 500.f;
	if (bSkid && SkidLoop == 0)
	{
		SkidLoop = Fx->StartLoop(this, TEXT("vehicle_skid"), TEXT("asphalt"), GetMesh());
	}
	else if (!bSkid && SkidLoop != 0)
	{
		Fx->StopLoop(SkidLoop);
		SkidLoop = 0;
	}
}

void AGenreRacingVehicle::OnHit(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, FVector Impulse, const FHitResult& Hit)
{
	const double Now = GetWorld()->GetTimeSeconds();
	if (Impulse.Size() < 50000.f || Now - LastCollisionFx < 0.3)
	{
		return;
	}
	LastCollisionFx = Now;
	if (U__N__FxSubsystem* Fx = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__FxSubsystem>() : nullptr)
	{
		Fx->PlayFx(this, TEXT("vehicle_collision"), U__N__FxSubsystem::SurfaceName(Hit.PhysMaterial.Get()), Hit.ImpactPoint, FRotator::ZeroRotator);
	}
}

void AGenreRacingVehicle::BeginSelfTest()
{
	SelfTestStart = GetActorLocation();
	bSelfTestDrive = true;
}

bool AGenreRacingVehicle::EndSelfTest(FString& OutDetail)
{
	bSelfTestDrive = false;
	GetVehicleMovement()->SetThrottleInput(0.f);
	const float Moved = FVector::DotProduct(GetActorLocation() - SelfTestStart, GetActorForwardVector());
	const float Kmh = GetSpeedKmh();
	OutDetail = FString::Printf(TEXT("vehicle moved %.0f cm at %.1f km/h"), Moved, Kmh);
	return Moved > 100.f && Kmh > 5.f;
}

void AGenreRacingVehicle::GetHudValues(TMap<FName, FText>& Out) const
{
	const UGenreRacingRace* R = GetWorld() ? GetWorld()->GetSubsystem<UGenreRacingRace>() : nullptr;
	Out.Add(TEXT("speed"), FText::AsNumber(FMath::RoundToInt(GetSpeedKmh())));
	Out.Add(TEXT("lap"), FText::FromString(R ? FString::Printf(TEXT("%d/%d"), R->GetLap(), R->GetLaps()) : TEXT("-")));
	Out.Add(TEXT("lap_time"), FText::FromString(R ? FString::Printf(TEXT("%.2f s"), R->CurrentLapTime(GetWorld()->GetTimeSeconds())) : TEXT("-")));
	const TCHAR* State = !R ? TEXT("-") : R->GetState() == EGenreRacingState::Countdown ? TEXT("countdown") : R->GetState() == EGenreRacingState::Racing ? TEXT("racing") : TEXT("finished");
	Out.Add(TEXT("race"), FText::FromString(State));
}

#undef LOCTEXT_NAMESPACE
