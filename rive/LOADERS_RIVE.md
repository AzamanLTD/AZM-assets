# Loader and feedback Rive artboards

One .riv per artboard, same convention as `ONBOARDING_RIVE.md`: two-tone (accent plus its tint), no glow or shadow, transparent background, no embedded fonts or images. Every mark is built from the real three-tier Azaman mark (`AZM-frontend/assets/brand/azaman_mark.svg`), never a substitute shape. The tick and cross are plain strokes.

Shared view-model enum `MotionTier`: full | lite | still. Every machine has `accent` (color, default Azaman blue 0A499E), `reducedMotion` (bool) and `tier`. When `reducedMotion` is true or `tier` is still, the machine uses a static pose and nothing moves. Lite uses a short fade with no travel or spring.

| File | Artboard | State machine | View model inputs | Full | Lite | Still / reduced motion | Size |
|---|---|---|---|---|---|---|---|
| az_loader.riv | loader 160x160 | Loader | busy (bool), progress (number 0-1), accent, reducedMotion, tier | The three tiers pulse in turn, foundation to crown, 1.8 s loop while `busy` | All three tiers breathe together, 1.6 s loop | Tiers held at 45% while `busy`, no motion | 17,746 B |
| az_success.riv | success 160x160 | Success | fire (trigger), accent, reducedMotion, tier | Disc eases in with a soft overshoot, tick draws on, tick settles (1.0 s) | 0.2 s fade of disc and tick | Final pose shown at once | 14,842 B |
| az_fail.riv | fail 160x160 | Fail | fire (trigger), accent, reducedMotion, tier | Disc fades in, cross draws on, then a gentle damped side shake (about 6 px, 1.0 s). Accent colour only, no red | 0.2 s fade | Final pose shown at once | 14,822 B |
| az_pull_refresh.riv | pull_refresh 64x64 | PullRefresh | pull (number 0-1), busy (bool), accent, reducedMotion, tier | Mark rises, grows and fades in as `pull` goes 0 to 1, then turns once per 1.2 s while `busy` | Mark held raised, no spin | Mark held raised, no spin | 15,149 B |

Notes for the app wiring:
- `progress` on the loader is a determinate fill, tier by tier (foundation at 0 to 1/3, middle to 2/3, crown to 1). Leave it at 0 and set `busy` for an indeterminate wait. Unknown progress must not be sent as 0 for a determinate display; use `busy` only.
- `pull` should be set to 1 while `busy` so the mark stays raised during the spin.
- Success and fail replay on every `fire`; they rest empty until the first `fire`.
- Sizes include the free-plan Rive watermark overhead (about 11 KB, per the plan note); the budget is 25 KB each. The 100 KB budget in the onboarding notes is met by a wide margin.
- Verified in the editor: structure validation, artboard captures and headless state-machine simulation (busy on/off and reduced motion on the loader, fire on success and fail, busy on/off on the pull refresh). The `tier` enum cannot be driven by the editor simulator, so the lite and still branches are checked by their conditions only.
- Not yet tested in the Flutter runtime or on a device.
