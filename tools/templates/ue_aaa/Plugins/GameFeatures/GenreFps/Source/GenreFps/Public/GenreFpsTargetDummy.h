#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GenreFpsTargetDummy.generated.h"

class UStaticMeshComponent;

/** Target with health for the weapon test and the test map. Respawns its health after 3 s at zero. */
UCLASS()
class GENREFPS_API AGenreFpsTargetDummy : public AActor
{
	GENERATED_BODY()

public:
	AGenreFpsTargetDummy();
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dummy") float MaxHealth = 100.f;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Dummy") float Health = 100.f;

private:
	UPROPERTY(VisibleAnywhere, Category = "Dummy") TObjectPtr<UStaticMeshComponent> Body;
};
