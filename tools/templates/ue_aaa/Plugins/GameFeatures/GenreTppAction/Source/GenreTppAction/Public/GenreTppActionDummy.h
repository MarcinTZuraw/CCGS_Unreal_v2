#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GenreTppActionDummy.generated.h"

class UStaticMeshComponent;

UCLASS()
class GENRETPPACTION_API AGenreTppActionDummy : public AActor
{
	GENERATED_BODY()

public:
	AGenreTppActionDummy();
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dummy") float Health = 200.f;

private:
	UPROPERTY(VisibleAnywhere, Category = "Dummy") TObjectPtr<UStaticMeshComponent> Body;
};
