# Film style: the standard for every WebAppWala reel
The owner rejected the slide style of `poster_reel.py` (grey 3D objects, big slide text, robotic voice) as cheap. Reel 007 (`reels/007-gym-film.mp4`) is the bar. Never go below it.

**What it is.** A 25 to 32 second product film: real-looking footage, then one phone that tells the story, then the brand. One dark set, one accent (#5570FF / #2B4BFF), Geist, one short English line at a time, music and sound effects, no voice.

**Beats** (cuts sit on a 0.5 s grid at 120 bpm): 0 to 2.5 s shot A, hook. 2.5 to 5 shot B, the question. 5 to 11.5 the customer searches and finds nothing to compare. 11.5 brand line sweeps, the website builds itself. 14.5 to 19 scroll through what matters to that trade. 19.5 one tap. 21 the owner's notification. 23.5 to 28.5 logo, "Websites and apps for local businesses.", DM "DEMO".

**Make one for another trade** (work in a copy of this folder, outside the repo)
1. `scene.py` is the gym set (Blender as `pip install bpy`, Cycles). Build a new set for the trade in the same way: many real objects in real sizes, bevels, dark wall, light tubes, big soft lights, shallow focus, slow camera. Test one frame per shot at 24 samples, 50%, and look: objects must stand the right way, not float, and be clear at a glance. Then render `python3 scene.py w 0 1 40 100` (website photo) and shots a and b with `0 82 12 50 3` (about 20 s a frame, so run in the background).
2. Smooth to 30 fps: `ffmpeg -framerate 10 -pattern_type glob -i 'a0*.png' -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -q:v 2 s/a%03d.jpg` (same for b). Copy one frame of each to a.jpg and b.jpg, and w to w.jpg.
3. In `film.html` change the captions (CAP), search words, the three results, the website's name, headline, button and sections, the confirmation and the notification to that trade. Keep names invented, no ratings, prices or claims, and keep "Demo screens". Change the story, camera poses (K) and order between reels so they do not look copied.
4. `python3 shoot.py 1.2,4,6.6,...` saves stills t00.jpg...: look at about 15 at full size. Nothing may overlap, be cut off or be hard to read. Keep the top 170 px and bottom 300 px free of text that matters.
5. `python3 music.py` writes m.wav. Change the chords, key and pattern for each reel; keep the hits on the cuts.
6. `python3 rec.py 0 430 p1.mp4 N` and `rec.py 430 855 p2.mp4 N` (N = frames per shot), join with `-c copy`, add m.wav (loudnorm I=-14, then alimiter=limit=0.82:level=false), then encode at `-crf 20 -maxrate 7500k -bufsize 12M` so the file stays under 32 MB.
