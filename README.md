# Ambient sound library

Optional stereo loops for [Ambient](https://github.com/BlueBerry2100/serpantinum-ambient-plugin). Open the library in the mixer to download a single effect, one group or all four. Each loop lasts one minute. Playback works offline.

| Group | Sounds |
| --- | --- |
| Water | Soft rain, Slow surf |
| Wind | Wind in reeds, Valley breeze |

These are synthetic effects generated from filtered noise. No field recordings, music or third-party samples are included. The sound files in this release are dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The generator is licensed under [AGPL-3.0-or-later](LICENSE).

## Building a release

Run `python3 synth.py` with NumPy and FFmpeg with libopus installed. The generator writes Opus files to `dist/` and metadata to `catalog.json`. Set a new release tag in the generator before publishing a new version. Upload the generated files as GitHub Release assets first, then publish the matching catalog on main. Keep each sound ID, group and title stable across updates. Encoder versions may affect the checksums.
