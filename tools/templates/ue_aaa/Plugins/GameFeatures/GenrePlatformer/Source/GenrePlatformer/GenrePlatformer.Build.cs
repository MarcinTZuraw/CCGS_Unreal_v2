// CCGS AAA skeleton genre module GenrePlatformer (genre_id platformer, wlasny_PP).
using UnrealBuildTool;

public class GenrePlatformer : ModuleRules
{
	public GenrePlatformer(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "__N__", "DeveloperSettings"
		});
	}
}
