#include "__N__HudWidget.h"
#include "Blueprint/WidgetTree.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"

bool U__N__HudWidget::Initialize()
{
	const bool bOk = Super::Initialize();
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		Box = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("HudLines"));
		WidgetTree->RootWidget = Box;
	}
	return bOk;
}

void U__N__HudWidget::SetKeys(const TArray<FName>& Keys, const TMap<FName, FText>& Labels)
{
	LabelOf = Labels;
	if (!Box || !WidgetTree)
	{
		return;
	}
	Box->ClearChildren();
	Lines.Reset();
	for (const FName K : Keys)
	{
		UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetColorAndOpacity(FSlateColor(FLinearColor(0.85f, 0.92f, 1.f)));
		if (UVerticalBoxSlot* S = Box->AddChildToVerticalBox(T))
		{
			S->SetPadding(FMargin(24.f, 4.f));
		}
		Lines.Add(K, T);
	}
}

void U__N__HudWidget::SetValues(const TMap<FName, FText>& Values)
{
	for (const TPair<FName, FText>& V : Values)
	{
		Shown.Add(V.Key, V.Value);
		if (TObjectPtr<UTextBlock>* T = Lines.Find(V.Key))
		{
			const FText* Label = LabelOf.Find(V.Key);
			(*T)->SetText(Label ? FText::Format(INVTEXT("{0}: {1}"), *Label, V.Value) : V.Value);
		}
	}
}

FText U__N__HudWidget::GetValue(FName Key) const
{
	const FText* T = Shown.Find(Key);
	return T ? *T : FText::GetEmpty();
}

TArray<FName> U__N__HudWidget::MissingValues(const TArray<FName>& Keys, const TMap<FName, FText>& Values)
{
	U__N__HudWidget* W = NewObject<U__N__HudWidget>(GetTransientPackage());
	W->Initialize();
	W->SetKeys(Keys, {});
	W->SetValues(Values);
	TArray<FName> Missing;
	for (const FName K : Keys)
	{
		if (W->GetValue(K).IsEmpty())
		{
			Missing.Add(K);
		}
	}
	return Missing;
}
