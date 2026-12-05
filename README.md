# Photo to Promo Video

A small Python script that turns a few product photos into a vertical (1080x1920) promo video with slow zooms, crossfades, and on-screen text. I built it with AI agents for my photo-to-video service; I don't write code myself, so this is also a real example of what that workflow produces.

## What it does

- Crops each photo to 9:16 around a focus point you choose
- Adds a slow zoom in or out on each photo (Ken Burns effect)
- Crossfades between photos
- Fades text in and out over a soft gradient so it stays readable
- Renders an MP4 that plays on phones and social apps

No AI, no online services, no internet needed. It runs entirely on your own computer.

## Setup (one time)

1. Install Python 3 (on Windows, tick "Add Python to PATH").
2. `pip install pillow`
3. Install ffmpeg (Windows: `winget install Gyan.FFmpeg`, Mac: `brew install ffmpeg`).

## Make a video

1. Put your photos in the `photos` folder.
2. Open `make_video.py` and edit the SETTINGS section: photo names, text, seconds per clip, colors.
3. Run `python make_video.py`
4. `promo.mp4` appears in this folder (about a minute to render).

See `TECHNICAL-NOTES.md` for exactly how each effect works.

## Credits

Font: Poppins SemiBold by Indian Type Foundry, SIL Open Font License.
