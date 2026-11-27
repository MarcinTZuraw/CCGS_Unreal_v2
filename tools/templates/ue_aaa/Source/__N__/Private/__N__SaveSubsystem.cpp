#include "__N__SaveSubsystem.h"
#include "__N__SaveGame.h"
#include "__N__GameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
#include "Serialization/ObjectAndNameAsStringProxyArchive.h"

void U__N__SaveSubsystem::WriteObject(UObject* Object, TArray<uint8>& OutBytes)
{
	OutBytes.Reset();
	if (!Object)
	{
		return;
	}
	FMemoryWriter Mem(OutBytes, true);
	FObjectAndNameAsStringProxyArchive Ar(Mem, false);
	Ar.ArIsSaveGame = true;
	Object->Serialize(Ar);
}

void U__N__SaveSubsystem::ReadObject(UObject* Object, const TArray<uint8>& Bytes)
{
	if (!Object || Bytes.Num() == 0)
	{
		return;
	}
	FMemoryReader Mem(Bytes, true);
	FObjectAndNameAsStringProxyArchive Ar(Mem, true);
	Ar.ArIsSaveGame = true;
	Object->Serialize(Ar);
}

bool U__N__SaveSubsystem::SaveObject(U__N__SaveGame* Save, FName Key, UObject* Object, const FString& Slot)
{
	if (!Save || !Object)
	{
		return false;
	}
	F__N__SaveBlob& Blob = Save->Blobs.FindOrAdd(Key);
	WriteObject(Object, Blob.Bytes);
	return UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
}

bool U__N__SaveSubsystem::LoadObject(FName Key, UObject* Object, const FString& Slot)
{
	U__N__SaveGame* Save = Cast<U__N__SaveGame>(UGameplayStatics::LoadGameFromSlot(Slot, 0));
	const F__N__SaveBlob* Blob = Save ? Save->Blobs.Find(Key) : nullptr;
	if (!Blob)
	{
		return false;
	}
	ReadObject(Object, Blob->Bytes);
	return true;
}

bool U__N__SaveSubsystem::Save(FName Key, UObject* Object)
{
	U__N__GameInstance* GI = Cast<U__N__GameInstance>(GetGameInstance());
	return GI && SaveObject(GI->GetSave(), Key, Object, U__N__SaveGame::SlotName);
}

bool U__N__SaveSubsystem::Load(FName Key, UObject* Object)
{
	return LoadObject(Key, Object, U__N__SaveGame::SlotName);
}
