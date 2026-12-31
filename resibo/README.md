# RESIBO — Episode 1

An original Tagalog vertical short (1080×1920, 30 fps) in the "ink-outline puppet in a lit 3D set" style.
Everything is made by code: puppets (Canvas), sets and lighting (Blender's `bpy`), score and foley (NumPy), voices (VoxCPM2, Apache-2.0).

## Shots

| Shot | Time (s) | Framing | Camera | Vertical FOV | Light |
|---|---|---|---|---|---|
| 1a | 0.0–1.3 | Padlock and key, tight | slow push | 36°→34° | Golden exterior |
| 1b | 1.3–2.9 | Maya at the gate, low angle to the street | push | 46°→43° | Golden, backlit |
| 2a | 2.9–5.0 | Low wide of the house, her boxes on the sidewalk | dolly in | 50°→50° | Golden |
| 2b | 5.0–8.3 | High crane looking down over the gate | crane down | 47°→45° | Golden |
| 3 | 8.3–12.5 | Water station flashback | lateral dolly | 48°→44° | Cool fluorescent |
| 4 | 12.5–17.1 | Berto, arms crossed, low hero angle | push | 50°→46° | Golden |
| 5 | 17.1–19.3 | Maya shocked | snap push | 46°→43° | Golden, backlit |
| 6 | 19.3–22.1 | Over Maya's shoulder, Berto dangles the key | creep | 42°→39° | Golden |
| 7a | 22.1–23.8 | Neighbour's view through the window | drift | 33°→32° | Dusk |
| 7b | 23.8–26.1 | Maya picks up her bag and smiles | push | 50°→47° | Dusk |
| 8 | 26.1–29.4 | Maya close-up | slow push | 45°→43° | Dusk |
| 9 | 29.4–31.2 | Berto shouts, gate slams | push | 58°→56° | Dusk |
| 10 | 31.2–33.3 | Padlock cutaway, latches snap | orbit in | 40°→37° | Studio |
| 11 | 33.3–34.9 | Berto counts cash on the sofa | dolly in | 52°→47° | Warm lamp |
| 12 | 34.9–41.9 | Receipts drop from the biscuit tin, push to PAID + signature | crane in | 40°→34° | Warm lamp, cool fill |

## What to edit

| To change | Edit |
|---|---|
| Dialogue, captions (`*word*` = yellow), voice descriptions | `script.py` |
| Acting, camera moves, cut points | `shots.py` |
| Character design, expressions, hand props | `sprites/puppet.js` |
| House, street, store, gate | `sets/street.py` |
| Station, sala, receipts, padlock cutaway | `sets/rooms.py` |
| Sun, sky and lamps for each mood | `setup()` in `render.py` |
| Colour grade, caption style, titles | `post.py` |
| Music and sound effects | `audio/mix.py` |

## Run it

`W` is a work folder. Copy `voices/` to `W/vo` to reuse the recorded lines.

```bash
pip install bpy numpy scipy pillow opencv-python-headless soundfile   # Python 3.13
npm install playwright

# only when the dialogue changes (second environment: pip install voxcpm faster-whisper)
python audio/tts.py   W/vo <VoxCPM2 folder>
python audio/align.py W/vo <faster-whisper-large-v3-turbo folder>

python poses.py W/vo/align.json W/poses.json && node sprites/render.js W/poses.json W/spr
SCALE=.5 SPP=4 OUT=t python render.py W s4,s8 3       # three quick test frames per shot
SCALE=.75 SPP=6 python render.py W s1a,s1b,s2a,s2b,s3,s4,s5,s6,s7a,s7b,s8,s9,s10,s11,s12 all
python audio/mix.py W && python post.py W W/resibo.mp4
```

The first render of each set bakes its bounce light into `W/lm` (1–7 minutes). Delete that set's file there after changing
its geometry or lights. A stopped render picks up where it left off. A full render takes about 95 minutes on 4 CPU cores.
