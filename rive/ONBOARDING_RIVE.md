# Onboarding Rive artboards

One .riv per artboard (the editor export follows the focused artboard). Each is two-tone, no glow or shadow, transparent background, no embedded fonts or images. Text (the handle on the celebrate pill, "Checking") is drawn by the app.

Shared view-model enum `MotionTier`: full | lite | still. Every machine also has `reducedMotion` (bool); when true the machine rests on its static pose. `accent` (color) defaults to Azaman blue 0A499E.

| File | Artboard | State machine | View model inputs |
|---|---|---|---|
| az_greeter.riv | greeter 240x240 | Greeter | listening (bool), typing (bool), mood (number 0 neutral, 1 pleased, 2 puzzled), nod (trigger), wave (trigger), offline (bool), accent, reducedMotion, tier |
| az_celebrate.riv | celebrate 320x320 | Celebrate | fire (trigger), handle (string, unused, app draws text on the pill centred at 50% x, 83% y, 156x46), intensity (MotionTier), accent, reducedMotion |
| az_thinking.riv | thinking 160x160 | Thinking | busy (bool), ok (trigger), fail (trigger), accent, reducedMotion, tier |
| az_chapter_wipe.riv | chapter_wipe 360x640 | Wipe | progress (number 0-100, scrub; band fully covers at 50), chapter (number 0-4), accent, reducedMotion, tier |

Seal step uses the existing az_seal.riv (SealVM), unchanged.
Not yet tested in the Flutter runtime or on a device.
