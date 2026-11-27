#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "InputActionValue.h"
#include "__N__HudInfo.h"
#include "__N__GenreFeatureComponent.generated.h"

class UInputAction;
class UInputMappingContext;
class U__N__HudWidget;
class APlayerController;
class APawn;

/** Base of every genre's feature component. The genre's GameFeatureData adds the subclass to the player
 *  controller (GameFeatureAction_AddComponents); it owns the genre InputMappingContext (keyboard+mouse and
 *  gamepad for every input action) and the HUD stub widget. Pawns bind their handlers to Action(Name).
 *  Nothing genre-specific lives here: subclasses in the Genre* plugins fill BuildInput and HudKeys. */
UCLASS(Abstract)
class __NU___API U__N__GenreFeatureComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	U__N__GenreFeatureComponent();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Builds the context once (idempotent). */
	void EnsureInput();
	UInputAction* Action(FName Name) const;
	UInputMappingContext* GetContext() const { return Context; }
	const TMap<FName, TObjectPtr<UInputAction>>& GetActions() const { return Actions; }

	/** Every action has at least one keyboard/mouse key and one gamepad key. Missing names go to OutMissing. */
	bool HasFullBindings(TArray<FString>& OutMissing) const;

	/** Values the HUD shows (genre list), gathered from the controlled pawn and its components. */
	TMap<FName, FText> GatherHudValues() const;
	U__N__HudWidget* GetHudWidget() const { return Hud; }
	void RefreshHud();

	virtual FName GetGenreId() const PURE_VIRTUAL(U__N__GenreFeatureComponent::GetGenreId, return NAME_None;);
	virtual TArray<FName> HudKeys() const { return {}; }
	virtual TMap<FName, FText> HudLabels() const { return {}; }

	/** The component of class Class on the pawn's controller; created on the pawn when the feature did not add one. */
	static U__N__GenreFeatureComponent* FindOrCreateFor(APawn* Pawn, TSubclassOf<U__N__GenreFeatureComponent> Class);

protected:
	/** Subclass: create actions with AddAction and map keys with F__N__Input. */
	virtual void BuildInput() {}
	UInputAction* AddAction(FName Name, EInputActionValueType Type);
	/** Boolean action mapped to the given keys (put at least one keyboard/mouse and one gamepad key). */
	UInputAction* AddButton(FName Name, std::initializer_list<FKey> Keys);
	/** IA_Move: WASD + left stick (Axis2D). */
	UInputAction* AddMove(FName Name = TEXT("IA_Move"));
	/** IA_Look: mouse + right stick (Axis2D). */
	UInputAction* AddLook(FName Name = TEXT("IA_Look"));

	UPROPERTY() TObjectPtr<UInputMappingContext> Context;
	UPROPERTY() TMap<FName, TObjectPtr<UInputAction>> Actions;
	UPROPERTY() TObjectPtr<U__N__HudWidget> Hud;
	bool bContextAdded = false;
};
