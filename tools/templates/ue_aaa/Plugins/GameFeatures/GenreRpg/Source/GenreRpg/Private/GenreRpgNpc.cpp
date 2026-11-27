#include "GenreRpgNpc.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

AGenreRpgNpc::AGenreRpgNpc()
{
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	RootComponent = Body;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> ShapeMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (ShapeMesh.Succeeded())
	{
		Body->SetStaticMesh(ShapeMesh.Object);
	}
	SetActorScale3D(FVector(0.6f, 0.6f, 1.8f));
	Tags.Add(TEXT("Npc"));
}

FText AGenreRpgNpc::GetLine(bool bQuestDone) const
{
	return FText::FromStringTable(TEXT("GenreRpg.Npc"), bQuestDone ? TEXT("Thanks") : TEXT("Greeting"));
}
