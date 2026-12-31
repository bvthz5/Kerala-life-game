# PROJECT HUMAN — Phase 1-2 honest procedural attempt
NOT photorealistic, NOT identity-verified. No usable face reference was available:
`assets/references/profile_reference_150x150_NOT_FACE.jpg` is a 150x150 hand/motorcycle/field image.
Traits (thick dark wavy hair, dark brows/eyes, moustache, short beard, navy patterned shirt)
come from Binil's written spec only. Outfit in scene/GLB: navy patterned shirt + cream kasavu mundu + sandals.

Blender 4.2.9 LTS portable: `~/workspace/tools/blender-4.2.9-linux-x64/blender`
Build: `blender --background --python scripts/build_all.py`
Render previews (Cycles CPU 16 samples; EEVEE unavailable, no libEGL): `blender --background output/human_final.blend --python scripts/render_two.py`
Export game GLB: `blender --background output/human_final.blend --python scripts/export_glb.py`
Validate: `blender --background output/human_final.blend --python scripts/19_validation.py`

Contents: 1.75m procedural man, collections, strand-curve hair/beard/moustache/brows (converted to mesh for skinning),
eyes (sclera/iris/pupil/cornea/lids/lashes), teeth/tongue, Principled SSS skin approximation, 36-bone armature incl fingers/toes/eyes/jaw,
shape keys jawOpen/mouthSmile L/R/browInnerUp/eyeBlink L/R, actions IDLE/WALK/RUN/WAVE/TALKING (+KeyAction),
cameras front/3-4/profile/closeup/full-body, 3-point lighting, Cycles settings in .blend.
Skinning is rigid (each part weight 1 to one bone) — joints are spheres, deformation is NOT smooth weight painting.
No IK/FK switch, no 52 ARKit shapes, no cloth sim, no scanned textures. See VALIDATION.md.

Kerala Life Game: load `output/exports/human_game.glb` with three.js GLTFLoader, AnimationMixer clips IDLE/WALK/RUN/WAVE/TALKING,
scale is metres/Y-up (1.75m), play WALK/RUN by speed, crossfade. Further optimize with Draco/meshopt + texture bake if needed.
