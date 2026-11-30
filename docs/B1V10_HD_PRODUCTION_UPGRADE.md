# Branch 1 v10 (B1v10) — native-HD motion production upgrade

Status: isolated, review-only development. Baseline: main 7f4ef63. Recovered local renderer checkpoint v0.1.0 (2026-11-26 IST); this document reconstructs the available handoff, not a claim to reproduce every word of the unavailable shared chat.

## Non-negotiable production requirements

- Original, audience-relevant tech stories: current primary-source research, distinct angle, truthful hook, fact-check, real demonstration when applicable, useful payoff.
- Native 1080x1920 Shorts and 1920x1080 long-form, no upscaled blurry assets, H.264 deliverable and mobile-size visual review.
- Reference-reel-inspired composition, not imitation of copyrighted footage or branding: meaningful camera movement, motivated transitions, depth, deliberate hierarchy, clean contrast, intentional typography, no clipped text, persistent spinner, filler, or useless lower-screen void. Reserve space for platform overlays and synchronized captions.
- Preserve the preferred Kokoro af_heart voice as the candidate baseline. Use natural script phrasing, exact-word pronunciation checks, audio-aligned captions, balanced licensed effects/music and a recorded full listening review. No voice impersonation or invented performance evidence.
- Use Remotion 4.0.534, SVG and lightweight 2.5D first; evaluate Three.js selectively, Blender only where hardware and storytelling justify it. Whisper for timing, FFmpeg for encoding and audio QC. Do not add paid services or cloud billing.
- Reference visual parity is a human review decision, not a resolution or motion metric. No promise of virality.
- Preserve existing Branch 1 production/publisher gates and duplicate fences. No historical project edits, schedule edits, publication, or automatic release from this development branch. Daily target 2 Shorts + 1 long only when content clears all gates.

## Versioned milestones (equal-weight checklist, not time estimate)

| ID | Acceptance evidence | State |
|---|---|---|
| 01 | Versioned requirements and isolated branch | Implemented in this branch |
| 02 | Remotion runtime 4.0.534 and CLI verified locally | Verified |
| 03 | Native HD 9:16 animated benchmark, 90 decoded frames | Verified; SMOKE_QA.json |
| 04 | Native HD 16:9 animated benchmark, 90 decoded frames | Verified; DUAL_MOTION_QA.json (90 frames at 30 FPS) |
| 05 | Reusable visual tokens, typography, safe-area layout and scene primitives | Verified; DESIGN_REVIEW_QA.json (four native stills; layout/contrast checks) |
| 06 | Storyboard and research/evidence template for differentiated topics | Verified; EDITORIAL_REVIEW_QA.json (three official-source-linked review storyboards; 10 offline tests) |
| 07 | Meaningful transitions, camera, asset rights and sharpness checks | Verified benchmark and screening primitives; MOTION_REVIEW_QA.json (90 native-HD vertical frames; 8 offline tests; rights approval and full pilot review remain pending) |
| 08 | Preferred narration and real listening review, aligned captions | Technical implementation verified: NARRATION_REVIEW_QA.json, CAPTION_CORRECTION_QA.json, CAPTION_PREVIEW_QA.json; owner accepted current voice for now; full AV review pending |
| 09 | Licensed sound design, intelligibility and mix QC | Technical implementation verified: SOUND_MIX_QA.json, ENCODED_SPEECH_QA.json; subjective mix listening and full AV review pending |
| 10 | Complete original Short, visual and full playback review | Rendered and technical QA verified; SHORT_PILOT_QA.json (581 frames; representative-frame inspection); owner playback pending |
| 11 | Complete long-form pilot, full playback review | Rendered and technical QA verified: LONG_PILOT_QA.json (3360 frames; 112 seconds; actual Git test); playback and raw ASR review pending |
| 12 | Owner acceptance, historical workflow regression and performance review plan | RC1 audit implemented; FINAL_READINESS_QA.json; owner acceptance, actual capture gate, daily production integration and real symlink regression pending |

## Runtime licensing

Official Remotion pricing and FAQ checked 2026-11-26: individuals and qualifying teams up to three may use the free license, including commercial and automated usage, subject to the full terms and combined headcount rules. Eligibility is not independently attested here; stop before any paid license or billing. https://www.remotion.dev/docs/license/faq ; https://www.remotion.dev/docs/terms .

## Evidence and reproduction

See motion-v2/b1v10/README.md. The three-second benchmark is an illustration only, with no audio and no approval. The original smoke source and report are preserved. Neither the storage-capacity illustration nor its benchmark outputs are new publication candidates. A landscape still is not a landscape motion pass. Do not treat technical motion as evidence of viewer retention or production parity.

## RC2 follow-up

Actual Windows console footage integrated into the Short; see REAL_CAPTURE_QA.json and REAL_PROOF_SHORT_QA.json. Legacy validator and full creative approval remain blocked. Long-form actual capture and daily production integration remain open.

## RC3 follow-up

Actual Git console excerpts integrated into the long pilot and verified: GIT_CAPTURE_QA.json and REAL_PROOF_LONG_QA.json. Both original pilots now have actual-capture variants. Creative/mobile review, full playback, legacy receipt compatibility, second Short and daily integration remain open.

## RC4 follow-up

Mobile-focused hybrid Short rendered and verified (FOCUS_SHORT_QA.json). Five focused real-evidence panels with staged reveal timing. Long-video creative pass and owner playback remain pending.

## RC4 phase 2 follow-up

Long-video focused evidence alternate rendered and verified (FOCUS_LONG_QA.json); both pilots have initial creative-polish variants. Full subjective acceptance remains open. Next: second complete Short, production validator and daily workflow integration.

## RC5 follow-up

Second Short rendered and technically verified (FLOAT_SHORT_QA.json). Two Shorts and one long pilot now exist. Production validator compatibility, daily workflow integration and final release acceptance remain pending.

## RC6 follow-up

Review-only Windows capture adapter and independent media verification implemented for all three pilots (RC6_PRODUCTION_REVIEW_QA.json). All technically pass, all remain blocked by unchanged proof-first creative gate. General receipt and daily workflow integration and final release approval remain open.

## RC7 phase 1

Three opening evidence revisions independently verified (RC7_OPENING_QA.json); proof starts at frame zero in each. Legacy creative and approval holds remain; editorial copy corrections and daily production integration pending.

## RC7 phase 2

Corrected Short opening copy and tested local daily review intake of all three exact pilots. RC7_EDITORIAL_QA.json and RC7_DAILY_REVIEW_QA.json. Generic receipt identity screening implemented; legacy approval and real action gate remain open. No unattended daily rendering or YouTube scheduling.

## RC8 phase 1

Continuous actual Python float capture and six-beat review brief validated; see RC8_LIVE_SHORT_QA.json. One of three pilots meets structured creative brief schema; legacy receipt, mobile and playback review, fresh daily topics and release approval remain open.

## RC8 phase 2

Continuous actual SHA-256 capture and six-beat review brief verified; see RC8_SHA_SHORT_QA.json. Both Shorts now pass structured creative brief validation. Continuous long-video proof and all release requirements remain open.

## RC8 phase 3

Continuous Git bisect, actual repair and successful retest integrated and verified; RC8_GIT_LONG_QA.json. All three pilots now pass structured creative brief validation. Legacy capture receipt compatibility, fresh daily generation, subjective quality and release approval remain open.

## RC9 phase 1

Existing Branch 1 validator accepts a distinct Windows continuous capture receipt with evidence binding. All three RC8 pilots independently decoded and passed structured review. RC9_BATCH_QA.json. Publisher unchanged, zero release-ready; fresh daily generation and approval pending.

## RC9 phase 2

Three fresh researched topics and actual isolated experiments; historical duplicate screen of 185 manifests. First new path_suffix Short generated and verified. ZIP narration passed, SQL narration held. Remaining capture/render adapters and live inventory pending. No release.

## RC9 phase 3

First entirely new daily batch generated, two Shorts and one 59.3s landscape video. All three pass technical and structured creative review; RC9_FRESH_BATCH_QA.json. Unattended generation, live inventory, subjective approval and release remain pending.

## RC10 phase 1

Restartable local nine-stage review runner exercised: seven adopted verified stages and two newly generated ZIP stages; actual resume unchanged and unregistered next-day refusal. RC10_RUN_QA.json. New daily topics, unattended scheduling and release acceptance remain open.

## RC10 phase 2

Second registered date and reusable capture/render adapters; two new Shorts produced and verified, SQL fixture passed with media pending. RC10_1129_TOPIC_QA.json. Live inventory, unattended daily selection and release approval remain open.

## RC10 phase 3

Second complete original daily review batch and cross-date audit; all nine stages revalidated, no overlap in prior topic or media identities, no release approval. RC10_SECOND_BATCH_QA.json. Manual topic registration, live inventory, visual polish, unattended scheduling and acceptance remain.

## RC11 phase 1

Two polished November 29 vertical exports: larger evidence/captions, event-timed diagrams, exact original audio retained. RC11_SHARED_SHORT_QA.json and RC11_GROUP_SHORT_QA.json. Long-video polish, new release manifests, live inventory, unattended production and human playback remain open.

## RC11 phase 2

Landscape visual polish and exact three-video review audit complete. RC11_POLISHED_BATCH_QA.json. Original audio preserved; integration, live inventory and release acceptance remain open.

## RC12 phase 1

Mandatory visual polish integrated into registered daily runner, actual hybrid run and exact restart passed. RC12_REVIEW_QA.json. New topics, live inventory, unattended scheduling and release acceptance remain open.

## RC12 phase 2

Six researched bounded candidates, two disjoint date selections and one newly generated generic Short verified. Finite curated pool; five other media candidates, live inventory, unattended execution and approval remain pending.

## RC12 phase 3

Complete November 30 generic review batch, explicit narration revisions, restartable runner and exact resume verified. RC12_GENERIC_BATCH_QA.json. Live inventory, richer visual storytelling, finite pool replenishment, unattended scheduling and release approval remain.

## RC13 phase 1

Animated results on all three November 30 review exports; exact audio retained, 18 entrance-motion and 21 sampled source/caption checks passed. Corrected RC12 overlay-coordinate metadata in new reports only. RC13_ANIMATED_BATCH_QA.json. New renderer integration, richer pacing, live inventory, unattended scheduling and release approval remain open.

## RC13 phase 2

Direct animated renderer supports six topic layouts and correct overlay metadata; portrait export passed. New 96.57s UNION narration passed, but two Windows capture attempts failed; landscape output and unattended production remain held. No release.

## RC13 phase 3

Recovered long-duration Windows recording using DPI-aware dedicated bitmap and delayed compression; fresh 96.57s UNION landscape export and audit passed. RC13_UNION_GDI_AUDIT_QA.json. Daily integration, December 1 Shorts, live inventory, unattended scheduling and approval remain open.

## RC13 phase 4

Complete December 1 review batch using integrated direct-render runner and explicit recovery; both new Shorts and existing UNION verified; identical restart. RC13_DEC01_BATCH_QA.json. Unattended reliability, live inventory and approval remain open.

## RC14 operational handoff

Exact December 1 review packages, protected owner inventory guard, bounded capture retry with real recovery test, age-matched feedback and December 2 researched candidate replenishment implemented. Live inventory, signed release, main artifact transport, fresh-date capture/render integration and unattended backend remain open. No uploads or schedules.

## RC15 isolated capture

Installed free WSL dependencies, verified two actual December 2 Shorts with headless capture and date-driven runner, accepted numeric representation-only SUM narration correction. Long capture rejected twice around 32s; no complete unattended batch or release. See RC15_SHORTS_REVIEW_QA.json.

## RC16 monotonic capture

Full 90.9s SQL capture and landscape render verified; December 2 complete mixed-backend review batch, strict XCB receipt/tamper tests and runner journal/retry integration with actual Short smoke and identical restart. Unattended full-batch and scheduler activation, live inventory, owner release approval remain open. See RC16_BATCH_QA.json.

## RC17 scheduled review and scene repair

Actual Task Scheduler production failed closed on ASR after one accepted Short. Two explicit single-scene repairs and final scheduled recovery audit completed all three December 3 review videos. See RC17_BATCH_QA.json. No recurring activation or release.

## RC18 review queue and release handoff

Six exact review packages for Dec 2–3, nine-candidate live owner guard, daily review-only 06:30 IST queue registered and verified empty no-op. Fresh automatic regression task launched, final outcome pending. No YouTube mutation. Live OAuth and approved fresh selection adapters remain open.

RC18 fresh task result: actual unattended three-video regression completed, two automatic scene repairs, exit 0. RC18_FRESH_BATCH_QA.json. No publication or new fresh queue job.

## RC19 multi-day fresh queue

Two date-bound research selections registered, actual nonempty scheduled job launched, multi-scene audio recovery verified with exact PCM and ASR, 15-candidate inventory guard. Full fresh production outcome pending; real OAuth refresh failed. No release.

## RC20 recovery preflight

December 4 scheduled job verified two of three outputs; 291-frame repaired narration failed the existing capture minimum. Versioned multi-scene recovery now checks duration before capture and uses equivalent longer sorting narration. Eight targeted tests passed. Full recovered batch, queue reconciliation, live OAuth and signed handoff remain open until independently verified. No release.

## RC21 reconciliation and review handoff

Recovered Dec 4 queue reconciled with exact media hashes and original failure evidence, repeat invocation verified. Three unsigned review packages generated; queue health reports one remaining fresh registered date. Twelve targeted regression tests passed. Continuous replenishment, fresh unattended queue completion, live inventory and protected approval/release remain open.

## RC22 replenishment and credential recovery path

Three new source-backed December 6 topics registered, 203 historical/reserved records screened, actual first Short recovered from ASR rejection and technically verified. Two fresh queue batches, six topics. 31 targeted and inventory tests passed. Protected read-only RC22 OAuth diagnostic workflow and owner runbook added; actual reauthorization, main integration and full unattended production remain open. No publishing.

## RC23 scheduler recovery checkpoint

Actual Windows task failed before pipeline entry; original task backed up, missed-run recovery enabled and console-free logged launcher installed. Demand-start entered fresh Dec 5 production; first audio accepted six exact scenes. New audit and 23 targeted tests passed; no full batch or automatic clock-trigger completion claimed. Remaining owner OAuth, protected release and real analytics held.

## RC23 acceptance and RC24 transport preparation

Actual fresh Dec 5 scheduler demand run and independent media audit passed, three unsigned handoffs and two verified local portable review archives created. 25 targeted regression tests passed. Natural daily trigger, research replenishment, live OAuth authorization, protected artifact transport and audience feedback remain open. No YouTube changes.

## RC25 protected transport and read-only OAuth renewal

Public repository confirmed; encrypted artifact bridge and owner-operated read-only credential renewal implemented. Six real videos roundtrip verified locally, 20 focused tests passed. Protected main activation, owner consent, natural schedule, further topic replenishment and real Studio observations remain open. No publication or spending.

## RC26 audience feedback

Private registry and timestamped age-matched intake implemented, 8 tests passed. Actual empty intake yields waiting status and no metrics; vidIQ zero credits. No audience gain claimed. Real Studio observations and operational release gates remain required.

## RC27 acceptance checkpoint

New Dec 7 fixture-backed selection and expanded queue/inventory guard tested, two future review batches registered and verified. Natural clock trigger, real RC27 render, live authorization, protected publishing and real audience data remain outstanding. 56 targeted tests passed. No release authorized.
