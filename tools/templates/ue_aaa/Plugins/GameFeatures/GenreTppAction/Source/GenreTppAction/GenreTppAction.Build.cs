// CCGS AAA skeleton genre module GenreTppAction (genre_id tpp_action, wlasny_PP).
using UnrealBuildTool;

public class GenreTppAction : ModuleRules
{
	public GenreTppAction(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "__N__"
		});
	}
}
