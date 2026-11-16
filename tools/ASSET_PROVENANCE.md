# Asset provenance inventory — read-only technical check, not legal permission

```
python tools/asset_provenance.py --root "<explicit-project-root>"
```

Default manifest: root/docs/ASSET_PROVENANCE.csv. Optional --manifest accepts a
root-relative file, never an external path. There is no default scan root; blank/whitespace --root is usage2, never cwd. The
proposed --assets branch in third_party_check.py is OPT-IN and requires an
explicit nonblank --root (never the inherited cwd default); custom manifest selection is available only in the standalone
CLI. No flag => old plugin/library checker path unchanged by the proposal.
Actual private integration/original tests have NOT run here. Added-lines dispatch
stub tests demonstrate branch/result behavior only, not the legacy algorithm.

## Inventory scope and verdict

ALL regular files below Content/ and SourceArt/, recursively, including hidden,
unknown-extension and extensionless files. No extension filter or hidden-folder
skip. Includes .uasset, .umap, .uexp, .ubulk, .fbx, .obj, .blend, .png/.jpg/.psd,
.wav, .json and ANY other suffix. Files outside those two roots (e.g. Plugins,
Source/ThirdParty, ContentOther) are outside this mode. Metadata/source files
inside the scopes also require registration. Report actual suffix counts and
paths; no inference of UE asset type or payload validity. No asset bytes parsed,
loaded, imported or changed. The selected manifest is read; evidence/original
files are only stat-checked for nonempty regular-file presence, not interpreted.

0 PASS = observed inventory registered with required declarations/evidence
presence. 1 FAIL = assessed record/registration or known boundary/policy violation.
2 = root/usage invalid. 3 NOT ASSESSED = unavailable/structurally invalid manifest,
zero inventory or unavailable/incomplete scan/evidence without a known violation.

Precedence: unsafe manifest selection (escape/link) is a known boundary FAIL1;
otherwise missing/zero-byte/corrupt/unreadable manifest is3 even if independent
inventory diagnostics exist. Preserve those diagnostics but do NOT synthesize
UNREGISTERED or assess partial records. A structurally valid17-column header
with no rows IS assessable: nonempty inventory then has missing records =>1;
empty inventory =>3. With an assessable manifest, known violations take precedence
over unavailable coverage/identity; both remain reported. Nothing is renamed,
deleted or written by CLI. Missing/corrupt register is not proof of a violation.

## Version2 manifest schema (UTF-8, commas)

The header is EXACT, in order:
```
path_prefix,source,licence,licence_ref,interactive_licence,notes,schema_version,tag,source_files,terms_ref,evidence_ref,terms_status,review_ref,commercial_use,interactive_evidence,commercial_evidence,reference
```

The first six names retain the old brief's fields, extended because that format
could not express the mandatory tags/originals/terms/evidence distinction. All
rows declare schema_version=2. Old six-column files do NOT silently migrate or
acquire own tags. Preserve the original and manually review/migrate later.
The delivered docs/ASSET_PROVENANCE.csv has only the header, NO invented records.

Scalar identity boundary: source, licence, tag, schema_version,
interactive_licence, terms_status and commercial_use are handled uniformly.
Surrounding Python-str.strip whitespace (including space/tab/NBSP) is rejected
as IDENTITY_WHITESPACE, never silently accepted. One stripped copy is used by
ALL declaration checks, provider rules and report values for diagnostics, but the
record stays invalid even if all required evidence exists. Input CSV is never
rewritten. Notes/history and JSON syntax are not scalar identities; their existing
handling is unchanged. Paths/documentary references retain their separate strict
no-padding/no-escape rules, not a new auto-repair or alternate file lookup.

- path_prefix: canonical root-relative slash path in Content/ or SourceArt/.
  A trailing slash means a component-bounded directory prefix; otherwise exact
  file. Longest exact-spelling matching prefix wins. Content/Foo/ does NOT match
  Content/Foobar/. Duplicate/case/NFC-ambiguous prefixes fail; case mismatch
  between record and inventory fails, not an automatic repair.
- source: identified nonempty producer/origin/creation description or source
  reference. Unknown source cannot pass. This is an assertion, not authentication.
  For Daz origins declare the explicit provider scheme `daz://<item-id>` (no
  whitespace, nonempty identifier) in this field, or an exact Daz-Standard /
  Daz-Interactive licence identifier. The scheme is our metadata declaration,
  not a remote API/URL to fetch. Scheme matching is case-insensitive. Reserved
  namespace detection includes whitespace immediately before its colon (e.g.
  `daz ://item`), then strict scheme validation rejects it as INVALID_PROVENANCE;
  it cannot degrade to unspecified. Outer padding likewise fails, with provider
  rules/reporting using the same canonical source. No substring matching. Free-text producer names are NEVER substring-guessed:
  Dazzle / Rodaz / another provider URI containing "daz" do not imply Daz.
  Report provenance_provider=daz only for this explicit scheme or exact licence
  identifier, otherwise unspecified. This does not authenticate provider identity;
  an author must not hide a known Daz origin behind generic/free-text metadata.
- licence: required case-sensitive identifier supported by this technical schema:
  own, CC0, CC-BY-4.0, MIT, Apache-2.0, BSD-3-Clause, Fab-Standard, Daz-Standard,
  Daz-Interactive, custom. This is NOT a licence whitelist/permission list.
  Unsupported/unknown strings fail; a documented bespoke licence can be recorded
  as custom with actual terms/evidence/review. Do not relabel unknown as custom
  to manufacture rights. No terms/EULA interpretation is performed here.
- licence_ref: required unless own; nonempty local file or HTTPS reference with
  no credentials. URL gets present=null, kind=url-reference-not-fetched; it is
  NOT retrieved/verified evidence. File/HTTP/javascript/credentialed URLs fail.
- interactive_licence: exactly yes/no, never inferred from licence name or tag.
- notes: history/receipt/download/review context; never overwritten. It may carry
  `inspirowany: <reference>` for independent work inspired by a visual reference.
- tag: EXACTLY one of producent_1_1 (unchanged producer declaration),
  pochodny_od_producenta (still includes producer files), wlasny_PP (from scratch,
  no producer files), licencja_nieznana (unknown, blocks commercial project policy).
  No multi-tag syntax or automatic assignment. A tag does not establish legality
  or confirm a producer file is byte-identical. No percentage-changed rule.
- source_files: explicit JSON array of root-relative ORIGINAL filenames. For
  derivatives it must be nonempty; each original must exist as a nonempty regular
  file and must not be the audited file, including a different hardlink name.
  Guarded physical samefile checks follow root/link checks; unavailable identity
  prevents PASS. Duplicates/case aliases/escapes/symlinks fail. Own requires [] (no producer files); keep working proof via evidence_ref.
  Producer unchanged may declare [] when source is an external record; absence
  of asset checksums means unchanged-byte identity is NOT VERIFIED.
- terms_ref: actual local terms/project-licence snapshot file, required even when
  licence_ref is a URL; cannot substitute a remote link for local presence.
- evidence_ref: required local creation/source/receipt/download evidence file.
  Keep working files, originals, licence emails, receipts and download dates.
  One pointer is not proof the full history is complete; maintain the register.
  ALL present local documentary roles (including terms/review/licence/interactive/
  commercial) and original source files must be physically distinct from each
  audited file assigned to that record. A direct/hardlink alias is SELF_EVIDENCE
  or SELF_SOURCE/FAIL1, not independent-creation/source evidence. Identical bytes
  in two independent files are NOT aliases; no asset bytes/hashes are read.
  File-identity checks are only that distinction, never authenticity proof.
- terms_status: reviewed is a RECORDED HUMAN ASSERTION required for conformance;
  unreviewed/unknown cannot pass. This checker does not read/interpret terms.
- review_ref: required local recorded review document. Presence != authenticity.
- commercial_use: explicit yes assertion required for the commercial project's
  technical policy. This does not itself grant commercial rights.
- interactive_evidence, commercial_evidence: required local files PER EXACT FILE
  for explicit daz:// provider source or exact Daz-Standard/Daz-Interactive licence. Directory-prefix blanket grants fail.
  Offline Daz use is allowed by CCGS policy under these checks, not globally banned
  by another project. Actual per-product licence/purchase/exceptions need human
  review. A licence called Daz-Interactive does not auto-fill any assertion.
- reference: optional visual reference for own work; if supplied, corresponding
  inspirowany: reference note is required. Do not reproduce a distinctive design.

Local documentary references/originals may be outside Content/SourceArt but MUST
remain within the selected root. Symlinks/junctions, traversal, absolute/drive/UNC,
ADS/colon, dot/empty components, ambiguous Windows names are rejected. Inventory
links are reported, never followed. Canonical ancestry checks are not a race-proof
OS sandbox: hostile concurrent mutation, Windows reparse/lifecycle and all native
Windows case behavior are NOT runtime-certified here. Linux tests cover actual
symlinks and explicit Windows-path lexical rejections. No whole-disk discovery.
Manifest supports one UTF-8 BOM and CSV quoting/CRLF; double BOM, invalid UTF-8,
NUL, blank/ragged/multisection data and wrong headers fail closed.

## Report (our own schema)

JSON ccgs.asset-provenance-audit version1: verdict/reason, manifest_assessment
(status AVAILABLE / NOT ASSESSED / REJECTED, reason), assessment_scope=
inventory-and-evidence-presence-only, root/manifest, assets (path/tag/record
prefix/status), records (row/tag/source/licence, evidence role presence, recorded
review/commercial/interactive assertions, manifest_schema_version, validity,
originals, covered_files/matched_files),
orphan_records (retained=true), issues (code/message/path/row), unassessed reasons,
coverage (two scopes, all-file policy, extensions/files/registered_files,
scan_complete). covered_files counts physical exact prefix matches even when
shadowed by a more specific record; matched_files counts winning selections.
When manifest is not assessable, assets have status NOT ASSESSED, null tag/prefix,
no UNREGISTERED issue and zero registered_files. records[].valid is finalized
against all row-attributed issues and unavailable evidence/identity, including
cross-file/self-source/case-mismatch checks. Every asset selecting an invalidated
shared record becomes RECORD_INVALID; only final REGISTERED assets are counted.
Unattributed inventory issues may coexist with individually valid declarations;
check the overall verdict/coverage, not record.valid alone.

legal_verdict is ALWAYS NOT ASSESSED. commercial_release_authorized is ALWAYS
false. Each record's terms_verified and unchanged_bytes_verified are false.
An evidence file being nonempty does not prove purchase, licence validity,
authenticity, allowed redistribution or provenance; no fake legal grants.
Unknown tags/rights remain blocking findings, never overwritten with own.
Before a commercial release seek a copyright-lawyer review of the retained
licence register. This technical checker is not a lawyer.

Orphan/obsolete records are reported and retained, not removed. Shadowed records
remain in records with covered_files>0/matched_files=0, not misclassified as
missing. Invalid orphan declarations remain visible contract violations; retain
their history rather than hiding them.

## Integration / provenance limits

Only NEW code/test data is on this box. The two private files have review-only
patches, not applied modifications. No original plugin tests were run/copied.
The original checker remains responsible for Plugins and Source/ThirdParty
without --assets. Verify its unchanged tests only in a later approved environment.
Live-file SHA/backup/patch application requires separate approved publication.
Concrete blocked native CLI/default-regression plan: docs/STAGE4_PC_TEST_PLAN.md.
No PC/runtime/engine/refused-root action is authorized by this document.

No public EULA assertions were needed or made: Daz handling implements the
explicit CCGS project policy, not a universal statement about Daz contracts.
No web/store login, purchases or licence issuance. All fixture documents clearly
say SYNTHETIC ONLY; none is a real receipt/licence/review/asset. Do not ship or
reuse them as evidence. Real project manifest remains header-only until its
owner supplies actual provenance and retained evidence. Stop before stage5.
