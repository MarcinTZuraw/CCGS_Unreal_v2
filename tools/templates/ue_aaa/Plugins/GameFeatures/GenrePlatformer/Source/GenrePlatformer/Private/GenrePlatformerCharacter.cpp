#include "GenrePlatformerCharacter.h"
#include "GenrePlatformerFeature.h"
#include "GenrePlatformerActors.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "EnhancedInputComponent.h"

AGenrePlatformerCharacter::AGenrePlatformerCharacter()
{
	GenreId = TEXT("platformer");
	FeatureClass = UGenrePlatformerFeature::StaticClass();
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(RootComponent);
	Boom->SetUsingAbsoluteLocation(true);
	Boom->SetUsingAbsoluteRotation(true);
	Boom->TargetArmLength = 1100.f;
	Boom->SetWorldRotation(FRotator(-10.f, -90.f, 0.f));
	Boom->bDoCollisionTest = false;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom);
	Checkpoints = CreateDefaultSubobject<UGenrePlatformerCheckpointComponent>(TEXT("Checkpoints"));
	bUseControllerRotationYaw = false;
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->bOrientRotationToMovement = true;
	M->AirControl = 0.8f;
	M->JumpZVelocity = 900.f;
	M->GravityScale = 2.2f;
	JumpMaxHoldTime = 0.25f;  // variable jump height: release early = lower jump
	JumpMaxCount = 2;         // double jump
}

void AGenrePlatformerCharacter::BeginPlay()
{
	Super::BeginPlay();
	const UGenrePlatformerSettings* S = GetDefault<UGenrePlatformerSettings>();
	bSide = S->bSideView;
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->SetPlaneConstraintEnabled(bSide);
	if (bSide)
	{
		M->SetPlaneConstraintNormal(FVector(0.f, 1.f, 0.f));  // 2.5D: X-Z plane
	}
	else
	{
		Boom->SetWorldRotation(FRotator(-35.f, 0.f, 0.f));
		Boom->TargetArmLength = 800.f;
	}
	Focus = GetActorLocation();
	Boom->SetWorldLocation(Focus);
}

bool AGenrePlatformerCharacter::CanCoyoteJump(bool bOnGround, bool bJumpedSinceGround, double Now, double InLeftGroundAt, float Coyote)
{
	return bOnGround || (!bJumpedSinceGround && Now - InLeftGroundAt <= Coyote);
}

bool AGenrePlatformerCharacter::BufferedJump(double PressedAt, double LandedAt, float Buffer)
{
	return LandedAt >= PressedAt && LandedAt - PressedAt <= Buffer;
}

void AGenrePlatformerCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* F)
{
	Input->BindAction(F->Action(TEXT("IA_Move")), ETriggerEvent::Triggered, this, &ThisClass::Move);
	Input->BindAction(F->Action(TEXT("IA_Jump")), ETriggerEvent::Started, this, &ThisClass::JumpPressed);
	Input->BindAction(F->Action(TEXT("IA_Jump")), ETriggerEvent::Completed, this, &ThisClass::JumpReleased);
	Input->BindAction(F->Action(TEXT("IA_Dash")), ETriggerEvent::Started, this, &ThisClass::Dash);
	Input->BindAction(F->Action(TEXT("IA_Pause")), ETriggerEvent::Started, this, &ThisClass::Pause);
}

void AGenrePlatformerCharacter::Move(const FInputActionValue& Value)
{
	const FVector2D V = Value.Get<FVector2D>();
	if (IsDead())
	{
		return;
	}
	if (bSide)
	{
		AddMovementInput(FVector(1.f, 0.f, 0.f), V.X);
	}
	else
	{
		AddMovementInput(FVector(1.f, 0.f, 0.f), V.Y);
		AddMovementInput(FVector(0.f, 1.f, 0.f), V.X);
	}
}

void AGenrePlatformerCharacter::JumpPressed(const FInputActionValue& V)
{
	const double Now = GetWorld()->GetTimeSeconds();
	JumpPressedAt = Now;
	const bool bOnGround = GetCharacterMovement()->IsMovingOnGround();
	if (!bOnGround && JumpCurrentCount == 0 && CanCoyoteJump(false, bJumpedSinceGround, Now, LeftGroundAt, CoyoteSeconds))
	{
		// coyote: treat the jump as a ground jump
		GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}
	if (!bOnGround && JumpCurrentCount >= 1)
	{
		FireFx(TEXT("double_jump"), GetActorLocation());
	}
	Jump();
}

void AGenrePlatformerCharacter::JumpReleased(const FInputActionValue& V)
{
	StopJumping();
}

void AGenrePlatformerCharacter::Dash(const FInputActionValue& V)
{
	const double Now = GetWorld()->GetTimeSeconds();
	if (Now - LastDash < 0.6)
	{
		return;
	}
	LastDash = Now;
	const FVector Dir = GetActorForwardVector() * FVector(1.f, bSide ? 0.f : 1.f, 0.f);
	LaunchCharacter(Dir.GetSafeNormal() * 1500.f, true, false);
}

void AGenrePlatformerCharacter::Pause(const FInputActionValue& V)
{
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->SetPause(!PC->IsPaused());
	}
}

void AGenrePlatformerCharacter::OnJumped_Implementation()
{
	Super::OnJumped_Implementation();
	bJumpedSinceGround = true;
}

void AGenrePlatformerCharacter::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	bJumpedSinceGround = false;
	if (BufferedJump(JumpPressedAt, GetWorld()->GetTimeSeconds(), BufferSeconds))
	{
		Jump();  // jump buffer
	}
}

void AGenrePlatformerCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bOnGround = GetCharacterMovement()->IsMovingOnGround();
	if (bWasOnGround && !bOnGround)
	{
		LeftGroundAt = GetWorld()->GetTimeSeconds();
	}
	bWasOnGround = bOnGround;
	// follow camera with a dead zone
	const FVector2D DZ = GetDefault<UGenrePlatformerSettings>()->DeadZone;
	const FVector P = GetActorLocation();
	const FVector D = P - Focus;
	if (FMath::Abs(D.X) > DZ.X) { Focus.X = P.X - FMath::Sign(D.X) * DZ.X; }
	if (FMath::Abs(D.Z) > DZ.Y) { Focus.Z = P.Z - FMath::Sign(D.Z) * DZ.Y; }
	if (!bSide && FMath::Abs(D.Y) > DZ.X) { Focus.Y = P.Y - FMath::Sign(D.Y) * DZ.X; }
	if (bSide) { Focus.Y = P.Y; }
	Boom->SetWorldLocation(FMath::VInterpTo(Boom->GetComponentLocation(), Focus, DeltaSeconds, 8.f));
}

void AGenrePlatformerCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Super::GetHudValues(Out);
}
