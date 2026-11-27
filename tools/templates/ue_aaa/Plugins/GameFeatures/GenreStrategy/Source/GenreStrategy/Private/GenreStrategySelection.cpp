#include "GenreStrategySelection.h"
#include "GenreStrategyUnit.h"

TArray<int32> UGenreStrategySelection::InRect(const TArray<FVector2D>& Points, const FVector2D& A, const FVector2D& B)
{
	const FVector2D Min(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y));
	const FVector2D Max(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y));
	TArray<int32> Out;
	for (int32 i = 0; i < Points.Num(); ++i)
	{
		if (Points[i].X >= Min.X && Points[i].X <= Max.X && Points[i].Y >= Min.Y && Points[i].Y <= Max.Y)
		{
			Out.Add(i);
		}
	}
	return Out;
}

TArray<FVector> UGenreStrategySelection::Formation(int32 Count, float Spacing)
{
	TArray<FVector> Out;
	const int32 Side = FMath::Max(1, FMath::CeilToInt(FMath::Sqrt(float(Count))));
	for (int32 i = 0; i < Count; ++i)
	{
		const int32 R = i / Side, C = i % Side;
		Out.Add(FVector((R - (Side - 1) * 0.5f) * Spacing, (C - (Side - 1) * 0.5f) * Spacing, 0.f));
	}
	return Out;
}

bool UGenreStrategySelection::IsPlacementValid(const FIntPoint& Cell, const FIntPoint& Size, const TSet<FIntPoint>& Occupied, const FIntRect& Bounds)
{
	for (int32 X = Cell.X; X < Cell.X + Size.X; ++X)
	{
		for (int32 Y = Cell.Y; Y < Cell.Y + Size.Y; ++Y)
		{
			if (X < Bounds.Min.X || Y < Bounds.Min.Y || X >= Bounds.Max.X || Y >= Bounds.Max.Y || Occupied.Contains(FIntPoint(X, Y)))
			{
				return false;
			}
		}
	}
	return true;
}

void UGenreStrategySelection::SelectOnly(AGenreStrategyUnit* Unit)
{
	Clear();
	if (Unit)
	{
		Selected.Add(Unit);
		Unit->SetSelected(true);
	}
}

void UGenreStrategySelection::SelectMany(const TArray<AGenreStrategyUnit*>& Units)
{
	Clear();
	for (AGenreStrategyUnit* U : Units)
	{
		if (U)
		{
			Selected.Add(U);
			U->SetSelected(true);
		}
	}
}

void UGenreStrategySelection::Clear()
{
	for (const TWeakObjectPtr<AGenreStrategyUnit>& U : Selected)
	{
		if (U.IsValid()) { U->SetSelected(false); }
	}
	Selected.Reset();
}

int32 UGenreStrategySelection::CommandMove(const FVector& Target)
{
	const TArray<FVector> Offsets = Formation(Selected.Num(), 150.f);
	int32 N = 0;
	for (int32 i = 0; i < Selected.Num(); ++i)
	{
		if (Selected[i].IsValid())
		{
			Selected[i]->CommandMove(Target + Offsets[i]);
			++N;
		}
	}
	return N;
}

int32 UGenreStrategySelection::NumSelected() const
{
	int32 N = 0;
	for (const TWeakObjectPtr<AGenreStrategyUnit>& U : Selected) { N += U.IsValid() ? 1 : 0; }
	return N;
}
