#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "GenrePlatformerCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UGenrePlatformerCheckpointComponent;

/** platformer pawn: coyote time, jump buffer, variable jump height, air control, double jump, dash;
 *  follow camera with a dead zone; 2.5D side mode from UGenrePlatformerSettings. */
UCLASS()
class GENREPLATFORMER_API AGenrePlatformerCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	AGenrePlatformerCharacter();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void Landed(const FHitResult& Hit) override;
	virtual void OnJumped_Implementation() override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	UPROPERTY(EditAnywhere, Category = "Jump") float CoyoteSeconds = 0.12f;
	UPROPERTY(EditAnywhere, Category = "Jump") float BufferSeconds = 0.12f;

	/** Coyote rule: on the ground, or airborne (walked off a ledge, not jumped) for at most Coyote seconds. */
	static bool CanCoyoteJump(bool bOnGround, bool bJumpedSinceGround, double Now, double LeftGroundAt, float Coyote);
	/** Jump buffer: a press within Buffer seconds before landing jumps on landing. */
	static bool BufferedJump(double PressedAt, double LandedAt, float Buffer);

	UGenrePlatformerCheckpointComponent* GetCheckpoints() const { return Checkpoints; }

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;
	virtual void Move(const FInputActionValue& Value) override;

private:
	void JumpPressed(const FInputActionValue& V);
	void JumpReleased(const FInputActionValue& V);
	void Dash(const FInputActionValue& V);
	void Pause(const FInputActionValue& V);

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Boom;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<UGenrePlatformerCheckpointComponent> Checkpoints;
	FVector Focus = FVector::ZeroVector;
	double LeftGroundAt = 0.0;
	double JumpPressedAt = -10.0;
	bool bWasOnGround = true;
	bool bJumpedSinceGround = false;
	bool bSide = true;
	double LastDash = -10.0;
};
