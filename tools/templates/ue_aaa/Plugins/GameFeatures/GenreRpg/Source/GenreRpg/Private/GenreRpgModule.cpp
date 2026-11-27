#include "Modules/ModuleManager.h"
#include "Internationalization/StringTableRegistry.h"
#include "Internationalization/StringTableCore.h"

/** Registers the NPC string table GenreRpg.Npc (gathered for pl/en by Config/Localization/Game.ini). */
class FGenreRpgModule : public FDefaultModuleImpl
{
public:
	virtual void StartupModule() override
	{
		LOCTABLE_NEW("GenreRpg.Npc", "GenreRpg.Npc");
		LOCTABLE_SETSTRING("GenreRpg.Npc", "Greeting", "Welcome, traveller. Bring me the old blade and the road east is yours.");
		LOCTABLE_SETSTRING("GenreRpg.Npc", "Thanks", "You found it. The road east is open.");
	}
};

IMPLEMENT_MODULE(FGenreRpgModule, GenreRpg);
