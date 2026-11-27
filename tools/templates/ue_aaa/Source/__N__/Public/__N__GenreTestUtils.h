#pragma once

#include "CoreMinimal.h"
#include "Misc/AutomationTest.h"
#include "__N__GenreFeatureComponent.h"
#include "__N__HudWidget.h"

/** Shared checks of the Genre.<id>.Input / HUD acceptance criteria (AC-C06, AC-C08). */
struct F__N__GenreTestUtils
{
	/** The genre feature component builds exactly Expected actions, each with keyboard/mouse and gamepad keys. */
	static void CheckInput(FAutomationTestBase& T, TSubclassOf<U__N__GenreFeatureComponent> Class, const TArray<FName>& Expected)
	{
		U__N__GenreFeatureComponent* F = NewObject<U__N__GenreFeatureComponent>(GetTransientPackage(), Class);
		F->EnsureInput();
		T.TestNotNull(TEXT("input mapping context"), F->GetContext());
		for (const FName A : Expected)
		{
			T.TestNotNull(*FString::Printf(TEXT("action %s"), *A.ToString()), F->Action(A));
		}
		T.TestEqual(TEXT("no extra actions"), F->GetActions().Num(), Expected.Num());
		TArray<FString> Missing;
		F->HasFullBindings(Missing);
		for (const FString& M : Missing)
		{
			T.AddError(FString::Printf(TEXT("missing binding: %s"), *M));
		}
	}

	/** Every HUD key of the genre is shown by the HUD widget for the given live values. */
	static void CheckHud(FAutomationTestBase& T, TSubclassOf<U__N__GenreFeatureComponent> Class, const TMap<FName, FText>& Values)
	{
		const U__N__GenreFeatureComponent* F = Class->GetDefaultObject<U__N__GenreFeatureComponent>();
		const TArray<FName> Keys = F->HudKeys();
		T.TestTrue(TEXT("HUD lists values"), Keys.Num() > 0);
		for (const FName K : U__N__HudWidget::MissingValues(Keys, Values))
		{
			T.AddError(FString::Printf(TEXT("HUD value %s not shown"), *K.ToString()));
		}
	}
};
