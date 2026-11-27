#include "__N__Settings.h"

const F__N__GenreEntry* U__N__Settings::FindGenre(FName Id) const
{
	return Genres.FindByPredicate([Id](const F__N__GenreEntry& G) { return G.Id == Id; });
}

TArray<FName> U__N__Settings::Precedence(const TArray<FName>& Active, FName Primary, const TArray<FName>& Order)
{
	TArray<FName> Out;
	FName First = Active.Contains(Primary) ? Primary : NAME_None;
	if (First.IsNone())
	{
		for (const FName G : Order)
		{
			if (Active.Contains(G)) { First = G; break; }
		}
	}
	if (First.IsNone() && Active.Num() > 0)
	{
		First = Active[0];
	}
	if (!First.IsNone())
	{
		Out.Add(First);
	}
	for (const FName G : Order)
	{
		if (Active.Contains(G)) { Out.AddUnique(G); }
	}
	for (const FName G : Active)
	{
		Out.AddUnique(G);
	}
	return Out;
}
