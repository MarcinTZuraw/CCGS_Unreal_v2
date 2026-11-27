// CCGS AAA skeleton genre module GenreRpg (genre_id rpg, wlasny_PP).
using UnrealBuildTool;

public class GenreRpg : ModuleRules
{
	public GenreRpg(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "__N__"
		});
	}
}
