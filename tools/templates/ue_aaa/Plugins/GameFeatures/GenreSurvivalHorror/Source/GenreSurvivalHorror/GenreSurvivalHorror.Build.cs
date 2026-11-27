// CCGS AAA skeleton genre module GenreSurvivalHorror (genre_id survival_horror, wlasny_PP).
using UnrealBuildTool;

public class GenreSurvivalHorror : ModuleRules
{
	public GenreSurvivalHorror(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "__N__", "AIModule", "NavigationSystem", "DeveloperSettings"
		});
	}
}
