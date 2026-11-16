# Spec: original CCGS knowledge skills (provenance wlasny_PP)

Skills: `ue-subsystems`, `ue-logging-and-assertions`.

Kontrakt (PL): skill jest własny CCGS (`wlasny_PP`). Treść pochodzi wyłącznie z wersjonowanych stron Epic (`?application_version=5.7` i `5.8`) oraz z kontroli identyfikatorów w zainstalowanych drzewach 5.7.4 i 5.8.4. Nie zawiera tekstu ani kodu z repozytoriów bez licencji ani z wtyczek autorskich; w Sources podaje tylko nazwę tematu/źródła inspiracji.

## Test cases

1. Agent asks which subsystem lifetime to use for per-player state: answer names `ULocalPlayerSubsystem` and access through `LocalPlayer->GetSubsystem<T>()`, cites the Epic page.
2. Agent adds an invariant whose expression has a side effect: answer requires `verify`, not `check`, citing the Asserts page.
3. Agent asks for an API not on the Epic page (for example world subsystem details): answer says read the header in the active engine tree, or `NOT SOURCEABLE`.
