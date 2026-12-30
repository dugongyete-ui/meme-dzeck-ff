# Daftar Efek Target (dari pengguna, 2026-12-30)

Daftar efek yang diinginkan pengguna untuk bahan edit meme. Status implementasi dicatat di bawah daftar.

## Flash & Light Effects
White Flash, Red Flash, Blue Flash, Yellow Flash, Radial Flash, Film Burn, Light Leak, Lens Flare, Spotlight, Vignette, Glow Effect, Flash Blitz, Strobe Flash, Light Burst, Light Sweep, Neon Glow, Exposure Flicker, Camera Flash

## Glitch & Digital Effects
RGB Split, Chromatic Aberration, Digital Glitch, VHS Glitch, Datamosh, Pixel Sorting, Pixelate, Scanline, Static Noise, Digital Distortion, Signal Interference, Screen Tearing, Horizontal Glitch, Vertical Glitch, Color Shift, Digital Corruption, Glitch Shake, Error Screen

## Camera Transitions
Whip Pan, Whip Zoom, Crash Zoom, Fast Zoom In, Fast Zoom Out, Zoom Blur, Spin Transition, Camera Shake, Camera Rotation, Dolly Zoom, Push In, Pull Out, Snap Zoom, Pan Transition, Tilt Transition, Tracking Transition, Directional Blur, Motion Blur

## Comedy & Cartoon Transitions
Boing Transition, Comic Impact, Smash Cut, Pop Transition, Spring Bounce, Bounce Transition, Squash and Stretch, Cartoon Explosion, Smoke Puff, Dizzy Stars, Bubble Pop, Rubber Band Warp, Drop Transition, Cartoon Wipe, Comic Book Burst, Cartoon Spin, Overshoot Transition, Elastic Transition

## Distortion Effects
Fish Eye, Bulge, Pinch, Ripple, Wave Distortion, Heat Distortion, Liquid Warp, Melt Transition, Swirl, Mirror Distortion, Kaleidoscope, Perspective Warp, Barrel Distortion, Spherical Distortion, Tunnel Warp, Displacement Map

## Speed & Motion Effects
Speed Ramp, Speed Up, Slow Motion, Freeze Frame, Frame Skip, Stutter Effect, Echo Motion, Motion Trail, Time Rewind, Time Warp, Hyper Zoom, Velocity Blur, Frame Blending, Ghosting, Time Freeze, Reverse Playback, Acceleration Ramp, Deceleration Ramp

## Particle & Explosion Effects
Sparks, Fire Overlay, Smoke Overlay, Dust Explosion, Energy Burst, Electric Lightning, Shockwave, Debris, Confetti, Floating Particles, Magic Dust, Meteor Effect, Blood Splatter, Cartoon Explosion, Fireball, Electric Sparks, Particle Burst, Energy Ring, Flying Debris, Impact Dust

## Typography Effects
Pop-up Text, Bounce Text, Slam Text, Shake Text, Glitch Text, 3D Extrude Text, Spinning Text, Flying Text, Stretch Text, Wave Text, Impact Typography, Subtitle Punch, Typewriter Effect, Disintegrate Text, Kinetic Typography, Text Tracking, Text Explosion, Text Warp

## Meme Effects
Troll Face Pop-up, Meme Freeze Frame, Deep Fried Effect, Skull Pop-up, Vine Boom Impact, Sus Zoom, Windows Error Screen, Game Over Glitch, Bruh Effect, Bonk Effect, Among Us Pop-up, Emoji Explosion, Laughing Emoji Pop-up, Troll Zoom, Meme Face Distortion, Brainrot Effect, Subway Surfers Split Screen, Roblox Death Effect, Cartoon Bonk, Dramatic Zoom, Fake Crash Screen, Low Quality Meme Effect, Wide Face Distortion, Spinning Head Effect

## Screen & Overlay Effects
Black Bars, Film Grain, VHS Overlay, CRT Monitor Effect, Scanline Overlay, Noise Overlay, Dust Overlay, Scratch Overlay, Film Frame Overlay, Border Flash, Screen Crack, Screen Shake Overlay, Screen Pulse, Screen Inversion, Grayscale Flash, Negative Color, Thermal Vision, Night Vision, Fish Eye Overlay, CCTV Effect

## Transition Wipes
Linear Wipe, Radial Wipe, Circular Wipe, Diagonal Wipe, Clock Wipe, Iris Wipe, Zoom Wipe, Shape Wipe, Glitch Wipe, Light Wipe, Mask Reveal, Luma Wipe, Pixel Wipe, Split Screen Wipe, Cross Dissolve, Dip to Black, Dip to White, Morph Transition, Liquid Transition, Ink Splash Transition

## Audio-Reactive Effects
Beat Sync Flash, Bass Shake, Bass Zoom, Audio Waveform, Audio Spectrum, Beat Pulse, Sound Impact, Bass Drop Shockwave, Voice Reactive Zoom, Scream Glitch, Whoosh Motion, Record Scratch Freeze, Explosion Sync, Sound Reactive Text, Audio Driven Shake, Beat Reactive RGB Split

## Status implementasi (ffmpeg, tanpa aset luar)

Sudah bisa / sudah dipakai: semua Flash warna + Blitz + Strobe + Exposure Flicker, Vignette, Spotlight (vignette), Light Leak (gradient), Whip Pan/Zoom, Crash/Snap/Fast Zoom, Zoom Blur, Camera Shake burst, Rotation, Push In/Pull Out, Squash and Stretch, Pop/Bounce/Overshoot/Elastic (easing), Speed Up/Slow Motion/Freeze Frame/Reverse, Pixelate, Scanline, Static Noise, Color Shift, Glitch Shake, Fish Eye/Barrel (lenscorrection), Ripple/Wave (geq), Mirror/Kaleidoscope, Deep Fried (saturasi+kontras+noise), Low Quality (downscale+kompresi), Dramatic/Sus Zoom, Black Bars, Film Grain, Noise Overlay, Screen Inversion/Negative, Grayscale Flash, Thermal/Night Vision (pseudocolor), Dip to Black/White, Cross Dissolve (xfade), Linear/Diagonal/Circular Wipe (xfade), Beat Sync Flash/Bass Shake/Bass Zoom (dari timestamp SFX/beat manual), Vine Boom/Bruh/Bonk Impact (flash+shake+SFX), Pop-up/Slam/Shake Text (drawtext easing).

Perlu aset overlay transparan supaya bagus: Lens Flare, Glow/Neon Glow halus, Cartoon Explosion, Smoke Puff, Dizzy Stars, Bubble Pop, Sparks, Fire/Smoke Overlay, Confetti, Magic Dust, Lightning, Shockwave, Blood Splatter, Screen Crack, Dust/Scratch Overlay, Ink Splash, Emoji Explosion, Troll/Skull/Among Us Pop-up (gambar), Windows Error Screen (gambar), Subway Surfers Split Screen (video), Audio Waveform/Spectrum (showwaves/showfreqs bisa, tapi gaya terbatas).

Sulit/tidak prioritas untuk gaya v2: Datamosh, Pixel Sorting, Displacement Map, Morph Transition, Time Rewind halus, Text Tracking, 3D Extrude Text, Disintegrate Text.
