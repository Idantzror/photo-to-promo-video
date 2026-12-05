TECHNICAL NOTES - how the script works

1) THE SCRIPT
make_video.py in this folder is the complete script. It's a cleaned-up copy of the one that made
a sample product video: same photos, text, timings and effects. The only changes are an easy SETTINGS
section, relative paths instead of my computer's paths, and a progress printout.
No separate ffmpeg filter command was used: Python (Pillow) draws every frame, and ffmpeg only encodes them.

2) THE FFMPEG COMMAND (called from inside the script)
ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart promo.mp4
- -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i -   : read raw RGB frames from the script (stdin), 1080x1920 at 30 fps
- -c:v libx264 -preset medium -crf 18                   : H.264, high quality (lower crf = better quality and bigger file)
- -pix_fmt yuv420p                                      : plays on phones, Shopify, Instagram and so on
- -movflags +faststart                                  : starts playing before it fully downloads
- No audio track (silent video).

3) TECHNIQUES (all done in Python with Pillow, not ffmpeg filters)
- Scaling / crop: each photo is center-cropped to 9:16 around a chosen focus point (focus x/y), then
  resized with LANCZOS to 1.2x the output size (1296x2304), so zooming never shows edges or blurs much.
- Zoom (Ken Burns effect): each frame crops a slightly smaller or bigger area and scales it to 1080x1920
  (Image.transform with EXTENT + BICUBIC). Zoom speed follows a "smoothstep" curve (eases in and out),
  e.g. 1.00x to 1.12x over 3 seconds.
- Transitions: 0.5-second crossfade, where clips overlap and the frames are blended (Image.blend).
- Text: Poppins SemiBold, centered, dark brown RGB (74,46,31), starting 170 px from the top. Font size starts
  at 86 and shrinks if a line is wider than 940 px. Each text fades in over 0.5 s (after a 0.3 s delay)
  and fades out over 0.4 s before the next text or clip. The last text stays on to the end.
- Readability: a cream gradient (RGB 246,238,226, up to ~84% opacity) fades down from the top 640 px,
  behind the text.

4) VERSIONS USED ON MY COMPUTER
- FFmpeg 7.1.5 (Debian build, includes libx264)
- Python 3.13.5
- Pillow 13.0.0
Any recent versions should work (FFmpeg 5+, Python 3.9+, Pillow 9.1+).

5) LIBRARIES AND SERVICES
- External libraries: Pillow only (pip install pillow). Everything else is Python's standard library (os, subprocess).
- Programs: ffmpeg.
- Font: Poppins SemiBold (Google Fonts, SIL Open Font License, free for commercial use; included).
- No AI, no online services, no internet connection needed. Everything runs on your own computer.

6) WINDOWS
The script is written to run on Windows with Python, Pillow and ffmpeg installed: it uses relative paths
and calls "ffmpeg" from your PATH. Setup:
- Install Python from python.org and tick "Add python.exe to PATH".
- In Command Prompt: pip install pillow
- In Command Prompt: winget install Gyan.FFmpeg   (or download from gyan.dev and add its bin folder to PATH)
- Close and reopen Command Prompt, then check: ffmpeg -version
- In the kit folder: python make_video.py
I tested it on my Linux computer, not on a Windows PC.
