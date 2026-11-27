#include "__N__EditorSetup.h"
#include "__N__Settings.h"
#include "__N__Log.h"
#include "GameFeatureData.h"
#include "GameFeatureAction_AddComponents.h"
#include "Interfaces/IPluginManager.h"
#include "Modules/ModuleManager.h"
#include "Engine/SkeletalMesh.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/SkeletalBodySetup.h"
#include "PhysicsEngine/BoxElem.h"

bool U__N__EditorSetup::ConfigureGameFeatureData(UGameFeatureData* Data, const FString& ActorClassPath, const FString& ComponentClassPath)
{
#if WITH_EDITOR
	if (!Data)
	{
		return false;
	}
	UGameFeatureAction_AddComponents* Action = NewObject<UGameFeatureAction_AddComponents>(Data, NAME_None, RF_Transactional);
	FGameFeatureComponentEntry Entry;
	Entry.ActorClass = TSoftClassPtr<AActor>(FSoftObjectPath(ActorClassPath));
	Entry.ComponentClass = TSoftClassPtr<UActorComponent>(FSoftObjectPath(ComponentClassPath));
	Entry.bClientComponent = true;
	Entry.bServerComponent = true;
	Action->ComponentList.Add(Entry);
	Data->GetMutableActionsInEditor().Reset();
	Data->GetMutableActionsInEditor().Add(Action);
	Data->MarkPackageDirty();
	return true;
#else
	return false;
#endif
}

TArray<FString> U__N__EditorSetup::DescribeGameFeatureData(const UGameFeatureData* Data)
{
	TArray<FString> Out;
	if (!Data)
	{
		return Out;
	}
	for (const UGameFeatureAction* A : Data->GetActions())
	{
		if (const UGameFeatureAction_AddComponents* Add = Cast<UGameFeatureAction_AddComponents>(A))
		{
			for (const FGameFeatureComponentEntry& E : Add->ComponentList)
			{
				Out.Add(FString::Printf(TEXT("AddComponents %s -> %s"), *E.ActorClass.ToString(), *E.ComponentClass.ToString()));
			}
		}
		else if (A)
		{
			Out.Add(A->GetClass()->GetName());
		}
	}
	return Out;
}

TArray<FString> U__N__EditorSetup::LoadGenreModules()
{
	TArray<FString> Out;
#if WITH_EDITOR
	for (const F__N__GenreEntry& G : U__N__Settings::Get()->Genres)
	{
		TSharedPtr<IPlugin> P = IPluginManager::Get().FindPlugin(G.Plugin);
		if (P.IsValid() && !P->IsMounted())
		{
			IPluginManager::Get().MountExplicitlyLoadedPlugin(G.Plugin);
		}
		if (FModuleManager::Get().LoadModule(FName(*G.Plugin)))
		{
			Out.Add(G.Plugin);
		}
		else
		{
			UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_SETUP module %s not loaded"), *G.Plugin);
		}
	}
#endif
	return Out;
}

FString U__N__EditorSetup::SetBoxCollision(USkeletalMesh* Mesh, FVector Center, FVector Size)
{
	UPhysicsAsset* PA = Mesh ? Mesh->GetPhysicsAsset() : nullptr;
	if (!PA)
	{
		return TEXT("no skeletal mesh or physics asset");
	}
	if (PA->SkeletalBodySetups.Num() != 1 || !PA->SkeletalBodySetups[0])
	{
		return FString::Printf(TEXT("expected one body, found %d"), PA->SkeletalBodySetups.Num());
	}
	USkeletalBodySetup* Body = PA->SkeletalBodySetups[0];
	const FReferenceSkeleton& Ref = Mesh->GetRefSkeleton();
	int32 Bone = Ref.FindBoneIndex(Body->BoneName);
	if (Bone == INDEX_NONE)
	{
		return FString::Printf(TEXT("body bone %s not in the skeleton"), *Body->BoneName.ToString());
	}
	// reference-pose component-space transform of the body bone: the box is stored in bone space
	FTransform BoneCS = FTransform::Identity;
	for (int32 B = Bone; B != INDEX_NONE; B = Ref.GetParentIndex(B))
	{
		BoneCS = BoneCS * Ref.GetRefBonePose()[B];
	}
	FKBoxElem Box(Size.X, Size.Y, Size.Z);
	Box.Center = BoneCS.InverseTransformPosition(Center);
	Box.Rotation = BoneCS.GetRotation().Inverse().Rotator();
	Box.SetName(TEXT("Chassis"));
	Body->Modify();
	Body->AggGeom.EmptyElements();
	Body->AggGeom.BoxElems.Add(Box);
	Body->InvalidatePhysicsData();
	Body->CreatePhysicsMeshes();
	PA->UpdateBoundsBodiesArray();
	PA->MarkPackageDirty();
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_SETUP car collision: box %s size %s on bone %s"), *Center.ToString(), *Size.ToString(), *Body->BoneName.ToString());
	return FString();
}
