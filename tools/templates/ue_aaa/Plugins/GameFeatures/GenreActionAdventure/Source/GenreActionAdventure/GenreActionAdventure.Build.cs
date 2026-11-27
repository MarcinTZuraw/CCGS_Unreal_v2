// CCGS AAA skeleton genre module GenreActionAdventure (genre_id action_adventure, wlasny_PP).
using UnrealBuildTool;

public class GenreActionAdventure : ModuleRules
{
	public GenreActionAdventure(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "__N__"
		});
	}
}
