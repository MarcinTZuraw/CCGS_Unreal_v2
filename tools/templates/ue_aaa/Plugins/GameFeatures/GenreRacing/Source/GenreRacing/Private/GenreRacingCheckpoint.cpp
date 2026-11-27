#include "GenreRacingCheckpoint.h"
#include "GenreRacingRace.h"
#include "GenreRacingVehicle.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"

AGenreRacingCheckpoint::AGenreRacingCheckpoint()
{
	Gate = CreateDefaultSubobject<UBoxComponent>(TEXT("Gate"));
	RootComponent = Gate;
	Gate->SetBoxExtent(FVector(100.f, 800.f, 300.f));
	Gate->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Gate->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnOverlap);
	Gate->bHiddenInGame = false;
}

void AGenreRacingCheckpoint::OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit)
{
	if (Cast<AGenreRacingVehicle>(Other))
	{
		if (UGenreRacingRace* R = GetWorld()->GetSubsystem<UGenreRacingRace>())
		{
			R->PassCheckpoint(Index, GetWorld()->GetTimeSeconds());
		}
	}
}
