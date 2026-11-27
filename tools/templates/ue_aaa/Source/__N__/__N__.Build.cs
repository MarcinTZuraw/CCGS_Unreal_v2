// CCGS AAA skeleton core module (wlasny_PP).
using UnrealBuildTool;

public class __N__ : ModuleRules
{
	public __N__(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore",
			"EnhancedInput", "GameplayAbilities", "GameplayTags", "GameplayTasks",
			"ModularGameplay", "GameFeatures", "Niagara", "DeveloperSettings", "AudioMixer", "UMG"
		});
		PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore", "AssetRegistry", "Projects" });
	}
}
