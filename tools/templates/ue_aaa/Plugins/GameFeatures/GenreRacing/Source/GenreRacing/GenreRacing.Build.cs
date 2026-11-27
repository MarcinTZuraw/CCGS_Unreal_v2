// CCGS AAA skeleton genre module GenreRacing (genre_id racing, wlasny_PP).
using UnrealBuildTool;

public class GenreRacing : ModuleRules
{
	public GenreRacing(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities", "GameplayTags", "UMG", "ModularGameplay", "__N__", "ChaosVehicles"
		});
	}
}
