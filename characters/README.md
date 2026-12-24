# AnimationStudio channel character foundation

## Current status

**Design specification: recorded. Base human: not yet acquired. Five rigged characters: not yet built. Production approval: not granted.**

This is a character-asset plan for the five AnimationStudio channels only. It does not create or require a character in every episode. Characters are optional story assets; the visible subject, object, environment, or consequence must remain the focus when that is what the story is about.

## Five original character identities

See [channel-character-bible.json](channel-character-bible.json) for the machine-readable character specifications and stable IDs.

- **Consequence Engine — Eli Kade:** grounded, restrained human acting for decisions and consequences.
- **Feelings Have Physics — Mira Sol:** expressive emotional acting with a stable character identity while the world transforms around her.
- **Civilizations of the Impossible — Aru Vey:** a lived-in citizen of invented societies, not a generic fantasy ruler.
- **Living Blueprint — Tavi Renn:** practical engineer/builder whose actions support mechanical storytelling.
- **The Unseen Connection — Noor Vale:** observant, understated participant in stories about clues and hidden relationships.

These are working design identities. Their final facial geometry, body proportions, costume construction, materials, hair and expressions must be authored and reviewed as original designs.

## Required asset layout

```text
assets/
  base-humans/
    base-human.glb
    base-human.source.json
  characters/
    consequence-engine/ce-eli-kade/
      character.json
      model.glb
      reference/
    feelings-have-physics/fhp-mira-sol/
      character.json
      model.glb
      reference/
    civilizations-of-the-impossible/coi-aru-vey/
      character.json
      model.glb
      reference/
    living-blueprint/lb-tavi-renn/
      character.json
      model.glb
      reference/
    the-unseen-connection/tuc-noor-vale/
      character.json
      model.glb
      reference/
```

The common base model is a technical source, not the finished character. Each channel receives its own derived model and stable character ID. Keep a source/licence record beside every downloaded or derived model.

## Procedure

1. **Acquire a $0 base.** Prefer the MakeHuman/MPFB ecosystem's core CC0 assets. Do not use paid packs, paid DLC, CC-BY packs, or assets with unclear terms. MakeHuman's published licence distinguishes its AGPL application code from its CC0 core graphical assets and exports. MakeHuman 2 is currently an alpha-stage successor with glTF support; verify the exact package and asset licence before use.
2. **Build the neutral human.** Use only verified CC0 core assets. Include a compatible body rig, skin weights, and facial expression controls where available. Save the editable source project as well as the exported model.
3. **Export and inspect.** Prefer a self-contained GLB. If the authoring tool exports glTF plus separate binary/texture files, convert them to GLB without losing the skeleton, materials, or morph targets.
4. **Validate before customisation.** Check file integrity, skeleton/skin, facial morph targets, mesh complexity (maximum 20,000 triangles for the base tier), texture references, and licence manifest. Do not run a checker command unless the checker actually exists in the repository.
5. **Create five separate identities.** Customise face, proportions, hair, clothing, materials, accessories and expression controls according to the character bible. Do not merely recolour one model.
6. **Render stills only.** Produce front, side, back and three-quarter turnarounds, plus neutral and expression reference stills. No video or episode animation at this stage.
7. **Review and approve.** Inspect identity, anatomy, rigging, expression readability, channel fit, rights and phone-size clarity. Only after approval may a character enter production.
8. **Archive everything.** Store the GLB, editable source, reference stills, build settings, hashes, tool versions, and a per-asset licence record under the paths above.

## Important correction to the earlier instruction

The repository currently does **not** contain `references/base-human.md` or `scripts/glb_check.py` on its main branch. The earlier note's command:

```powershell
python scripts/glb_check.py assets\base-humans\yourmodel.glb --tier floor
```

must therefore not be treated as an available command yet. The checker needs to be implemented and tested before it is used.

Also, legacy MakeHuman documentation lists export formats such as DAE and FBX rather than native GLB. MakeHuman 2 documents glTF support, but it is an alpha release. The precise export options, face morph support, and rig content must be verified against the exact build we choose.

## Licensing references

- MakeHuman core assets and derived graphical assets: CC0, according to the project's licence FAQ and licence text.
- MakeHuman/MPFB application code: separate software licences; do not confuse code licensing with exported graphical assets.
- MakeHuman 2 and community packs may contain assets with different licences. Use only individually verified CC0 assets for this project.
- Record the exact source URL, archive/file name, licence, retrieval date, SHA-256, and any required attribution for every included item.

## Production status rule

A design brief is not a model. A downloaded base is not a rigged channel character. A GLB is not approved until its stills, rig, expressions, triangle count, and licence provenance have been inspected. Keep the studio's $0 budget, cloud-first constraint, wordless storytelling policy, and disabled public publishing unchanged.
