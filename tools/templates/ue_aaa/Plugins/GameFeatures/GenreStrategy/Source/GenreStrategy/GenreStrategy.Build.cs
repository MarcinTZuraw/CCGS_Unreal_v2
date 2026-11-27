// CCGS AAA skeleton genre module GenreStrategy (genre_id strategy, wlasny_PP).
using UnrealBuildTool;

public class GenreStrategy : ModuleRules
{
	public GenreStrategy(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "ModularGameplay", "__N__", "AIModule", "NavigationSystem"
		});
	}
}
