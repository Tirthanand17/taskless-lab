# B1v10 isolated HD motion benchmark

Use the existing motion-v2 runtime; locally verified Remotion and @remotion/cli 4.0.534. This folder is not imported into the historic Root.tsx. The renderer is silent, review-only, and uses an original illustrated device. No YouTube publishing code or credential is needed.

From the motion-v2 directory (with dependencies installed), render to a separate review folder:
```powershell
# PowerShell, Windows; create the review folder first.
$review = 'C:\path\to\review'
Copy-Item b1v10\smoke.tsx,b1v10\SMOKE_QA.json $review
.\node_modules\.bin\remotion.cmd render b1v10\smoke.tsx B1v10LandscapeSmoke "$review\landscape-motion-v010.mp4" --codec=h264 --crf=18 --concurrency=1
python b1v10\verify_dual_motion.py $review --ffmpeg 'C:\path\to\ffmpeg.exe'
```

The dual verifier requires the exact original vertical-smoke.mp4 whose SHA-256 is in SMOKE_QA.json. Preserve that locally generated artifact for historical evidence; newly rendered files may have different hashes, even with identical inputs, and cannot substitute for it. For a new independent benchmark generate and record new baseline evidence rather than overwriting historical hashes. The MP4s and contact sheets are local review artifacts, not committed media. Python requires OpenCV and NumPy, and FFmpeg (PATH, explicit option, or imageio-ffmpeg fallback).

The verifier validates full decode, frame count, dimensions, FPS, sampled frame change and SHA-256. These are technical checks, not evidence of sharpness, layout quality, voice, accessibility, factual quality, audience retention, or upload authorization.

## v0.2.0 — reusable visual design system (milestone 05)

- `design.json`: native 1080x1920 and 1920x1080 layout tokens, palette, responsive typography and four non-overlapping content regions.
- `visual-system.tsx`: shared Scene, Zone, Kicker, Headline, Surface, Caption, Chip and Rise components. CSS and SVG are rendered at native canvas size; the motion primitive uses frame-based eased interpolation.
- `design-demo.tsx`: original run-length-encoding teaching illustration. Eight input symbols can be written as six characters in the stated toy notation; this is not a claim about actual file sizes. The landscape variant shows explicit run-to-code mappings.
- `verify_design_tokens.py`: native-canvas and safe-rectangle geometry, typography floor, and 12 foreground/background contrast pair checks (minimum 4.5:1). Safe areas are conservative project presets, not a universal guarantee of current YouTube overlays. Validate real phone playback before release.
- `render_design_review.cjs` and `verify_design_review.py`: two native PNG frames per orientation, decoded and hashed, plus a contact sheet. The demo is not a complete episode, does not include sound, and its sample frames do not prove continuous-motion quality.

Run from an installed `motion-v2` runtime:
```powershell
python b1v10/verify_design_tokens.py
node b1v10/render_design_review.cjs C:\path\to\design-review
python b1v10/verify_design_review.py C:\path\to\design-review
```

The renderer and verifier use existing Remotion 4.0.534 / Pillow. The local PNGs and contact sheet are review artifacts; commit only the evidence report. Later milestones must cover real-device overlay checks, topic research, transition quality, asset rights, complete narration/audio, and full playback. Creative parity with the reference reels is not established.

## v0.3.0 — evidence-linked editorial handoff (milestone 06)

This local review-only adapter reuses the existing daily editorial board's subject tokenization. It complements rather than replaces autopilot/source_locked_script_briefs.py and the seven-day research history guard. It does not fetch live trends or call paid providers. The first three evergreen examples were researched against official Python and Git documentation on 2026-11-27; the original claims are paraphrases. The ranking is a manually assigned 0–5 score across the eight existing production criteria (40 points total), not estimated views, search volume or measured audience demand.

Run from the repository root:

```powershell
python -m unittest discover -s motion-v2/b1v10 -p test_editorial_handoff.py -v
python motion-v2/b1v10/editorial_handoff.py motion-v2/b1v10/editorial_fixture.json C:\path\to\new-review.json --receipt C:\path\to\NOV27_RELEASE_RECEIPTS.json
```

The optional receipt must be a local object with rows containing titles; it is treated as supplied history, not authenticated channel proof. The adapter scans existing episode JSON titles, blocks normalized exact and high-overlap title matches, enforces distinct topic families in the daily trio, and leaves slots empty instead of forcing duplicates. It verifies review-date recency relative to the plan date, HTTPS source metadata, evidence references, early proof, distinct topic families and timed storyboard structure. It does not authenticate source contents, rights, semantic originality or full channel history. Output is exclusive-create and review only. Recheck sources and live channel inventory for a new production date; do not simply update a date field.

The report includes reproducible Python float/Decimal and SHA-256 calculations and a clearly marked simulated linear-history bisect demonstration. The scenes bind to candidate/source and demo identifiers, not independently approved final narration. The visual-zone hints refer to v0.2.0 design primitives; actual video assets and scene rendering remain future milestones. No scheduled or published video was modified. Manual topic scoring, fixture choices and duration estimates are editorial defaults.

## v0.4.0 — camera, transitions and asset screening (milestone 07)

- motion-primitives.tsx provides bounded, eased 2.5D perspective camera movement, an explanatory reveal, and a localized focus light. It moves the hero art, not the caption or headline. No perpetual spinner, decorative repeating loop, external 3D model or new paid dependency.
- motion-benchmark.tsx consumes the previously executed SHA-256 A/B example from EDITORIAL_REVIEW_QA.json. The native-HD vertical three-second test shows identical bytes, a changed byte, two actual digest prefixes and the integrity takeaway. This is an original code-drawn SVG/CSS illustration, not recorded application footage or a complete Short.
- motion_quality.py validates a supplied raster asset's exact hash, declared provenance/rights evidence, sufficient source pixel dimensions and a Laplacian edge-detail threshold (25). It does not establish license authenticity; a record remains review-only. Flat intentional graphics may need alternative human inspection; artificially sharpened or upscaled images can evade this heuristic. Native vector art does not require raster upscaling.
- The benchmark checks all 90 decoded frames plus a full FFmpeg decode. Motion checks the hero region only (not changing captions), screens near-static intervals of 0.75 seconds or more and near-repeat fractions of 80% or more at lags 12/15/20/30 frames. This is a bounded review heuristic, not universal loop detection, and valid intentional holds or repetitive instructional demonstrations may need documented review.
- Eight offline tests cover good raster input, hash tampering, missing rights metadata, undersized raster, flat edge detail, frozen frames, repeated sequences and a changing non-repeating sequence. Four sampled frames were visually inspected as a contact sheet. No full human playback or publication approval is recorded.

Reproduce from motion-v2 with the existing local Remotion runtime:

```powershell
python -m unittest discover -s b1v10 -p test_motion_quality.py -v
node b1v10/render_motion_review.cjs C:\path\to\motion-review
python b1v10/motion_quality.py C:\path\to\motion-review --ffmpeg C:\path\to\ffmpeg.exe
```

The hash-linked MOTION_REVIEW_QA.json records the actual vertical render; the MP4 and contact sheet remain local. Landscape reuse of the new camera primitives and integration with complete rendered scenes require pilot validation. Benchmark thresholds and camera bounds are project defaults, not measured audience preferences. The existing publisher and historical videos remain unchanged.

## v0.5.0 — offline narration and measured word captions (milestone 08, technical implementation)

The existing local Kokoro ONNX model and af_heart voice are reused. No new provider, model download, billing, or voice cloning. The four-scene original SHA-256 explanation uses small phrase-level speed adjustments and explicit short pauses; these are editorial choices, not proof of emotional naturalness.

- narration_review.py produces mono 48 kHz PCM, normalized scene audio, integer-frame scene boundaries at 30 fps, local Whisper base word timestamps, raw ASR captions, SRT and a hash-bound QA report. Scene duration follows speech rather than stretching narration to an arbitrary storyboard estimate.
- Actual sample: 581 frames / 929,600 samples / 19.3667 seconds, 60 recognized words and 14 caption cues. Three of four raw scene transcripts match the locked script exactly; the first contains the homophone "bite" for "byte." The raw ASR gate remains false.
- correct_caption_homophone.py permits only that explicitly locked correction. It preserves all observed word timings and the original ASR record. Other mismatches require review. Corrected caption text matches the script; this does not establish pronunciation quality or semantic accuracy of arbitrary ASR corrections.
- word-caption.tsx uses actual word intervals to highlight the active word, and narration-caption-demo.tsx selects the scene by exact audio-derived frame boundaries. Three native-HD stills were rendered and visually inspected in both orientations. This is a timing preview, not a completed animation or proof of full AV playback synchronization.
- Human listening approval, actual pronunciation review, rights approval and final audio-video playback remain pending. This milestone is technically implemented but cannot be counted as fully accepted until the mandatory listening and synchronization review clears.

Local reproduction (existing vendor assets and FFmpeg required; output directory must be new):
```powershell
python b1v10/narration_review.py --assets C:\path\to\existing-kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe --output C:\path\to\new-review
python b1v10/correct_caption_homophone.py C:\path\to\new-review
python -m unittest discover -s b1v10 -p "test_*.py" -v
node b1v10/render_narration_preview.cjs C:\path\to\caption-preview
```

Committed preview fixtures include the exact observed raw and corrected captions and QA reports; the locally generated WAV and preview images remain on the workstation. Do not publish the preview or modify existing scheduled videos. The preferred synthetic voice is a candidate baseline; it is not a human recording.

## v0.6.0 — narration-first original sound design

Owner said the v0.5.0 voice is good for now and requested it be kept (current project conversation). Preserve the exact reviewed narration SHA-256; this is voice acceptance for the current development sample, not approval of later audio mixes, video synchronization, or publication. The earlier raw ASR report remains unchanged.

sound_mix.py reuses the existing original procedural micro-effects from autopilot/polished_sound_design_v2.py. Four accents are anchored to observed words and rounded to exact 30-fps frame/sample coordinates for later visual integration. A quiet original non-melodic tonal bed ducks under speech using a smoothed RMS envelope. No third-party audio recordings, music downloads or paid services. The original narration samples remain the unmodified voice stem. This is a restrained ambient texture, not a full cinematic music composition.

The actual 19.3667-second mix preserves all 929600 samples, including after AAC encoding and decoding. FFmpeg measures integrated loudness and true peak; the encoded speech is independently transcribed using the existing offline Whisper base model. The numerical screening thresholds are engineering defaults, not evidence of perceived sound quality or viewer retention. Visual event alignment, subjective mix listening, final rights and publication approval remain pending.

Reproduce using the existing local v0.5.0 WAV and FFmpeg:
```powershell
python motion-v2/b1v10/sound_mix.py --narration C:\path\to\narration.wav --output C:\path\to\new-mix --ffmpeg C:\path\to\ffmpeg.exe
python motion-v2/b1v10/verify_encoded_speech.py C:\path\to\new-mix
python -m unittest discover -s motion-v2/b1v10 -p "test_*.py" -v
```
Audio files remain local; only QA reports and code are committed. The next full Short must use the same frame-bound event plan and independently verify rendered synchronization and review the final mix.

## v0.7.0 — integrated SHA-256 Short pilot

The first complete review-only pilot combines native 1080x1920 Remotion motion graphics, actual SHA-256 example values, the existing accepted voice, original sound mix and observed word captions. The four scenes use exact audio-derived frame boundaries and all four planned sound events produce measured visual changes at their target frames. No external imagery or music was added.

Local reproduction (existing dependencies and v0.6.0 audio required): copy the pilot source and its imported dependencies into the existing installed Remotion workspace, then run node render_short_pilot.cjs short-review-v070. From this repository's motion-v2/b1v10 directory run python verify_short_pilot.py <review-directory> --mix <v0.6.0 mix.m4a> --ffmpeg <ffmpeg.exe>. The verifier muxes without audio re-encoding, checks full decode, compares actual decoded PCM (not WAV metadata), measures loudness and hero-region motion, and produces SHORT_PILOT_QA.json and a 20-frame contact sheet.

Actual pilot: 581 frames at 30 fps, 19.3667 seconds; 929600 audio samples identical to the reviewed encoded mix after decode; -16.86 LUFS, -1.96 dBTP, no clipped samples. All four scenes clear the existing freeze/repetition screening heuristics. Representative frames inspected, not a claim of full subjective playback. The full-length hash reveal is animated and the final example labels a matching prefix rather than implying that prefix equality proves integrity. All 64 characters must be compared. The layout retains conservative Shorts UI margins; full phone playback and sound listening remain owner review tasks. The final MP4 and contact sheet are local artifacts, not committed media or approved releases.

## v0.8.0 — integrated long-form Git bisect pilot

The controlled disposable repository contains 16 actual commits. Git bisect found revision 11 after tests of 7 (good), 11 (bad), 9 (good), and 10 (good). The test is a real Python assertion; the first failing commit changes return 42 to return 41. The bisect session was reset. No production repository was used as the experiment.

The workstation had about 600 MB available RAM at the start. The pilot uses a lighter Pillow native-HD illustration / FFmpeg camera-crop and ASS caption path instead of a full Remotion long-form render. The existing style, Kokoro model, voice, speech-based scene clock and original procedural micro-effects are retained. Seventeen planned visual states illustrate the actual experiment; the image sequence is an original explanatory illustration, not recorded terminal footage. Intra-scene reveal timings are editorial subdivisions of the measured scene boundaries, not independently verified word-level semantic synchronization.

Actual render: 1920x1080, 30 fps, 3360 decoded frames, 112 seconds; 5376000 decoded audio samples, -16.66 LUFS, -1.82 dBTP, zero clipped samples. Nine representative frames inspected. The raw narration ASR screen did not pass for the hook (0.8923); the caption correction record preserves the observed technical spelling / numeral changes, including merging observed adjacent intervals for "Git bisect". This is not proof of pronunciation or subjective audio quality. Full playback, per-scene motion quality, caption listening verification, and release acceptance remain pending.

Reproduction from motion-v2/b1v10 with the existing local assets:
```powershell
python git_bisect_demo.py C:\path\to\new-demo
python long_narration.py --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe --output C:\path\to\new-audio
python render_long_pilot.py --audio C:\path\to\new-audio --demo C:\path\to\new-demo\GIT_BISECT_DEMO.json --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
Evidence reports are committed; MP4 and intermediate media remain local. No publication or changes to existing YouTube schedules.

## v1.0.0-rc1 — final readiness audit, not a production release

The final readiness checker validates the exact local Short and long pilot hashes, existing decode evidence, native resolution, frame/sample clocks, absence of clipped samples and rejection of unsigned media by the existing publisher approval function. It checks that tracked changes from the B1v10 baseline are confined to the isolated development directory and the version tracker. This does not re-run full subjective playback or make the illustrative pilots comply with the existing real-software capture requirement.

Historical regression: 50 of 51 native offline tests passed on the workstation. The real symlink test could not be executed because Windows denied symlink creation (WinError 1314). A separate mocked symlink rejection check exercised the unchanged production validator successfully; this is not a substitute for the real filesystem test on a capable runner. All 45 B1v10 offline tests passed. No Windows permissions, existing publisher code, publishing workflows, production branches or schedules were modified.

The release stays at REVIEW_ONLY_HOLD. The exact owner-approved voice is retained as a preference, not a final-media approval. Remaining work: full playback and mobile review of both exact videos, pronunciation/mix review (long raw hook ASR failed even though corrected caption tokens match the script), factual and rights clearance, actual recorded software proof to satisfy the historical Branch 1 gate, second Short, fresh source and channel duplicate checks, and integration into the existing approval/publisher path. No approval is synthesized.

After approved future publication, use the existing private Studio analytics workflow at 24, 72 and 168 hours. Compare separate age-matched Short and long-video cohorts, retaining missing metrics as missing; baseline values are historical observations only. No live metrics or performance improvements are claimed here.

Reproduce with the existing local media and a new output path:
```powershell
python motion-v2/b1v10/final_readiness.py --short C:\path\to\short.mp4 --long C:\path\to\long.mp4 --output C:\path\to\new-readiness.json
```
This is a release candidate for the development toolkit, not a daily production release. Technical audit implementation is complete; milestone 12 acceptance remains open.

## v1.0.0-rc2 — actual Windows console proof integrated into Short

Recorded a dedicated classic Windows console window executing Python hashlib on two locally generated one-byte files, A and B. Only the uniquely titled console window was captured via Pillow HWND capture, never the desktop. The second capture enlarged its font to produce 870x692 actual pixels; 120 recorded frames at 12 fps, three measured state changes and both full SHA-256 digests verified. The initial 522x420 capture was superseded. No third-party footage or private input.

The original v0.7.0 MP4 remains untouched. The RC2 integration downsizes the live capture to 720x572, maps the observed three state changes (source frames 25/49/73) to the four audio-derived scenes, and retains the existing headline, proof panel, captions and audio. Time remapping and duplicated frames for reading holds are disclosed; this is not real-time footage at 30 fps. Actual output is 1080x1920, 581 frames, 19.3667 seconds, 929600 identical decoded PCM samples, -16.86 LUFS and zero clipped samples. Initial exports were rejected for 1856 missing audio samples and a one-frame shortfall; separate silent encoding, stream-copy muxing and overlay EOF handling fixed those defects. Eight representative frames were inspected. Full terminal text remains relatively small on mobile, and the original motion-art quality is reduced in favor of proof; selective crop and visual storytelling require further polish.

The historical validator accepts only its exact xvfb_xterm_ffmpeg_live receipt. The Windows receipt is NOT represented as that receipt. The legacy capture validator and full creative policy (including an explicit fix beat) have not passed. This is a review-only capture integration, not an approval or publishing path. Long-form real footage, second Short, creative review, factual/rights clearance and daily production integration remain pending. No changes to the existing publisher or schedules.

Local reproduction from motion-v2/b1v10, using unique new output paths and existing FFmpeg:
```powershell
python capture_sha256_console.py --out C:\path\to\new-capture --ffmpeg C:\path\to\ffmpeg.exe
python integrate_real_short.py --capture C:\path\to\new-capture --pilot C:\path\to\original-short.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
The capture requires an interactive Windows session, classic console window and Pillow with HWND capture support. Reports are committed, local media stays on the workstation.

## v1.0.0-rc3 — real Git console footage in long pilot

Re-executed the actual Git bisect experiment in an isolated local clone of the exact original 16 commits. The observed revision sequence is 7, 11, 9, 10, and the same first bad commit is identified; reset was verified. Eight distinct console pages were recorded via the dedicated HWND-only capture path at 870x494, 12 fps, 192 frames. Page handshakes omit the command execution wait between pages; the video contains live result screens, not an uninterrupted realtime recording. No personal input or production repo mutation.

The long pilot embeds eight selected excerpts at native capture dimensions without upscaling, alongside existing explanatory diagrams and captions. Reading holds extend captured frames to 29.9667 seconds in the 112-second output. Actual final media: 1920x1080, 30 fps, 3360 decoded frames, 5376000 decoded PCM samples identical to the prior pilot, -16.66 LUFS, -1.82 dBTP and zero clipped samples. Full FFmpeg decode passed; eight sampled overlay regions match the corresponding source pages with mean grayscale error below 0.07 and lower error than any other page. Ten representative frames inspected. The initial run reached report creation but failed on a missing loudness import; fixed and reverified the existing encode using --verify-existing. This is a technical capture integration, not full subjective playback, proof of exact semantic word sync, or owner release approval.

Mobile legibility remains limited by small terminal text at phone scale. The next creative pass should selectively crop/reframe actual evidence and preserve large original explanatory text rather than merely enlarging low-resolution footage. Existing Linux receipt validation and full creative policy have not passed; the Windows method is explicitly different. Long narration raw ASR and full playback reviews remain outstanding, as do the second Short and daily workflow integration. No publishing or schedule mutations.

Reproduce from motion-v2/b1v10 with the original disposable demo repository and local FFmpeg:
```powershell
python capture_git_console.py --out C:\path\to\new-capture --repo C:\path\to\demo-repo --evidence GIT_BISECT_DEMO.json --ffmpeg C:\path\to\ffmpeg.exe
python integrate_real_long.py --capture C:\path\to\new-capture --pilot C:\path\to\original-long.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
To independently recheck an existing output directory, append --verify-existing to the second command. The media is retained locally and evidence reports are committed.

## RC4 — mobile-focused hybrid Short (first creative pass)

The RC2 terminal-heavy Short is retained. This alternate uses the v0.7 animated hero and real captured evidence from the RC2 source, cropped to five panels. Magnification of 1.35x to 2x is intentional for readability and does not add source detail. Evidence appears in stages: A, both inputs, hash A, both hashes, and the match result. Four reveal starts follow the existing sound-event frames; hash A follows the original animation's first digest reveal. The hook remains the original animated illustration. No voice or audio change.

Verified final 1080x1920 export: 581 frames, 929600 identical PCM samples, zero clipping, five sampled recorded crop matches, six visually inspected 360-pixel-wide previews. The initial three-panel variant disclosed results ahead of the animated reveal and was superseded. The full-hash panel remains dense and its reading time is short; the second input reveal is also brief. No claim of full mobile playback, cinematic reference parity, human acceptance or improved retention. Long-video creative polish is still pending. This is a review candidate, not a release.

Run with the exact original v0.7 Short and RC2 capture:
```powershell
python focus_short.py --capture C:\path\to\ACTUAL_SHA256_CONSOLE.mp4 --pilot C:\path\to\original-short.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
See FOCUS_SHORT_QA.json. No publisher changes or upload authorization.

## RC4 phase 2 — focused long-video evidence and readability

The original v0.8 and RC3 exports remain intact. The RC4 alternate uses the original narrated v0.8 pilot with eight focused evidence inserts drawn directly from the recorded RC3 console video. Each insert pairs a held, magnified capture frame with a large native-typography outcome and plain-language interpretation. Magnification ranges from 1.63x to 2x; it improves display size, not underlying capture detail. The original explanatory diagrams remain between inserts. The earlier opening screen disclosed the first bad revision; RC4 restores the original opening and shows only the recorded endpoint line during setup. The decisive code-change crop appears in the result scene. The captured images are held excerpts, not continuous terminal playback.

Actual export: 1920x1080, 30 fps, 3360 frames, 112 seconds. Full AV decode passed; 5376000 decoded PCM samples identical to the v0.8 pilot, zero clipped samples, -16.66 LUFS and -1.82 dBTP. Eight sampled crop comparisons have mean grayscale error below 1.09. Ten representative 480px-wide previews inspected. Existing captions are retained and remain relatively small on phones. Full playback, semantic cue alignment, raw ASR pronunciation review, reference parity, and subjective mobile acceptance remain open. No retention improvement is claimed.

Reproduction from motion-v2/b1v10:
```powershell
python focus_long.py --capture C:\path\to\ACTUAL_GIT_CONSOLE.mp4 --pilot C:\path\to\original-long.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
See FOCUS_LONG_QA.json. Both existing pilots now have an initial creative-polish alternate; the second Short, production validator integration, daily workflow and final release acceptance remain pending. Review only; no publisher or schedule changes.

## RC5 — second complete Short: Python floating-point precision

The initial two-Shorts/one-long review set is complete. The second Short uses a new original script with the established offline Kokoro af_heart model and voice, measured word intervals, native 1080x1920 artwork, progressive visual states, and the original procedural sound effects. The real console recording is captured from a uniquely titled isolated Windows console only. Three executed Python examples demonstrate 0.1+0.2, Fraction.from_float(0.1), and Decimal constructed from strings. The actual results are recorded in FLOAT_CAPTURE_QA.json. No external footage is used. The source reference for the evergreen topic remains the official Python floating-point tutorial (https://docs.python.org/3/tutorial/floatingpoint.html) in the prior editorial handoff.

Actual final output: 661 frames at 30 fps, 22.0333 seconds, 1057600 decoded audio samples at 48 kHz, -16.73 LUFS, -1.95 dBTP and no clipping. All 53 ASR words match the script after token normalization. One stray hyphen was removed without altering timestamps; raw captions and corrected evidence are preserved. Three sampled recorded crops match the expected resized source with mean grayscale error below 1.09. The initial version's progress indicator was moved inside the safe region. The initial four 360px-wide frames were visually inspected; final automated checks passed. Real evidence is held cropped capture frames, not uninterrupted live footage. Original graphics use a small number of staged visual changes, not continuous cinematic animation. The precision gap in the number line is explicitly exaggerated for explanation, and Decimal arithmetic limits are disclosed. Full human playback and comparison to the reference reels are still required; no performance claim.

Reproduce from motion-v2/b1v10 with existing local FFmpeg and offline speech assets, each output path new:
```powershell
python float_narration.py --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe --output C:\path\to\new-audio
python capture_float.py --out C:\path\to\new-capture --ffmpeg C:\path\to\ffmpeg.exe
python render_float_short.py --audio C:\path\to\new-audio --capture C:\path\to\new-capture --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
The Windows capture still does not satisfy the legacy Linux-specific receipt validator. All three pilots remain review-only. Fresh daily topic/inventory check, production validator compatibility, existing workflow integration and final approvals remain pending. No publisher or schedule changes.

## RC6 — Windows capture and production review adapter

production_review_rc6.py is an explicit review-only entry point for the three committed B1v10 pilot identities. It verifies exact source and final file hashes, source script evidence, recorded results, linked QA reports, crop screening evidence and frame/sample clocks. It independently decodes each capture and final MP4 with FFmpeg, inspects video dimensions/fps, decodes audio at 48 kHz for sample count/clipping and remeasures integrated loudness and peak. It calls the unchanged historical creative validator with a truthful mixed/illustrated scene draft, and checks that the existing exact-video publisher approval function rejects unsigned media. It does not alter the historical Linux-specific receipt schema, generate approval, or call YouTube. The catalog is limited to the three existing pilots; it is not a generic authenticated Windows receipt or a production publisher integration. The receipt reports are committed trust anchors, not signed proof; crop checks here verify the linked existing observations rather than reperform every crop comparison.

Actual independent checks: SHA-256 581 final/120 capture frames, 929600 audio samples; float 661/72 frames, 1057600 samples; Git bisect 3360/192 frames, 5376000 samples. All full decodes passed, with zero clipped samples. Integrated loudness -16.86/-16.73/-16.66 LUFS respectively. All three legacy creative checks rejected the mixed illustrative evidence; first recorded evidence appears at 5.2, 3.4 and 17.9 seconds respectively, missing the existing two-second opening-proof target and three-second action target. The truthful draft is not a full signed editorial brief. Full playback, complete creative beat requirements, pronunciation, factual/rights clearance, general Windows receipt compatibility and production integration remain open. No live audience improvements claimed.

Reproduce per pilot from motion-v2/b1v10 using existing exact local files:
```powershell
python production_review_rc6.py --pilot sha256 --capture C:\path\to\capture.mp4 --video C:\path\to\final.mp4 --ffmpeg C:\path\to\ffmpeg.exe --output C:\path\to\new-report.json
```
Other catalog keys: float and git. See RC6_PRODUCTION_REVIEW_QA.json. CLI path handling preserves direct symlink detection; no claim of an adversarial filesystem sandbox. Native Windows symlink creation remains restricted and the symlink unit test is mocked. New offline tests exercise method and approval spoofing, tampering, clocks, crop evidence and the legacy policy. Existing production files and schedules remain untouched. Next: proof-first editorial revision, generalized receipt integration and daily review workflow.

## RC7 phase 1 — opening evidence timing

proof_first_rc7.py creates separate review variants of the three exact RC6 pilots, with two focused, held recorded-output panels beginning at frame 0 and frame 60. SHA-256 shows actual differing hash prefixes then the recorded file reads; float shows actual sum then the equality test; Git shows the actual bisect selection then the recorded first midpoint test, without disclosing the first bad commit. The new inserts use genuine captured frames with explicitly labeled original typography; they are not uninterrupted live action. Original narration, captions, durations and decoded PCM remain identical. All three outputs independently pass complete FFmpeg decode, exact frame/sample counts, loudness/peak checks and six sampled opening-region comparisons each (start, middle, end of each insert).

Measured first evidence timings improve from 5.2/3.4/17.9 seconds to frame zero for SHA/float/Git respectively. This passes the opening evidence timing screen only; the unchanged legacy creative requirement remains blocked (held/illustrative visuals, action/beat validation). Opening stills inspected; the float opener retains the old 'predict the output' prompt below the already disclosed answer, an editorial inconsistency to correct before acceptance. SHA opening also reveals the hash result before its question resolves; evaluate whether the hook should ask why rather than whether. No retention improvement claimed. No generic receipt support, daily scheduler integration or release approval is created. Existing production code and YouTube schedules remain untouched.

Reproduce from motion-v2/b1v10 using exact RC6 inputs and a fresh output path:
```powershell
python proof_first_rc7.py --pilot sha256 --capture C:\path\to\capture.mp4 --video C:\path\to\RC6-pilot.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
Other keys: float and git. See RC7_OPENING_QA.json. Next correct residual opening copy, validate actual action/complete beat sequence, generalize review receipt and integrate daily review workflow.

## RC7 phase 2 — opening copy and daily local review intake

Both Shorts were re-encoded from the exact RC7 phase 1 exports with corrected opening header and proof copy. The previous float prediction prompt was replaced by an explanation question, and the SHA opening asks why the hash differs rather than merely whether. Both retain exact decoded PCM and pass complete decode and six sampled opening evidence-region comparisons each. The Git pilot remains the exact RC7 phase 1 output. No full subjective playback or creative acceptance is claimed.

daily_review_rc7.py defines a closed Windows capture review receipt schema, with exact capture byte/hash, method, dimensions, clock, fixture/local-only scope, source report hash and explicit no-release fields. It can check the identity of an arbitrary conforming local receipt, but an unknown receipt cannot establish genuine provenance by hashing alone. For this batch, known source receipt hashes and capture hashes come from the committed RC6 catalog. It independently decodes the capture and final video, checks audio/loudness and rejects unsigned media. The existing legacy Linux receipt and creative gate remain unchanged. The adapter does not authenticate human approval.

The actual local run used the existing daily planner slot definitions for an illustrative review date 2026-11-28 IST. SHA at 11:00, Git at 16:00, float at 20:30. Three technical passes, zero release-ready videos. Distinct file hashes and episode IDs checked within the batch only; no live channel inventory or fresh topic research was performed. No uploads, schedules or auto-publishing. This is a repeatable local review intake for the known three pilots, not unattended generation of new daily videos or a production scheduler. Next steps: real action and complete narrative beats, fresh topic/inventory checks, owner playback/facts/rights approvals and existing publisher handoff.

Reproduce from motion-v2/b1v10 with local RC7 media:
```powershell
python daily_review_rc7.py --day 2026-11-28 --media-root C:\path\to\b1v10-dev --ffmpeg C:\path\to\ffmpeg.exe --output C:\path\to\new-report.json
```
See RC7_EDITORIAL_QA.json and RC7_DAILY_REVIEW_QA.json.

## RC8 phase 1 — continuous actual Python recording and six-beat creative brief

A new scripted local Python float experiment records the dedicated classic Windows console continuously (no page handshakes or inserted source stills). It executes the actual arithmetic and comparison expressions, the exact stored fraction and decimal-string alternative. The first 12fps capture was rejected for timing drift; the 10fps retry passed with 221 sampled frames and maximum lag 0.046 seconds. The actual calculation output and equality result change on screen within three seconds. The commands are printed by the controlled demo script, not human keystrokes. Static reading periods are real, not evidence of continuous motion.

The 22.0333-second Short uses the recorded window throughout, with supplemental native graphic notes. Final 1080x1920/30fps export: 661 frames, 1057600 PCM samples identical to RC7, full decode and nine sampled capture-region matches; no audio clipping. The unchanged legacy creative brief validator passed the six roles (hook, demonstration, cause, fix, payoff, takeaway); this validates the structured brief and not subjective creative quality. The hook ends at 1.5s, demonstration starts at 1.5s, and declared payoff at 16.8s. Observed terminal changes are tracked separately. Some annotations slightly anticipate the live output (equality note begins at 1.5s, recorded output follows around 1.8s). The recorded window is downscaled for the vertical layout, and terminal text remains small in 360px previews; nine representative frames inspected, not a full listening/playback approval. The legacy Linux capture receipt remains incompatible; no release or publishing authority. Remaining: other two videos, mobile framing and creative polish, fresh topic and channel inventory, generalized daily production and exact approved handoff.

Reproduce with the existing RC7 float editorial MP4 and offline FFmpeg:
```powershell
python capture_live_float_rc8.py --out C:\path\to\new-capture --ffmpeg C:\path\to\ffmpeg.exe
python render_live_float_rc8.py --capture C:\path\to\new-capture --prior C:\path\to\EDITORIAL_REVIEW.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
Evidence is stored in RC8_LIVE_CAPTURE_QA.json, RC8_LIVE_SHORT_QA.json and RC8_CREATIVE_BRIEF.json. No publisher or schedule changes.

## RC8 phase 2 — continuous SHA-256 Short

The second Short now has a continuous first-party Windows console recording, without inserted still frames or page handshakes. Two generated one-byte files are hashed and compared to a saved trusted original digest, with actual full 64-character equality comparisons. The opening hash prefixes appear at 0.6 seconds and the first file read at 1.9 seconds in the recorded source. The capture passed at 10 fps, 194 frames, 0.038 seconds maximum sample lag. The final video retains the exact prior RC7 soundtrack and captions, and magnifies a 620x350 crop to 792x448, avoiding the unused right/bottom console area without claiming new source detail.

Final 1080x1920/30fps export: 581 frames, 929600 identical PCM samples, full decode and nine sampled source region comparisons. Six-beat legacy structured creative brief passes (hook 1.5 seconds, demonstration begins 1.5 seconds, actual recorded file read at 1.9 seconds, declared payoff 14.7 seconds). The fix is an integrity verification method rather than a repair operation. Nine phone-width frames inspected. The actual software output is script-driven, not human keystrokes; supporting notes are editorial, and some static space remains during holds. The earlier SHA byte/bite raw ASR ambiguity remains subject to listening review. No legacy Linux capture receipt compatibility, human playback or release approval is claimed. Both Shorts now have valid structured creative briefs; the long video still needs the continuous demonstration treatment. No new topics, unattended daily generation, uploads or schedules.

Reproduce using existing RC7 SHA editorial MP4 and local FFmpeg:
```powershell
python capture_live_sha_rc8.py --out C:\path\to\new-capture --ffmpeg C:\path\to\ffmpeg.exe
python render_live_sha_rc8.py --capture C:\path\to\new-capture --prior C:\path\to\EDITORIAL_REVIEW.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
Evidence: RC8_SHA_CAPTURE_QA.json, RC8_SHA_SHORT_QA.json, RC8_SHA_CREATIVE_BRIEF.json.

## RC8 phase 3 — continuous Git bisect, repair and retest

The 16-commit controlled Git experiment was repeated in an isolated clone. The failing and passing endpoints were actually tested; Git selected revisions 7, 11, 9 and 10, identified revision 11, and reset to revision 15. The example was manually repaired by restoring return 42 in the disposable clone, and the same Python test returned exit code 0. The original fixture remained unchanged. An independent retest also passed in an earlier disposable clone.

The first three capture attempts failed for a transient blank refresh, a Windows HWND capture error, and 391ms timing deviation (350ms limit). The final successful capture reduced the source rate to 6 fps, retained the unchanged timing threshold, logged raw timestamps and bounded window-only retries, and used lighter per-frame screening. Actual continuous capture: 870x494, 672 frames over 112 seconds, maximum deviation 72.67ms, no blank frames or grab retries. The first failed result appears at 0.5s and the passing endpoint at 2.0s. First-bad commit appears at 72.167s, repair at 79.667s and retest at 82.667s. Commands are script-driven, not human keystrokes; reading holds are real.

Final 1920x1080, 30fps, 3360 frames, full decode, 5376000 original PCM samples exactly preserved, -16.66 LUFS, -1.82 dBTP, zero clipping. Fourteen sampled source comparisons passed, with grayscale errors below 3. Thirteen original side-panel states and revision-range illustrations follow completed recorded events; the deliberate result-label delay means the previous result can briefly remain beside the new output. The structured six-beat creative validator passed (declared payoff at 82.8s). This verifies the brief, not human playback or release approval. Fourteen reduced-size frames inspected; terminal and captions remain small on phones and the continuous terminal layout has substantial reading holds. Raw long narration ASR remains unresolved. Both Shorts and long video now pass the structured creative brief schema, but the legacy Linux capture receipt remains incompatible. No fresh topic research, unattended generation or publication is authorized.

Reproduce from motion-v2/b1v10 with the prior disposable demo repo, RC7 long MP4 and local FFmpeg:
```powershell
python capture_live_git_rc8.py --out C:\path\to\new-capture --repo C:\path\to\demo-repo --evidence GIT_BISECT_DEMO.json --ffmpeg C:\path\to\ffmpeg.exe
python render_live_git_rc8.py --capture C:\path\to\new-capture --prior C:\path\to\PROOF_FIRST_REVIEW.mp4 --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
Evidence: RC8_GIT_CAPTURE_QA.json, RC8_GIT_LONG_QA.json, RC8_GIT_CREATIVE_BRIEF.json. Existing publisher and schedules unchanged.

## RC9 phase 1 — production capture validator compatibility

The existing autopilot.branch1_recovery.verify_capture entry point and CLI now support an explicitly distinct FLOWMINUTE_B1_WINDOWS_CONTINUOUS_CAPTURE_V2 receipt, with a required --windows-evidence file. The original Linux branch remains unchanged except that it rejects an extraneous Windows evidence argument. The Windows path binds exact capture bytes/hash, canonical creative brief hash, evidence report hash and source script hashes, checks closed receipt fields, recording scope, clock, sample timing and observed opening changes. These are review identity and log consistency checks, not authenticated provenance or approval. The source evidence must be stored beside the named scripts. The legacy release manifest, publishing and scheduling paths have not been changed. Generic schema support does not mean arbitrary recordings are trusted.

review_batch_rc9.py checks the committed RC8 evidence anchors, calls the existing validator via the new method, independently decodes all three source captures and final MP4s, checks format/sample counts/loudness/clipping, binds the existing creative briefs and verifies that the unsigned publisher approval is rejected. The actual run for 2026-11-28 uses the existing daily slot definitions. All three pass technical and structured creative review; zero release-ready. There were 1087 source frames and 4602 final frames decoded. No new topic research, channel inventory checks, human playback, authenticated provenance, unattended generation, publisher handoff or schedule changes. Earlier RC8 reports retain their historical Linux incompatibility flags; this is a new Windows receipt path, not relabeling them.

Reproduce from motion-v2/b1v10:
```powershell
python review_batch_rc9.py --day 2026-11-28 --media-root C:\path\to\b1v10-dev --ffmpeg C:\path\to\ffmpeg.exe --out C:\path\to\new-review
```
The individual receipts can be verified from repository root via python -m autopilot.branch1_recovery --creative ... --capture ... --capture-receipt ... --windows-evidence ... . See RC9_BATCH_QA.json. Next: fresh topic research and actual inventory checks, reusable generation pipeline and exact human review before any publishing.

## RC9 phase 2 — fresh topic research and first new daily Short

Three different original topics selected using official Python zipfile/pathlib and SQLite expression documentation, manually checked 2026-11-27. The free vidIQ account reported 111 public videos, 2,600 views and 6 subscribers; owned upload lookup was refused for exhausted credits (refill December 2). Public yt-dlp video and Shorts listings returned zero rows; not treated as a complete inventory. 185 repository and local dated episode/schedule manifests were screened, no matching title/alias flags, zero unreadable manifests. This is historical duplicate screening, not live uniqueness or demand evidence. Topic selection is editorial judgment, not measured trend ranking. Three isolated experiments passed: ZIP corruption despite successful archive listing, SQL NOT IN with NULL vs NOT EXISTS and filtered NOT IN, and pathlib with_suffix vs actual rename with unchanged contents.

The source-driven topic bank, local experiment receipts and six-beat narration specs are reusable. A new spec-parameterized narration CLI preserves Kokoro af_heart and measured offline ASR timing. The original ZIP cause line scored 0.7273; revised wording passed all six normalized token checks, 21.5333s. Path narration also passed all six, 21.9667s. SQL narration is 102.2667s, raw ASR failed on spoken digits vs numeral tokens and contains not/knot ambiguities; keep the long video on narration hold. No human listening claim.

The path topic now has a real continuous local capture and generated native 1080x1920 30fps review MP4, rather than an RC8 pilot reuse. First capture rejected for low opening pixel change; revised live output includes returned path and original filename, actual file state verified again. Successful capture 132 frames at 6fps, 78ms maximum timing lag, one brief blank refresh logged. Final 659 frames, exact 1054400 decoded audio samples, -16.76 LUFS, -1.97 dBTP and no clipping; sampled real source matches and opening action checks passed, existing creative and Windows receipt validation passed. First render displayed production direction copy, replaced with viewer-facing notes in the second export. Initial contact sheet inspected; final render independently decoded. This is a reusable first-topic rendering path, not yet a general three-video unattended generator: the ZIP and SQL capture adapters and landscape renderer remain to be implemented. No claim of premium visual parity or retention improvement. No YouTube upload, schedule or approval.

Reproduce from motion-v2/b1v10, fresh output directories:
```powershell
python daily_topics_rc9.py --day 2026-11-28 --local C:\path\to\existing-local-workspace --out C:\path\to\new-day
python narration_daily_rc9.py --spec C:\path\to\new-day\path_suffix\narration_spec.json --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe --output C:\path\to\new-day\path_suffix\audio
python capture_daily_rc9.py --topic path_suffix --narration C:\path\to\new-day\path_suffix\audio\NARRATION_REVIEW_QA.json --out C:\path\to\new-day\path_suffix\capture --ffmpeg C:\path\to\ffmpeg.exe
python render_daily_rc9.py --topic path_suffix --day 2026-11-28 --folder C:\path\to\new-day\path_suffix --capture C:\path\to\new-day\path_suffix\capture --out C:\path\to\new-day\path_suffix\render --ffmpeg C:\path\to\ffmpeg.exe
```
Evidence: RC9_TOPIC_RESEARCH_QA.json and RC9_PATH_SHORT_QA.json. Media remains local. The other two topics remain unrendered. Live inventory, human review and release approval are mandatory blockers.

## RC9 phase 3 — complete fresh review batch

The ZIP Short and SQL landscape long video now join the previously rendered path_suffix Short. The first-party, disposable ZIP experiment opens the archive, lists note.txt, detects the damaged file, computes the changed CRC, and checks both copies. The SQL experiment executes NOT IN, NOT EXISTS, filtered NOT IN and a separate outer-NULL case; the two corrected filters agree on IDs 1, 3 and 4 in the initial fixture. No customer data is used.

The original SQL narration was held at 102.2667s; a shorter 59.3s script passes the existing ASR screen, with five exact normalized scene matches and one "block" versus "blocked" discrepancy. The corrected caption preserves the observed word interval and matches the revised script; raw ASR remains archived and human listening is still required. The landscape export is classified as long by 16:9 format, despite its shorter duration. ZIP and SQL use new capture/renderer modules so prior hash-bound source evidence is not overwritten. Source captures use 6 fps; ZIP timing deviation 99.33ms and SQL 36.33ms, no blank frames or retries. Both final videos are 30fps with full decode, sampled capture comparisons and audio checks. Reduced-size contact sheets inspected; terminal text remains small and some holds are static. Editorial notes sometimes precede the actual result by a fraction of a second; they are not raw evidence. The three-video batch verification binds the exact media, capture, brief, narration, scripts and receipt reports, rejects duplicates and unsigned releases, and maps to the existing review slots for 2026-11-28 IST. All three fresh videos passed technical review; none is release-ready.

Reproduce the batch check with the local artifact folders:
```powershell
python fresh_batch_rc9p3.py --day 2026-11-28 --path C:\path\to\fresh-daily-rc9\path_suffix --zip C:\path\to\fresh-daily-rc9-r2\zip_crc --sql C:\path\to\fresh-daily-rc9-r3\sql_null --output C:\path\to\new-report.json
```
See RC9_FRESH_BATCH_QA.json and linked per-topic reports. This completes the first new three-video review batch, not unattended daily regeneration or live channel uniqueness. The existing historical inventory limitation, subjective playback/rights/facts approval and exact publisher handoff remain. No upload or schedule change.

## RC10 phase 1 — restartable daily review runner

run_daily_rc10.py orchestrates the registered Nov 28 three-topic set through actual fixture execution, spec generation, audio, capture, render and final batch validation. Each stage writes an atomic local journal checkpoint with exact report hash, execution mode and UTC timestamps. A workspace lock prevents simultaneous writers. On resume each completed stage is revalidated rather than relying on the checkpoint alone; incomplete directories are retained and require explicit inspection/quarantine before retry. Stale locks require operator inspection. The code refuses an unregistered date before creating a workspace, so this catalog cannot be automatically relabeled as fresh topics.

Actual hybrid run: all nine stages completed, seven adopted verified artifacts, ZIP capture and render generated automatically. ZIP continuous recording passed at 6 fps with 57.67ms maximum sample lag, no blank frames or grab retries. All three final review artifacts verified and exact unsigned-release rejection retained. An actual second invocation without seed arguments revalidated all nine completed stages and left the batch report hash unchanged. A Nov 29 attempt was refused before creating its workspace. Failure and concurrency behavior tested separately with isolated fixtures. This is a local, explicitly invoked orchestration test, not a scheduled job or a clean all-new three-video run. New topic registration, generalizing the capture adapter, full live channel inventory, human playback and publisher approval remain outstanding. Source files used by the prior RC9 reports are unchanged.

Run from motion-v2/b1v10 with existing Windows dependencies and a new local workspace:
```powershell
python run_daily_rc10.py --day 2026-11-28 --workspace C:\path\to\review-workspace --local C:\path\to\historical-workspace --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe
```
To reproduce the hybrid run, supply --seed-root pointing to the original b1v10-dev directory and --seed zip_crc=audio --seed sql_null=render --seed path_suffix=render. To resume, run the same command without seed arguments; a completed stage is reused only if verification succeeds. See RC10_RUN_QA.json and RC10_ZIP_* evidence. No uploads or schedules.

## RC10 phase 2 — second registered date and reusable capture/render adapters

The November 29 registered topic bank contains three new researched topics: shared dictionary list values, LEFT JOIN filtering, and consecutive groupby runs. Official Python and SQLite references were checked on 2026-11-27. All three fixtures executed successfully. Historical duplicate screening covered 185 manifest rows plus the three November 28 registered topics, with zero matches; live inventory and measured demand are not established. Unregistered dates are refused. Registration still requires researched scripts and a corresponding executable demonstration handler.

The new capture and renderer modules support the three registered topics, with the existing native vertical and landscape layouts and unchanged Windows receipt/creative validation. Both November 29 Shorts have been generated from new narration and new recordings. The shared-list Short (13.8s, 414 frames) passed the full render check; the second groupby Short (16.3s, 489 frames) was generated through the single registered-date runner, with no seed media. Source captures use 6 fps, with maximum sample lag 21.33ms and 36.33ms respectively, no blank frames or retries. All final exports use 30fps. The first contact sheet was inspected; the terminal remains small and unused vertical space remains, so visual refinement and human playback are still pending. The registered runner also revalidated the first Short produced earlier in the same date workspace. The SQL fixture passed but narration, live recording and landscape export for that topic have not yet been run. No automatic discovery, scheduler, or publisher invocation. Prior RC9/RC10 evidence files remain unchanged.

Run the registered-date review workflow from motion-v2/b1v10:
```powershell
python run_registered_rc10p2.py --day 2026-11-29 --workspace C:\path\to\new-or-existing-workspace --local C:\path\to\historical-workspace --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe
```
Optional --only shared_lists, group_runs or outer_join_filter isolates one topic. A completed stage is hash-checked; failed partial stages must be inspected/quarantined before rerun. Reports are review-only. See RC10_1129_TOPIC_QA.json and RC10_SHARED_* and RC10_GROUP_* evidence. No uploads or schedules.

## RC10 phase 3 — second complete registered daily batch

The November 29 LEFT JOIN video now completes the second original daily review batch. All six narration scenes matched normalized script tokens exactly, with 173 recognized words and 37 caption cues; no correction was needed. The actual SQLite demonstration returned one customer after WHERE filtering and all three after moving the paid condition into ON; the final recording verifies both intended queries. Continuous source: 368 frames at 6fps, 26.67ms maximum timing deviation, zero blank frames or retries. Final landscape: 1920x1080, 30fps, 1840 frames, 61.333s, 2944000 decoded audio samples, -16.44 LUFS, -1.95 dBTP, no clipping. Full decode, sampled capture matches, opening changes and the existing creative/Windows receipt validator passed. Ten contact-sheet frames inspected; terminal and captions remain small at phone size, static reading holds remain, and the explanatory note can slightly precede the actual result. Automated token matching is not human listening or release approval.

The registered runner completed all nine stages and was invoked again, revalidating every checkpoint and reproducing the identical batch report hash. Six stages (groupby and SQL) were generated through the runner; three shared-list stages were created earlier in the same workspace and adopted after verification. All three videos use new media relative to November 28, not recycled prior-day pilots. audit_second_batch_rc10.py verifies exact artifacts, checkpoints, unsigned publisher rejection and the absence of topic/video/capture overlap against both November 28 review variants, plus narration hashes against the November 28 original batch. It writes the separate RC10_SECOND_BATCH_QA.json report. Two original daily batches now exist, but new dates still require manual topic registration and executable adapters. No unattended scheduler, automatic discovery, full live inventory or human playback approval has been established. No upload or schedule change.

Reproduce the audit from motion-v2/b1v10:
```powershell
python audit_second_batch_rc10.py --workspace C:\path\to\rc10-nov29 --output C:\path\to\new-report.json
```
See RC10_1129_BATCH_QA.json and RC10_SECOND_BATCH_QA.json. Existing publisher and historical evidence remain unchanged.

## RC11 phase 1 — evidence-led vertical visual polish

The November 29 shared-list and groupby Shorts now have new native 1080x1920 review exports. Both preserve every decoded audio sample from the previous reviewed MP4, retain the original continuous source capture and use the existing timed caption words. Source crops contain all bright command/result pixels below the console header across every source frame. Magnification is 12.96% and 12.67% greater than the original crop, respectively; the captions increase from 49 to 58 px (18.37%), with measured line breaks and word highlighting. Editorial diagrams represent the actual recorded results separately from the footage: shared vs separate list objects and three consecutive runs vs two sorted groups. Diagram states start on the recorded visual-change frame, after the corresponding logged action. A continuous linear progress indicator replaces the static segments. The lower interface-safe space is deliberately retained; there is still black space inside the source terminal on short-output holds. The diagram states are cuts rather than full animated transitions. Eight selected before/after pairs inspected across the two videos, and fourteen source sample comparisons passed (maximum mean grayscale error 1.0399). Both full decodes and exact PCM comparisons passed. Source scripts and prior reports remain unchanged; new MP4 hashes require their own playback and release approval. Original creative briefs and receipt evidence are revalidated, but the new exports are not automatically added to the existing release manifests. No claim of measured audience retention or reference reel parity. SQL landscape polish remains pending.

Reproduce with existing November 29 local artifacts:
```powershell
python polish_shorts_rc11.py --topic shared_lists --folder C:\path\to\rc10-nov29\shared_lists --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
python polish_shorts_rc11.py --topic group_runs --folder C:\path\to\rc10-nov29\group_runs --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
```
See RC11_SHARED_SHORT_QA.json and RC11_GROUP_SHORT_QA.json. Review-only; no publishing or schedules.

## RC11 phase 2 — landscape visual polish and complete review batch

The November 29 LEFT JOIN landscape video now has a new native 1920x1080, 30fps review export (1840 frames). Actual terminal output is cropped to 610x250 and enlarged to 1000x410, increasing horizontal magnification by 42.4% over the original. All source frames passed the bright-text crop check below the intentionally omitted console header. Captions increase from 43 to 56px (30.23%), with measured line breaks and word highlighting. Seven editorial table states follow the actual recorded visual changes; 12-frame row entrance motion and sequential row emphasis complement the real footage. The tables distinguish the source data, WHERE filtering, ON filtering and the final one-row versus three-row outcomes. The original decoded audio is identical, including all 2944000 samples; -16.44 LUFS, -1.95 dBTP, zero clipping. Seven sampled footage matches and full decode passed. Seven reduced-size before/after pairs inspected. Some reading holds remain static and phone-size terminal text still requires attention. The diagram is explanatory, not additional software footage. No audience retention improvement has been measured.

audit_polish_rc11.py binds the three polished MP4s, caption files, source hashes and prior exact review reports. The audit was repeated and produced the identical report hash. All three new exports passed review checks; total 2743 decoded frames, exact prior audio, no new recording claims, no release approval. Prior RC10 artifacts and publisher are unchanged. New media hashes require separate human playback and release acceptance; no automatic daily polish integration or live inventory verification is established.

Reproduce the landscape polish and review audit from motion-v2/b1v10:
```powershell
python polish_long_rc11.py --folder C:\path\to\rc10-nov29\outer_join_filter --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
python audit_polish_rc11.py --workspace C:\path\to\rc10-nov29 --output C:\path\to\new-report.json
```
The audit expects the three polished outputs under their topic folders in polish-rc11. See RC11_JOIN_LONG_QA.json and RC11_POLISHED_BATCH_QA.json. No uploads or schedules.

## RC12 phase 1 — mandatory polish in the registered daily workflow

run_polished_rc12.py invokes the existing registered-date production runner, then requires each topic to complete the RC11 visual-polish stage before creating a separate final review manifest. The final paths point only to polished exports, never the base MP4s. The review binds the base report, actual capture, caption file, polish report, source code, event timing and exact video hash. The outer workspace lock and base stage lock prevent overlapping supported runs; partial polish directories are retained for explicit quarantine and recovery. Existing production and publisher code is unchanged.

Actual November 29 run: nine base stages revalidated; one polish stage regenerated (shared lists, bit-identical to RC11), two explicitly adopted from exact committed RC11 reports (SQL and groupby). All three polished outputs and 2743 previously decoded frames are represented in the review manifest. Actual restart without adoption flags produced the same manifest hash. Tests cover unsupported dates, lock collision, failed partial outputs and exact review evidence. This does not establish unattended scheduling or general-purpose new topic generation: the registered topic bank and topic-specific diagrams remain limited to November 29. No new daily content, live inventory, human approval or release authorization is claimed.

Run from motion-v2/b1v10:
```powershell
python run_polished_rc12.py --day 2026-11-29 --workspace C:\path\to\workspace --local C:\path\to\historical-workspace --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe
```
By default all missing polish stages are generated. The tested hybrid run used --adopt-rc11 outer_join_filter --adopt-rc11 group_runs on an existing completed base workspace. Review output: RC12_REVIEW_QA.json. No upload or schedule calls.

## RC12 phase 2 — bounded candidate selection and shared demonstration pipeline

Six evergreen candidates were checked against official Python and SQLite references on November 27, 2026. The selector ranks a curated bank using editorial scores for surprise, usefulness and visual clarity; this is not live trend discovery or measured demand. The November 30 selection screened 191 historical/registered rows and chose strip_chars, count_missing and bounded_deque. The December 1 selection with the November 30 receipt reserved the remaining counter_difference, union_duplicates and partition_text topics. All six local fixtures passed. Consecutive dates require prior selection receipts bound to this bank; unknown operations, duplicate IDs and exhausted pools fail closed. This is a finite curated pool, not an unlimited generator. Prior selection receipts are local consistency evidence, not authenticated channel history.

The shared capture adapter executes a bounded local experiment at each scripted event and displays the selected actual result; the entire small fixture is recomputed at each event, not an uninterrupted manually typed session. No arbitrary code from candidates is executed. The shared renderer uses observed event changes, result cards, native HD layouts and measured captions; 42 layout checks passed. First fully generated candidate: strip_chars, same af_heart voice, 39 normalized recognized words, six exact scenes, 13.833s, 415 frames at 30fps, 83 source frames at 6fps, 41.67ms maximum capture lag, no blanks or retries. Initial export rejected three source comparisons; even overlay coordinate alignment fixed the encoder rounding issue without relaxing the pixel threshold. Corrected export passed full decode, sampled footage and opening checks, Windows receipt and creative brief validation. Ten contact-sheet frames inspected. Generic result cards and segmented progress remain static; not equivalent to the more bespoke RC11 diagrams. Long format layout tested, not yet rendered on this adapter. Remaining five selected topics have experiments/specs only. No human listening/playback, complete live inventory, unattended scheduler or release approval. No uploads or schedules.

Reproduce candidate selection from motion-v2/b1v10:
```powershell
python select_topics_rc12.py --day 2026-11-30 --local C:\path\to\historical-workspace --out C:\path\to\new-day
python select_topics_rc12.py --day 2026-12-01 --local C:\path\to\historical-workspace --out C:\path\to\next-day --prior-report C:\path\to\new-day\SELECTION_QA.json
```
For a selected folder generate narration with narration_daily_rc9.py, then capture_generic_rc12.py --topic <folder>/topic.json --narration <folder>/audio/NARRATION_REVIEW_QA.json --out <folder>/capture --ffmpeg <ffmpeg>, followed by render_generic_rc12.py --topic strip_chars --day 2026-11-30 --folder <folder> --capture <folder>/capture --out <folder>/render --ffmpeg <ffmpeg>. See RC12_1130_SELECTION_QA.json, RC12_1201_SELECTION_QA.json and RC12_STRIP_* reports. Historical source files remain unchanged.

## RC12 phase 3 — complete third original review batch and shared runner

The curated November 30 selection now has all three original review videos. run_generic_rc12.py binds selection, fixture, narration, capture and render reports and exact artifact hashes, revalidates every completed stage on resume, preserves incomplete directories and requires explicit adoption of existing artifacts. The first strip Short was adopted from the corrected render-r2, never the failed render. The SQL COUNT landscape and bounded deque Short were generated through the runner (six new stages). An actual restart revalidated all nine stages and reproduced the identical batch report hash.

The original deque narration failed ASR (including numeral formatting and "Abounded Q"); it is preserved under editorial-original/audio. Explicit revised narration receipts retain original topic/spec identity and change only the scene narration. SQL script was also simplified proactively. Both revisions match all six normalized scenes, with unchanged actual experiment results. SQL: 47.2s, 1416 frames, 1920x1080, 284 source frames at 6fps, 119.67ms maximum sample lag, -16.53 LUFS, -1.96 dBTP, zero clips. Deque: 13.2s, 396 frames, 1080x1920, 80 source frames, 20.33ms lag, -18.12 LUFS, -1.96 dBTP, zero clips. Both have zero blank source frames/retries, ten sampled footage matches each, full decode and unchanged creative/Windows receipt gates. Total 2227 final frames across the batch. The SQL contact sheet was inspected; the generic result cards and reading holds remain static, and SQL caption size is the base 43px, not the bespoke RC11 landscape size. The landscape video is short in duration. No human listening/playback, authenticated provenance or release approval claimed.

Reproduce using the existing selected workspace and Windows dependencies:
```powershell
python run_generic_rc12.py --day 2026-11-30 --workspace C:\path\to\selected-workspace --local C:\path\to\historical-workspace --assets C:\path\to\kokoro-assets --ffmpeg C:\path\to\ffmpeg.exe --adopt-existing
```
Resume without --adopt-existing. New workspaces invoke the curated selector; later dates require prior selection receipts. The finite six-candidate pool remains a limitation, and a completely unattended fresh-date run and scheduler have not been verified. Revision CLI applies only to the designated November 30 topics before capture, preserving originals. The output is GENERIC_BATCH_QA.json, with exact paths to the review media. No publishing or scheduling.

## RC13 phase 1 — evidence-timed animated result panels

All three November 30 RC12 review videos now have separate animated review exports. animate_results_rc13.py revalidates the exact base render, selected topic, original capture and recorded results, then overlays a native resolution result panel. Shared token-card layout, staggered six-frame entrances and continuous local progress support string characters, queue entries, missing values and before/after comparisons; topic-specific labels remain explicitly authored. Panels begin at the RC12 observed-event-linked start frames, never before the recorded action. The original footage area and caption region remain outside the overlay. The prior MP4 is re-encoded for video while its AAC soundtrack is stream-copied; exact decoded PCM comparison passed for all three. No new software capture or narration is claimed.

Found an RC12 report metadata defect: the contact-sheet loop reused the y coordinate variable and overwrote display_rect.y in the report, despite the actual source ROI comparisons using the correct position before that loop. RC13 reconstructs the placement from the prior crop math (902 portrait, 350 landscape), independently checks the actual source pixels and records both the old reported rectangle and corrected rectangle. Historical hash-bound RC12 reports remain untouched. This does not repair the old renderer for future new exports; that report-field bug still needs fixing in the next renderer revision.

All 63 panel layout samples passed. Final exports total 2227 frames (415 strip, 1416 count, 396 deque); 21 source/caption sample comparisons and 18 entrance-motion comparisons passed. All three contact sheets inspected. No clipping; audio measurements unchanged. The animation is limited to result-card entrances and progress, not continuous motion storytelling. Static reading periods, small landscape captions, unused space and short landscape duration remain; no audience-retention improvement has been measured. The adapter currently supports the three November 30 topics only. The audit binds exact new media identities and leaves all three on review hold; human playback and release approval, complete live channel inventory, unattended generation and scheduling remain open.

Reproduce from motion-v2/b1v10 with the existing November 30 workspace:
```powershell
python animate_results_rc13.py --workspace C:\path\to\rc12-nov30-r2 --topic bounded_deque --out C:\path\to\new-review --ffmpeg C:\path\to\ffmpeg.exe
python audit_animation_rc13.py --workspace C:\path\to\rc12-nov30-r2 --output C:\path\to\new-report.json
```
Repeat animation for strip_chars and count_missing. The audit expects animation-rc13 folders under each selected topic. See RC13_ANIMATED_BATCH_QA.json. No uploads or schedule changes.

## RC13 phase 2 — direct animated rendering and extended narration

The new renderer render_generic_rc13p2.py integrates the native result panel during initial rendering, eliminating the separate post-process animation encode. The visual adapter supports all six registered RC12 operations; 126 sampled layout states passed. Long-format caption style is 56px, using the existing RC11 measured caption layout; portrait remains 58px. The contact-sheet coordinate variable is separate from the actual overlay coordinate, and the report now bounds-checks the display rectangle. Existing RC12 and RC13 phase 1 evidence is unchanged.

Actual direct portrait test: strip_chars re-rendered using existing verified narration and capture, 415 frames, 1080x1920 at 30fps, 664000 decoded audio samples, zero clipped samples, six animation-motion checks and sampled source comparisons passed. The corrected display rectangle is [118,902,730,414]. The soundtrack was remixed and encoded by the direct renderer; exact audio identity with earlier exports is not claimed. The long layout and caption code are implemented, but full direct landscape media verification remains open.

The December 1 UNION lesson was extended separately from the immutable selection receipt, with 268 recognized words, all six normalized scenes exact, 57 caption cues and 96.5667 seconds of new af_heart narration. Its original six executed fixture results are unchanged. First attempted capture rejected at 0.641s maximum timing deviation against the unchanged 0.35s gate; the second failed repeated Windows window grabs after 60s. Both attempts are held locally; no accepted new UNION capture or final video. The separate extended-lesson audit is compiled but not exercised end to end. Do not publish an incomplete lesson. Live inventory, unattended daily execution, full daily runner integration and human release approval remain open. No uploads or schedule changes.

Reproduce the direct portrait renderer with existing RC12 artifacts: python render_generic_rc13p2.py --topic strip_chars --day 2026-11-30 --folder <topic-folder> --capture <topic-folder>/capture --out <new-review-folder> --ffmpeg <ffmpeg>. The extended lesson can be prepared with extend_union_rc13.py --source <December-1-selection> --out <new-folder>. The capture gate remains unchanged.

## RC13 phase 3 — recovered long-duration capture and extended UNION export

The original 96.57s UNION lesson capture failed the 350ms timing gate (641ms) and a subsequent attempt failed repeated window acquisition. Raw spooling alone did not resolve acquisition. Direct Win32 bitmap capture exposed DPI virtualization and the dedicated console shrinking from 888x542 to 199x34, consistent with minimization. The new capture_gdi_rc13.py uses a DPI-aware, dedicated HWND PrintWindow backend with reusable bitmap, bounded preallocated raw spool, geometry stabilization, one pre-capture restore of the disposable console when minimized, and rejection of minimization or geometry changes during recording. Compression starts after capture; no desktop-wide capture, fabricated frames or timing threshold relaxation. The successful run had 580 frames at 6fps, 888x542, 125ms maximum sample lag, zero blank frames/retries, full decode and six actual result transitions. Seven source contact frames inspected. Rejected attempts and raw failure diagnostics retained locally. PrintWindow is synchronous (Microsoft documentation: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-printwindow); this is one successful long capture, not proven unattended reliability. Requires existing pywin32, PIL, interactive Windows desktop, and sufficient disk space.

The new render_generic_rc13p3.py preserves the previously hash-bound renderer and fixes the extended-script creative brief field by using the authored scene purpose notes rather than the full spoken text (260-character existing limit unchanged). The fresh UNION lesson passed full direct landscape rendering and audit_gdi_union_rc13.py: 1920x1080, 30fps, 2897 frames, 96.5667s, 4635200 audio samples, -16.50 LUFS, -1.95dBTP, no clips, 56px captions, six motion checks and ten sampled source matches (maximum mean grayscale error 0.1944). Actual results are three distinct rows vs four retained rows. Ten contact-sheet frames inspected; the crop clips part of the redundant console heading, and long reading holds/unused panel space remain. No measured retention or human playback approval. Existing receipts, publisher, and previous media are unchanged. The new backend and renderer have not yet been integrated into the daily runner. December 1 Shorts remain pending. No upload or schedule changes.

Reproduce from motion-v2/b1v10 with the existing extended lesson folder and fresh output directories:
```powershell
python capture_gdi_rc13.py --topic <lesson>/topic.json --narration <lesson>/audio/NARRATION_REVIEW_QA.json --out <capture> --ffmpeg <ffmpeg>
python render_generic_rc13p3.py --topic union_duplicates --day 2026-12-01 --folder <lesson> --capture <capture> --out <render> --ffmpeg <ffmpeg>
python audit_gdi_union_rc13.py --source <December-1-selection> --folder <lesson> --capture <capture> --render <render> --output <new-audit>
```
See RC13_CAPTURE_RECOVERY_QA.json and RC13_UNION_GDI_AUDIT_QA.json. Review only.

## RC13 phase 4 — December 1 direct-render review batch

run_direct_rc13.py integrates the recovered dedicated-window capture and direct animation renderer for the two December 1 Shorts. It verifies the immutable selection, explicitly simplified spoken scripts, actual fixture results, narration, capture, renderer dependencies, creative/Windows receipt and exact MP4 identity. It adopts the previously audited extended UNION landscape export by exact hash without altering that video. New capture_gdi_rc13p4.py restores the unique disposable console before geometry measurement and performs bounded post-allocation readiness checks; the recording still rejects any mid-capture minimization. Historical capture_gdi_rc13.py is unchanged.

Initial Counter runs failed due to minimization before allocation, after allocation and after 24 recorded frames. Their evidence is retained locally. The standalone retry succeeded; a fresh recovery workspace explicitly copied and reverified the Counter's three completed stages. Partition's three stages were generated inside the runner on the actual completed run. Both new Shorts have six exact narration scenes (36 recognized words each), 396 and 404 native 1080x1920 frames at 30fps, 41.67ms maximum capture timing deviation, zero blank frames/retries, zero clipped audio samples, full decode and six animation checks each. Both contact sheets inspected. The final batch includes 3697 video frames, three distinct topic/capture/narration/video identities, and the existing UNION 2897-frame video. Restart verified all six Short stages and adopted UNION, reproducing the identical batch report hash. Three stages generated inside the successful integrated run, three recovered and one previously verified landscape video adopted. This is not a clean unattended run; the runner is specific to the December 1 selection and recovery needs explicit operator intervention. Mid-capture minimization remains a risk. Static panel space, partially cropped redundant console headings and short duration remain design limitations. Human playback, complete live channel inventory and release approval remain open. No new uploads or schedules.

Run with the existing December 1 selection, extended UNION workspace, assets and FFmpeg:
```powershell
python run_direct_rc13.py --source <selection-folder> --workspace <review-workspace> --union <extended-union-folder> --assets <kokoro-assets> --ffmpeg <ffmpeg>
```
The successful recovery used --recover-from <prior-failed-workspace> containing verified standalone Counter artifacts. Resume without that option. Review manifest RC13_BATCH_QA.json; committed copy RC13_DEC01_BATCH_QA.json. No publishing.

## RC14 — operational handoff, read-only release guard and bounded recovery

Actual December 1 owner-review handoff: three separate packages contain the exact RC13 verified MP4 bytes, original SRT (9, 57, 11 cues), 1280x720 JPEG thumbnail drafts, privacy-validated metadata and unsigned review templates. All five review decisions and owner publish authorization remain false. Metadata and thumbnails are new drafts; they require separate owner review. Shorts covers may require platform-specific manual selection. Packages are local, not trusted main-branch render artifacts. RC14_HANDOFF_QA.json binds the four files per episode and the existing RC13 batch. No video bytes, credentials or private owner inventory committed.

New autopilot.branch1_ops_inventory_rc14 scans the authenticated FlowMinute uploads playlist to exhaustion, checks every returned video state, and detects exact/near titles, known topic aliases and private scheduled-slot collisions for the three RC14 handoff episode IDs. Existing publisher calls the check after authenticated channel verification and before either upload-attempt fence for these IDs. Other historical release paths remain unchanged. This is title/alias screening, not semantic footage matching or a guarantee against every paraphrase. The new protected manual workflow is main-only, with the existing owner environment, read-only flag and explicit publish disabled. It has not run on main; no complete real inventory claimed. Current connected channel public metadata showed 114 videos, 2656 lifetime views and 6 subscribers; the owner-upload listing was refused due to zero vidIQ credits (next reset December 2). No live retention result. Existing signed release requirements, approved main render artifact transport, independent owner signature, and publisher fencing remain mandatory. No schedule or upload attempted.

capture_retry_rc14.py makes at most three fresh attempts only on explicitly recognized transient recording errors, preserves failed attempts, and stops on timeout, unknown errors or failed evidence. The actual Partition capture smoke test succeeded at 81 frames, 888x542, 6fps, 41.67ms max lag, zero blanks/retries; Windows directory rename then failed because a process held the directory. Changed finalization to copy and reverify exact bytes, keeping the original accepted attempt; actual explicit adoption passed. No new video or new release. Automatic retry failure paths tested with synthetic subprocess failures; wrapper not yet wired into the hash-bound RC13 runner. Ubuntu-24.04 WSL is installed, but Xvfb, xterm and FFmpeg were not found. No WSL system packages installed or scheduled task activated. Unattended production is still not established.

release_handoff_rc14.py feedback reuses the existing 24/72/168-hour age-matched Studio analysis and emits bounded review recommendations only for eligible comparisons. No causal/winner claims, automatic cadence changes or fabricated observations; real input pending. Synthetic fixture tests are not audience evidence.

RC14_RESEARCH_BANK.json and replenish_rc14.py add three source-backed December 2 candidates: zip unequal-length truncation, SQLite SUM on empty results, dict.get missing vs stored None. Actual Python/SQLite fixture checks passed, 191 historical/reserved topic records screened with zero matching titles/aliases. This is a finite manually researched intake, not a continuous trend-discovery service. Each selected topic has six demonstrated results and a narration spec; capture/render adapter integration, fresh media production and live duplicate verification remain pending. No scheduled releases claimed.

Run from motion-v2/b1v10:
- python release_handoff_rc14.py prepare --source <December-1-selection> --workspace <RC13-batch> --union <extended-union-folder> --out <new-review-folder>
- python release_handoff_rc14.py feedback --csv <owner-curated-age-matched-csv> --out <new-report>
- python capture_retry_rc14.py --topic <topic.json> --narration <NARRATION_REVIEW_QA.json> --out <new-capture-folder> --ffmpeg <ffmpeg>
- python replenish_rc14.py --local <historical-workspace> --out <new-research-folder>

Operational acceptance remains 6/8 fully completed milestones. To close: use an unattended backend and verified fresh-date runner, replenish the supported topic registry, obtain complete live owner inventory, transfer exact approved artifacts via the protected main workflow, independently sign owner approval, and measure age-matched post-release results. No changes to existing YouTube schedules.

## RC15 — isolated WSL capture and new topic production

Installed the free Ubuntu-24.04 WSL packages xvfb, xterm, ffmpeg, xauth, python3-pil, python3-numpy, python3-opencv and xfonts-base (apt-get update/install, no paid services). capture_headless_rc15.py starts a private Xvfb server with xvfb-run, launches a disposable xterm executing the registered local experiment, obtains actual x11grab raw frames, and encodes after capture. The initial FFmpeg probe buffered frames and a second run produced an early burst; rejected both. Low probe/analyze settings and passthrough frame timing produced two accepted short captures. No Windows desktop or HWND access on this capture route. Genuine legacy xvfb_xterm_ffmpeg_live receipts are verified along with exact source hashes, fixture, frame count, clock, decoded video and sampled actual pixels. The legacy receipt alone does not independently authenticate arbitrary recording evidence.

render_headless_rc15.py adds native result panels for zip_mismatch, dict_none and sum_empty; 63 layout samples passed. It uses the same 30fps HD layout, approved-style af_heart synthetic voice, measured word captions, original sound effects and real terminal evidence. New encoded audio master measures actual AAC and applies only bounded gain with available true-peak headroom; fails closed if the measured final audio is outside the existing -20 to -13 LUFS and <=-1dBTP gate. ZIP first encode was rejected at -20.2 LUFS, gain +0.63 dB produced -19.57 LUFS/-1.35 dBTP with zero clips. Dict passed -17.94 LUFS/-1.98 dBTP. Both final contact sheets inspected; more readable terminal header than prior crop, still static reading space and short durations.

Actual December 2 review Shorts: ZIP 378 frames, 12.60s, 76 capture frames, 20.26ms max sample deviation; dict.get 401 frames, 13.3667s, 81 capture frames, 19.19ms max sample deviation. Both 1080x1920 30fps, six motion checks each, sampled source matches, no blank source frames, all six exact normalized narration scenes (37/38 words), zero clipped samples. The ZIP accepted capture and narration were reused after audio failure; Dict's three stages were produced through the date-driven runner. A separate audit binds and copies the exact two MP4s (779 final frames) to a review folder. RC15_SHORTS_REVIEW_QA.json. The new runner consumes a trusted selection receipt and its date rather than hardcoding December 2, but its topic bank is finite. It preserves incomplete stages and refuses changed checkpoints. Known defect: when post-subprocess stage validation raises, the old journal can remain RUNNING instead of FAILED; it remains fail-closed and needs explicit recovery. Full automatic daily run and operating-system task scheduling are not established.

SQL SUM: initial narration failed exact ASR in three scenes, and hook 2.53s exceeded two seconds. Revised scene-only script preserved all experiment outcomes and shortened hook to 1.47s. 90.9s narration (2727 frames, 258 recognized words) had only thirty vs 30 discrepancy; numeric_caption_revision_rc15.py derives a new explicitly labeled report for a representation-only expected-text edit, keeps original ASR and exact PCM, captions and word timings unchanged, and preserves source report. audit_headless_rc15.py independently reconstructs and verifies that derivation. Human listening approval remains false. Both long headless capture attempts rejected at frames 193 and 197 around 32-33s for timing drift; first reported non-monotonic FFmpeg DTS. No accepted new long video. Need a monotonic private-display sampler or proven capture clock fix and explicit receipt validation, rather than relaxing drift gate. Existing Windows accepted long videos unchanged. No live owner inventory, release approval, analytics result or YouTube mutation. No new scheduled task or background production service activated.

Reproduce from motion-v2/b1v10 on Windows with configured WSL distro and local Kokoro assets:
python run_headless_rc15.py --source <RC14-research-folder> --workspace <new-review-workspace> --anchor RC14_REPLENISHMENT_QA.json --assets <kokoro-assets> --ffmpeg <ffmpeg> --only zip_mismatch --reuse-audio
Repeat --only dict_none. The anchor must be trusted; changing date alone does not authorize repeating topics. Use audit_headless_rc15.py --shorts-only for the completed review outputs. See RC15_SHORTS_REVIEW_QA.json and RC15_SUM_NUMERIC_QA.json. Existing release gates remain unchanged.

## RC16 — monotonic private-display recording and completed December 2 batch

The two RC15 long-duration x11grab runs failed around 32–33 seconds. New capture_monotonic_rc16.py uses Pillow XCB to acquire actual pixels from a private Xvfb display on a monotonic clock; FFmpeg encodes the raw spool only after acquisition. No visible Windows console, interpolation, invented results, or relaxation of the 350ms timing gate. The full 90.9s SQL lesson produced 546 frames at 6fps (900x540), max sample lag 144.1ms, zero blank frames/retries and six recorded result transitions. A separate XCB receipt validator in autopilot/branch1_monotonic_capture_rc16.py checks exact file/evidence/fixture/source bytes, closed receipt/evidence schemas, clock continuity, event results and timing, and the unchanged creative review policy. It does not authenticate arbitrary local evidence independently or grant release. Nine tamper variants against real local media were rejected, with the exact original accepted.

render_monotonic_rc16.py preserves the RC15 layout and measured audio gates while using the new receipt type. SQL final 1920x1080 at 30fps, 2727 frames, 4363200 decoded PCM samples, -16.71 LUFS/-1.94dBTP, zero clips, six motion checks, ten source-pixel comparisons (maximum mean error .2684). Contact sheet inspected: readable full console header and accurate NULL/0/0.0 result cards. Some static reading periods and unused panel space remain. The accepted RC15 representation-only narration correction is unchanged; human listening and exact playback approval remain outstanding.

audit_monotonic_rc16.py independently revalidated both RC15 accepted Shorts and the new long video, decoded all three full video/audio streams and captured source streams, checked exact SRT bytes and copied the three final review outputs without changing earlier files. RC16_BATCH_QA.json binds 3506 final frames, 703 source frames and three distinct capture/narration/video hashes. Actual final batch complete, but not an unattended single run: two prior accepted Shorts adopted, long used explicit revised narration and separately captured/rendered. No upload or scheduling.

run_monotonic_rc16.py fixes the stage journal: post-process validation failures now become FAILED; changed COMPLETE evidence becomes INVALID. The retry wrapper performs at most three attempts only for explicit transient acquisition errors, keeps each attempt separately, and copies/reverifies accepted bytes. Unknown failures, timeouts, prior incomplete directories and changed checkpoints stop rather than overwrite. Four targeted journal/retry tests passed. Actual separate ZIP smoke test reused existing narration but generated a new monotonic capture (76 frames, 174.94ms max lag, first attempt, zero blanks) and HD render, and a restart returned the identical journal hash. The smoke is not an additional publishing candidate; original ZIP selected in batch remains unchanged. New runner uses trusted date-specific selection receipt and finite topic bank. OS-level scheduler activation, full three-topic automatic production on a fresh bank, safe automatic replenishment and protected release handoff are still open. Existing channel schedules unchanged; no cost for new tools.

## RC17 — scheduled production test and scene-level narration recovery

Selected December 3 topics (Python all empty input, SQL LEFT JOIN filter placement, Python repeated nested list references) with official Python/SQLite source URLs, actual bounded software experiments, 194 historical/reserved records screened with no matches, 63 visual layout samples. The new finite topic registry and versioned capture/render/receipt/runner preserve all previous hash-bound files. The local history check is not a live YouTube inventory. No trend or audience improvement claims.

Registered and launched FlowMinuteRC17ReviewTest under the existing interactive Windows account, limited privileges, no recurring trigger, review-only. The task produced all_empty successfully (313 final frames, 10.433s, 25.02ms maximum source lag) then correctly stopped on a failed LEFT JOIN hook ASR check; Windows exit 1 and explicit FAILED status. The later manually invoked list_short also failed one ASR scene. Original media and failure journals remain unchanged. New repair_scene_rc17.py uses an explicit bounded list of alternative scripts for the known failed role, actually synthesizes and independently transcribes the replacement, checks exact model/voice, preserves the other five PCM scene files per episode and their actual observed words, rebuilds timing/captions from observed words, binds the original and replacement reports. Both actual repairs accepted their first alternative. This is an explicit reviewed script revision, not a fabricated transcript or full new ASR of concatenated audio. No human listening approval.

Repaired list Short: 350 frames, 11.6667s; repaired JOIN long: 2463 frames, 82.1s, 493 captured source frames, 63.85ms lag, zero blanks. Actual query results preserve B when the right-side condition moves into ON. Long contact sheet inspected, SQL lines wrap and reading periods remain static. Full media decode/technical and source checks passed. batch_recovery_rc17.py independently verifies original and replacement PCM, observed word timing, exact fixture/selection and all three media, and can continue other independent topics after an eligible narration failure, holding unknown failures. Its adopt-only path was tested under actual Windows Task Scheduler in FlowMinuteRC17RecoveryTest, which completed the December 3 audit and copied exact MP4/SRT bytes. Original scheduled run failed, two scene repairs were invoked explicitly, and second task adopted accepted results; a fully fresh, single unattended batch with automatic repair has not been demonstrated. Both tasks are on-demand only, no next scheduled run, existing older tasks unchanged. The recovery-aware non-adopt path is implemented but not fully exercised end-to-end. Config paths and full logs remain local; no media, secrets or private owner data committed. No upload/schedule, approval, live inventory or analytics change. See RC17_BATCH_QA.json, RC17_TASK_FAILURE_QA.json, RC17_TASK_RECOVERY_QA.json.

Reproduce: replenish_rc17.py --local <history> --out <new-selection-folder> --day 2026-12-03 (do not repeat a reserved topic for a new date); run_monotonic_rc17.py --source <selection> --workspace <new-workspace> --anchor RC17_SELECTION_QA.json --assets <assets> --ffmpeg <ffmpeg>. The on-demand registration script scripts/register_flowminute_rc17_review.ps1 accepts absolute config and Python paths. scheduled_recovery_rc17.py takes a review-only config containing source, workspace, anchor_sha256, assets, ffmpeg, recovery, out and adopt_only. To test fresh recovery use a new workspace/output and adopt_only false. No recurring task enabled pending a fresh automatic run and finite-bank replenishment.

## RC18 — release handoff and recurring review queue

release_handoff_rc18.py independently decodes the six already accepted December 2 and 3 MP4s, verifies exact MP4 and SRT identities against committed RC16/17 batch receipts, creates draft thumbnails, metadata and unsigned approval templates. All six packages exist locally; the original candidate media are unchanged. No final owner approval, no protected-main artifact transport, no upload, no YouTube schedule. RC18_DEC02_HANDOFF_QA.json and RC18_DEC03_HANDOFF_QA.json bind the local packages. Draft covers and title copy require review.

autopilot.branch1_ops_inventory_rc18 extends the existing RC14 read-only owner scan to nine exact episode IDs across December 1–3. The publisher uses this guard before its existing upload fences, while legacy candidate behavior and signed owner authorization remain unchanged. RC14 scan now accepts a trusted registry argument and retains its original default. Three new offline inventory tests cover all nine IDs, matching topic aliases, occupied slots, incomplete responses and wrong owner. This is title/alias screening, not semantic footage matching. Real vidIQ balance was zero; the documented local read-only token helper also returned PublisherError before complete inventory. No live duplicate clearance claimed. Previously documented protected-main OAuth refresh failure remains unresolved. Securely reconnect the intended owner OAuth using the existing documented Google consent workflow and run protected read-only checks; do not paste secrets into chat or Git. No main merge or credentials modified.

review_queue_rc18.py provides a finite hash-anchored, review-only queue: one registered selection/date, disallow reserved IDs/title/alias collisions, skip expired dates, never rerun RUNNING/FAILED/COMPLETE ledger entries automatically, exact source/anchor checks before execution, explicit approved adapter, isolated date workspace, atomic status and ledger, lock against concurrent queue checks. Current policy reserves the prior RC12/14/17 banks and has zero fresh jobs. The actual no-op run returned NO_FRESH_REGISTERED_SELECTION. New adapter registration and a researched committed anchor remain required for new topics; this is not a self-replenishing trend-discovery service. Queue selection planning has synthetic tests; the nonempty queue execution path is not yet demonstrated with a fresh registered bank. Existing history screening occurs during topic selection; live duplicates are a separate pre-release gate.

scripts/register_flowminute_rc18_queue.ps1 registered FlowMinuteRC18DailyReviewQueue on the existing Windows account with a daily 06:30 IST trigger, limited privileges, IgnoreNew overlap policy, 45-minute execution cap, no publisher. Actual immediate scheduler no-op returned exit 0, next trigger Nov 30 06:30 IST. Laptop must be powered on and the existing account logged on. The recurring task has no registered new jobs and therefore cannot produce new videos yet. Do not run other resource-intensive capture jobs concurrently. To stop the queue, disable that exact task in Windows Task Scheduler. Older tasks and existing YouTube schedules unchanged.

FlowMinuteRC18FreshReviewTest is a separate one-shot scheduled test of the RC17 recovery-aware production runner, in a completely fresh workspace using the same December 3 research selection strictly for regression (not extra publication candidates). It has adopt_only=false and no recurring trigger. At the RC18 operational checkpoint it had completed the first Short and automatically entered the JOIN repair after its expected ASR rejection, progressing to landscape rendering. Final outcome must be verified separately; do not infer complete unattended batch from launch or partial output. All exact accepted RC17 release candidates remain unchanged. No media bytes or credential data committed.

### RC18 fresh automatic test result

The one-shot FlowMinuteRC18FreshReviewTest subsequently completed with Windows exit code 0 in 12m27s. adopt_only=false; all three new captures and renders distinct from the earlier accepted batch. All 3126 final frames and 626 capture frames independently verified. Both known ASR failures automatically repaired on first alternatives, preserving ten unaffected scenes. Max capture deviation 123.09ms, zero blanks/clipping. RC18_FRESH_BATCH_QA.json and task evidence bind exact results. Regression outputs must not be published as duplicate candidates. Daily queue still has no fresh registered selection, so recurring nonempty execution and replenishment remain partial. Live inventory, owner approval and protected release still held. Thumbnail draft all() notation should be clarified before final approval.

## RC19 — multi-day fresh content queue and multi-scene recovery

Expanded finite research bank RC19_RESEARCH_BANK.json covers two distinct days, December 4 and 5: numeric-text sorting, SQL NOT IN with NULL, round ties to even, eager setdefault argument evaluation, SQL HAVING, and chained comparisons. Official Python/SQLite reference URLs are recorded. Actual local fixture experiments and historical/reserved title/alias screening passed: 197 records for Dec 4, 200 for Dec 5. 126 animation layout samples passed. Both date-bound selection anchors validated. One shared data-driven visual adapter and versioned capture/render/runner support the six topics without a runner per date. New subject matter still requires an approved fixture/registry entry; no automatic open-web trend discovery or indefinite replenishment is claimed.

review_queue_rc19.py uses the expanded trusted policy and same existing 06:30 IST queue task; actual nonempty Windows Task Scheduler run launched for Dec 4. At checkpoint: sorting initial narration rejected two scenes, SQL narration and complete real capture accepted, landscape rendering underway. The queue retains a RUNNING ledger and will not duplicate reserved dates. December 5 is the next unused job. Current run has not been marked complete. New batch_recovery_rc19p2.py and review_queue_rc19p2.py implement bounded multi-scene repair, verify original accepted scene PCM and actual replacement ASR, rebuild caption timeline, and expose RUNNING queue status. The actual sorting failure was repaired separately (cause and takeaway both exact; four unaffected scene hashes unchanged; independent derived audio audit passed). The new adapter is ready for the next job but not fully verified end-to-end; do not replace active task configuration before its current run ends. No quality threshold lowered or audio approval fabricated.

autopilot.branch1_ops_inventory_rc19 uses the date-bound registry to extend the existing pre-upload guard to 15 exact known candidates Dec 1–5. Offline owner inventory tests passed. Read-only OAuth diagnostic found missing googleapiclient in the local interpreter, temporarily installed documented dependencies, and confirmed real OAuthRefreshError on existing read-only credential; removed only the newly installed packages and restored original requests 2.32.3 and protobuf 4.25.9 after dependency conflicts appeared. No credentials printed, copied into repository or changed deliberately. Future API setup should use isolated venv; owner needs secure reauthorization before complete live inventory, signed release or publishing. No new paid tool or YouTube mutation. The existing Streamlit/TensorFlow dependency conflicts were already present with the original shared versions. No protected main deployment or live audience improvement claimed.

Current operational limits: first nonempty scheduled job needs completion and review; multi-scene repair pipeline has a real audio-only acceptance but fresh full multi-scene batch not yet tested; next task action switch needs idle state; queue contains only two dates and requires new researched selections; owner OAuth remains blocked; all() thumbnail draft and owner playback/signing remain pending.

RC19 cover correction: separate all() cover review now reads all([]) = True. Exact previous video, caption, metadata and unsigned approval bytes preserved; new thumbnail bound in RC19_COVER_REVISION_QA.json. Owner review remains required.

## RC20 ? capture-duration-aware multi-scene recovery

The real December 4 RC19 scheduler run exited 1 with two accepted videos (SQL NOT IN, Python round) and one held sorting Short. The separate RC19 multi-scene audio repair yielded 291 frames (9.7s); the unchanged 6fps capture minimum of 60 samples rejected it. RC20 preserves the original queue, failed capture and audio evidence. A versioned repair adapter uses longer, equivalent cause/takeaway scripts for sorting, checks the assembled narration against the existing capture-duration bounds before capture, and retains all previously accepted scene PCM. A new batch adapter and queue entrypoint select this version without changing release gates or earlier source hashes. Eight RC19/RC20 tests passed, including 291-frame rejection, boundary cases and adapter isolation. Full media acceptance and task action migration require separate observed evidence. Owner OAuth and exact signed release remain held. No upload or scheduling.

RC20 actual result: December 4 recovered review batch independently verified all three videos, 3184 final frames and 638 capture frames, no failures. Both replacement scenes passed exact ASR; sorting Short 342 frames (11.4s), 69 source samples, 40.49ms maximum lag. Original failed task and queue ledger retained; adopt-only final audit is not a fresh unattended queue test. RC20_DEC04_BATCH_QA.json. No release approval or uploads.

## RC21 - queue reconciliation, health and December 4 handoff

Explicit reconciliation bound the recovered RC20 report and exact MP4/SRT bytes to the registered selection, preserved accepted media and the original failure report, and transitioned the local Dec 4 ledger FAILED to COMPLETE. Repeated actual invocation was idempotent. The queue lock rejects concurrent execution; status repair preserves a newer job. Twelve targeted RC19/20/21 tests passed. RC21_DEC04_RECONCILIATION_QA.json. Read-only queue health validates fresh selection bytes and flags fewer than two fresh registered batches; actual Dec 5 is the only remaining job (three topics). This is a low-water signal, not an automatic research source. December 4 three exact review handoffs independently decoded and metadata validated; RC21_DEC04_HANDOFF_QA.json. Unsigned templates, draft covers, no main artifact transport, no live owner duplicate clearance or publishing. Existing scheduled review task unchanged. Full fresh queue run and secure OAuth reauthorization remain open.

## RC22 - replenished review queue and protected OAuth diagnostics

December 6 research adds distinct rstrip suffix, SQL rank/dense_rank and itertools.groupby lessons from official Python/SQLite references. Actual fixtures passed; screened 203 historical/reserved records, no local title/alias duplicate. New versioned capture, rendering, repair and queue adapters preserve RC19/20 hash-bound sources. 63 layout samples and 17 targeted tests passed; 10 prior inventory tests and four new RC22 guard/probe tests passed. Actual new Short smoke failed exact ASR on filename versus file name; original evidence retained. Explicit bounded one-scene hook repair passed; final 1080x1920 30fps output 362 frames (12.0667s), 73 capture frames, 105.58ms max lag, -18.2 LUFS/-1.98dBTP, zero clipping and full decode. RC22_SHORT_SMOKE_QA.json, RC22_SHORT_REPAIR_QA.json, RC22_SHORT_RENDER_QA.json. Smoke media is not a separate publication candidate. New queue has two fresh dates (Dec 5 and 6), six topics; scheduled wrapper persists low-water health report, actual health-only run passed. This remains finite curated research, not open-web automatic discovery. New 18-candidate guard and protected main-only read-only workflow implemented and tested offline; actual OAuth remains blocked pending owner consent/secret renewal (see docs/B1V10_RC22_OAUTH_RECOVERY.md). No main deployment, release or YouTube mutation. Fresh full scheduled batch, long RC22 render and independent playback approval remain outstanding.

## RC23 - scheduler launch recovery and independent fresh-batch audit

November 30 original task result 0x800710E0; no Dec 5 output or new ledger entry. Task operational log was disabled, so exact refusal cause unproven. Original task XML preserved locally. StartWhenAvailable enabled, original limited interactive principal, daily 06:30 trigger, 45-minute limit and IgnoreNew retained. First demand-start produced a Python process stuck before queue entry (no queue lock or production folder, CPU 0.078125 seconds after more than two minutes). Only that stalled review task was stopped. New pythonw launcher runs unbuffered child with console suppressed, dedicated local logs and atomic status, bounded 40-minute child timeout, explicit root PYTHONPATH and separate lock. Actual second demand-start reached Dec 5 RUNNING and first audio accepted all six exact scenes, 307 frames. RC23_LAUNCH_CHECKPOINT_QA.json is a checkpoint, not a completion claim. New independent audit rejects failed exit, stale or incomplete launcher trace, adopted/reconciled batch, duplicate media, changed hashes and concurrent queue. 23 targeted tests passed including mock launcher exit handling. Full scheduled batch, natural time-trigger test and December 6 run still pending. PC must be available and user session present; no system power changes, no privilege escalation, no YouTube mutation. Microsoft StartWhenAvailable docs: https://learn.microsoft.com/en-us/windows/win32/taskschd/tasksettings-startwhenavailable .

## RC23 fresh scheduled production acceptance and RC24 portable review transport

The November 30 demand-started Windows Task Scheduler run completed at 14:53:55 IST with task exit 0 and child exit 0 (14m05s launcher runtime). All three December 5 videos were newly produced; two narration issues were repaired automatically, no final failures, 2766 video frames and 554 real capture frames. Independent RC23 audit passed actual hashes, full decoding and audio checks with launcher trace and log identities. RC23_DEC05_BATCH_QA.json and RC23_DEC05_FRESH_TASK_AUDIT.json. Three unsigned handoff packages verified; RC23_DEC05_HANDOFF_QA.json. This is a manually initiated scheduler run, not yet a verified natural clock trigger. RC24 adds local ZIP creation and exact allowlisted verification for Dec 4 and 5: 16 files per bundle, six videos total, 25 targeted regression tests passed. The ZIPs remain on the authorized PC, not committed or uploaded to a remote service. No protected main artifact, OAuth refresh, owner approval or YouTube publication claimed. Dec 6 remains registered for next daily trigger; low-water warning active. Preserve prior schedules and human approval gates.

## RC25 - encrypted release transport and owner read-only reauthorization

Repository visibility verified PUBLIC. Plaintext review archives must not be uploaded into public Actions artifacts. New sealed-review bridge uses AES-256-GCM, day-bound authenticated encryption, exact 16-member archive verification and exact episode metadata/media checks. Actual local six-video roundtrip (32 archive members and 18 per-episode media checks) passed with ephemeral key discarded; RC25_LOCAL_TRANSPORT_QA.json. Protected main import requires verified private staging repository and owner-enrolled read-only token/transport key; only ciphertext goes into Actions artifact. Existing main-only publisher supports sealed artifact import from the exact named successful main workflow; independent owner signature and duplicate checks remain unchanged. Dedicated owner-operated Google desktop OAuth browser consent helper requests only youtube.readonly and verifies intended channel before saving credential outside repo; read-only workflow now uses separate FLOWMINUTE_READONLY_TOKEN_JSON secret. This is a new enrollment requirement, not live OAuth recovery. 20 focused tests passed, including prior owner-signature and analytics tests; workflow YAML parsed locally. No live secret, main merge, private staging repo, remote artifact, YouTube mutation or audience improvement claimed. Runbook docs/B1V10_RC25_PROTECTED_TRANSPORT.md. Actual age-matched Studio input and natural scheduled run remain pending; queue currently contains Dec 6 only.

## RC26 - private age-matched audience feedback intake

New autopilot.branch1_feedback_rc26 validates a private owner-confirmed actual-publication registry and timestamped observations at 24/72/168h; preserves cohorts and metric semantics, rejects duplicates and age mismatch, reports due/missed/upcoming coverage, and produces conservative editorial hypotheses only after two eligible age windows. Existing longitudinal metrics parser and sample thresholds retained. Actual empty private templates and status created outside repo at b1v10-dev/rc26-private-feedback; RC26_FEEDBACK_STATUS_QA.json records zero input rows, null analytics and no audience recovery claim. Eight targeted tests passed; fixtures synthetic only. vidIQ balance 0, renewal Dec 2, no paid calls. No matching Studio CSV found in checked local folders; actual observations still required. See docs/B1V10_RC26_STUDIO_FEEDBACK.md. No cadence or YouTube changes. Natural Dec 1 task trigger, protected main transport, live OAuth and owner approval still open.

## RC27 - verified research queue extension and acceptance checkpoint

Dec 7 official-reference-backed three-topic selection, actual fixtures, 206 historical/reserved rows screened, zero matches. Versioned production, repair, audit, scheduler and expanded live inventory adapters retain earlier hashes. Health-only actual run: Dec 4/5 complete, Dec 6/7 fresh, no held or expired, six fresh topics; low-water warning cleared. Task action switched while idle with XML backup; next 06:30 IST trigger unchanged. 56 targeted tests passed. RC27 topics still need real render; natural time trigger and all owner-controlled live release gates plus actual Studio observations remain open. See docs/B1V10_RC27_ACCEPTANCE.md. No upload or spending.
