# Validation (2026-12-31 IST)
- Blender: 4.2.9 LTS portable installed under ~/workspace/tools (355MB tarball, ~1.1GB extracted). Disk 146G free; RAM 7.8Gi total, <1Gi available during work.
- Reference inspected: 150x150, hand + motorcycle + green field. NO face visible. Hidden/uncertain: everything facial/body.
  Visible traits list therefore = spec text only. Needed for likeness: neutral front, left/right profile, 3/4, smile, eyes-closed, mouth-open, full-body, hands, height, walk/talk video.
- Build: succeeds headless, output/human_final.blend ~13MB, 101 objects, 36 bones, actions IDLE(1-90) WALK(1-33) RUN(1-21) WAVE(1-36) TALKING(1-60) KeyAction.
- Shape keys: Basis, jawOpen, mouthSmileLeft/Right, browInnerUp, eyeBlinkLeft/Right.
- Renders: Cycles CPU 16 samples 432x540 (EEVEE failed: libEGL.so.1 missing). Front/3-4/full-body/walk inspected visually.
  Iterations fixed: bone-parent displacement (switched to armature-modifier rigid skinning), pale skin/shirt, cheek balls, hairline,
  mundu thigh poke-through (split front panels follow thighs + back/side wrap), overexposure.
- GLB: output/exports/human_game.glb ~3.0MB, 65,892 triangles after strand decimation, 1 skin, animations KeyAction/IDLE/RUN/TALKING/WALK/WAVE verified in GLB JSON.
- Honest quality: stylized procedural mannequin-like man with strand hair/beard and navy shirt+mundu. NOT photoreal, NOT Binil's likeness.
  Next for real likeness: supply photos above, then face reconstruction/sculpt + retopology + texture projection + groom refinement,
  smooth weight painting, IK/FK, full facial shapes, mocap/retargeted walk-run.

## Iteration round 2-3 (2026-12-31 IST, parent-inspected defects)
- NOT READY for game / NOT photoreal / NOT Binil likeness. Do not set as game character yet.
- Fixed vs v1: head narrower/longer (156x250mm) with cheek/jaw/chin profile; eyes realistic scale
  (eyeball 25mm, iris 13mm, pupil 5.6mm), lids/brows closer, sclera less white; nose narrower/shorter
  bridge+tip+nostril wings+dark nostrils (no balls); lips thinner/closed, teeth moved inside (no fangs);
  ears smaller/closer; neck visible; hair strands 0.85mm x1700 wavy droop, raised hairline, shorter sides;
  beard 0.65mm x1300 shorter following jaw/sideburns; moustache two-sided thinner strands;
  shoulders/sleeves/limbs slimmer, shirt shoulder-slope to collar+buttons+pocket (no off-shoulder look);
  mundu back wrap widened + per-thigh back panels — back walk render: leg covered, no poke-outside.
- Renders inspected each round: front/three-quarter/full/walk/back (preview_back.png added).
  Round1 defects (white-slit eyes, fringe curtain, off-shoulder shirt, mundu back leg out, teeth fangs)
  fixed in round2; round3 lip/beard/hair polish.
- Exports: human_final.blend ~20MB 109 objects 36 bones; human_game.glb ~4.35MB ~87k tris,
  animations IDLE/WALK/RUN/WAVE/TALKING (+KeyAction) verified in GLB JSON, 1 skin.
- Still limited: primitive-part mannequin anatomy, column nose bridge, pinkish protruding lips,
  moustache reads as dark wedge at distance, beard ring gap at cheeks, stiff boxy mundu panels,
  ball joints, no pores/wrinkles/real groom, rigid skinning.
- Photos needed for likeness: neutral front, left/right profile, 3/4, smile, eyes-closed, mouth-open,
  full-body front/side, hands, height, walk/talk video. Then reconstruction/sculpt/retopo/texture/groom.
