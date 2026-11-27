// CCGS AAA skeleton genre module GenreFps (genre_id fps, wlasny_PP).
using UnrealBuildTool;

public class GenreFps : ModuleRules
{
	public GenreFps(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "__N__"
		});
	}
}
