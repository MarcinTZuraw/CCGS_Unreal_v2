#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GenreRpgNpc.generated.h"

class UStaticMeshComponent;

/** NPC interactable: its line comes from the string table GenreRpg.Npc; talking starts the quest QuestId. */
UCLASS()
class GENRERPG_API AGenreRpgNpc : public AActor
{
	GENERATED_BODY()

public:
	AGenreRpgNpc();

	FText GetLine(bool bQuestDone) const;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Npc") FName QuestId = TEXT("old_blade");
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Npc") FName QuestItem = TEXT("old_blade");

private:
	UPROPERTY(VisibleAnywhere, Category = "Npc") TObjectPtr<UStaticMeshComponent> Body;
};
