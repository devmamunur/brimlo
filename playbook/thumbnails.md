# Thumbnails — Premium v4 (the only style, from 30 Nov 2026)

1280×720. The image is made with GPT image or Gemini (Nano Banana) from **one master prompt** (below), with **no text**. The text is added in the **Canva template** (text style v3). Mamunur reviews; fix with a short follow-up message, never start over.

**Approved reference (Mamunur, 30 Nov 2026: "this one is perfect"):** [Move the Mountain premium v4](thumbnail-examples/2026-11-30-move-the-mountain-premium-v4.webp) + "MOVE THE MOUNTAIN" in text style v3. Every new thumbnail must reach this quality.

## What makes it premium

| | Premium v4 |
|---|---|
| Outlines | **very thick, clean, the same width everywhere** |
| Shading | **two tones per color: lit side + one hard-edged shadow shape**; small hard white highlights on shiny things |
| Colors | **very saturated and clean**: sky blue, lime green, warm orange, cool blue-grey. Never muddy or grey |
| Background | **very simple**: flat sky, 2–3 soft clouds only at the far edges, one band of ground. Only the main object and the action |
| Main object | **huge (about 60%)**, strong light side and dark side |
| Hand | **two-tone shading, natural fist grip** around the tool, thumb on top |
| Top 25% | **empty plain sky** for the Canva text |

```
┌──────────────────────────────────────────┐
│     MOVE THE MOUNTAIN  (Canva, v3)       │  ← top 25%: empty sky in the AI image
│                                          │
│        [ ONE HUGE OBJECT, CLOSE ]        │  ← ~60%, one small funny detail
│                                          │
│                    tool → doing the job ✋🧥│  ← navy sleeve + gold cuff
└──────────────────────────────────────────┘
```

## The rules

1. **Paint:** premium 2D cartoon vector like a high-end mobile game ad. Very thick, clean, uniform black outlines. Two-tone cel shading on every color (lit side + one hard-edged shadow shape), small hard white highlights on shiny parts. Extremely saturated, clean colors. Few, big, simple shapes. Never clip art, never flat one-tone colors, never photorealistic, never 3D render, no airbrush or texture.
2. **Hands doing the job, only as many as the action needs:** **one hand** when one hand does the job (hold a straw, a tool, an item), **two** only when the action really needs two (peel, tear, hammer + chisel), **none** when the game has no hands. First-person cartoon hands from the bottom corner(s), **bare warm peach skin (never gloves)**, **navy (#0B1023) sleeves with a thin gold (#FFC83D) cuff**, natural grip on the tool. They do the game's main action **right now** (dig, peel, sort, crack, feed, scrape, open), not just hold a tool in the air. The tool does the job: fingers never touch what only the tool should. **Leg instead of hands** (kick games): all-navy trousers, no gold cuff, a clear knee/thigh from the bottom edge, a full white sneaker in side view.
3. **One huge object, close to the camera** (about 60%): the thing the game is about. It must look like the real game's object.
4. **Background = the game's world in big simple shapes** (clean sky, clouds at the far edges, one ground band), or an absurd amount of the resource drawn as big simple shapes (a sea of fish, a mountain of coins). **No small clutter** (houses, fences, extra people, small rocks, trees in the center). No radial lines.
5. **Colors:** bright for normal games. Dark or horror games may use dark red, purple or deep blue, but always strong and clear, never grey.
6. **One small funny detail** that matches the video (a tiny dug hole, a face on the object, an angry boss). Only one.
7. **Text: never drawn by the AI.** Added in Canva (text style v3): 2–3 words of the chore, or a true progress number / result ("0.01%", "1 BILLION", "MAX"). Never repeat the title's words.
8. **Only numbers you saw in the game.**
9. **Final file:** exactly 1280×720, JPG or PNG, under 2 MB (not .webp).

### Pick the action (one per video)

| Game type | Hand does this | Example |
|---|---|---|
| Clean / scrape / restore | Tool on the dirty object | Fingernail scraping a dusty town |
| Sort / pick up | One hand holds one item up, the pile behind | Hand holds an orange fish, crates of fish behind |
| Crack / mine / dig | Spoon, pickaxe or shovel in the object | Teaspoon of dirt scooped from a giant mountain |
| Feed / grow | Hand throws or sprays food at a hungry thing | Hand feeds a tomato to a giant worm |
| Open / gamble | Hands tear a pack or scratch a ticket | Hands rip a card pack, one golden card glows |
| Survivor / fight | Hand holds the weapon, the swarm behind | Hand holds a minigun, a wave of zombies behind |

## What to attach to the AI

1–2 frames from **our own recording** (`tools/transcribe/out/<video-name>/frames/`): the main object big and clear, and the action/tool if it helps. **Never attach** an old Brimlo thumbnail (the AI copies the old flat paint) or another channel's thumbnail (too close a copy).

## The master prompt (GPT or Gemini)

Fill the `[ ]` parts. Keep every part, including AVOID (the negative prompt).

```
Create a YouTube thumbnail, exactly 1280x720 pixels (16:9).

STYLE: premium 2D cartoon vector illustration, like a high-end mobile game ad. VERY thick, clean, uniform black outlines (same width everywhere) on every shape. Cel shading with exactly two tones per color: a bright lit side and one clear, hard-edged darker shadow shape (no soft airbrush, no texture, no noise). Small hard white highlight shapes on shiny parts. Extremely saturated, clean colors with strong contrast between light and shadow. Very few shapes, big and simple. Use the attached [GAME] screenshots only for the shape of [MAIN OBJECT] and the colors of [THE WORLD / RESOURCE]; redraw everything in this style. Do not copy any text, numbers or menus from the screenshots.

HANDS: first-person view. [ONE big cartoon hand comes in from the bottom-right corner / TWO big cartoon hands come in from the bottom-left and bottom-right corners — ONE if one hand can do it; delete this whole HANDS part if the game has no hands]. The hands are bare cartoon hands with warm peach skin (no gloves), thick black outline and two-tone shading (one hard-edged shadow shape), and wear dark navy blue sleeves (#0B1023) with a thin gold cuff (#FFC83D). Any tool is held in a natural fist grip: fingers wrapped around the handle, thumb on top. They are [DOING THE MAIN ACTION RIGHT NOW, e.g. scooping dark brown dirt from the mountain with a shiny silver teaspoon; a few crumbs fall from the spoon].

CENTER: [MAIN OBJECT, e.g. one giant rocky mountain] very close to the camera, taking up about 60% of the image, with a strong lit side and a clear dark shadow side, placed in the middle and lower part of the image (below the empty top band). It is the brightest and clearest thing in the picture. One small funny detail: [e.g. a tiny teaspoon-sized hole dug into the base of the mountain].

BACKGROUND: very simple. [THE GAME'S WORLD IN BIG SIMPLE SHAPES, e.g. clean bright sky-blue sky (lighter near the horizon), two or three big soft white cartoon clouds only at the far left and right edges, a band of bright lime-green grass at the bottom / OR AN ABSURD AMOUNT OF THE RESOURCE AS BIG SIMPLE SHAPES]. [for dark games: strong dark red and purple, still clear and saturated]. Nothing else: no houses, no fences, no extra people, no small rocks, no small details.

TEXT SPACE: keep the top 25% of the image (the top 180 pixels) completely empty: only plain [SKY / BACKGROUND COLOR, e.g. clear blue sky], with no objects, no peaks, no heads, no hands, no clouds in the center. Small clouds may touch only the far left and far right corners. Nothing important may reach into this band, because big text will be added there later. The main object and the action sit in the lower 75% of the image.

TEXT: none. No letters, numbers or words anywhere.

AVOID (negative prompt): any text, letters, numbers, words, thin or uneven outlines, clip-art look, flat colors with no shadow, soft airbrush gradients, painterly texture, noise, dull brown, grey or muddy colors, houses, fences, extra people, many small rocks, tiny details, many small objects competing with the center object, a loose or floating grip on the tool, photorealism, 3D render, realistic skin, realistic hands, photo, cinematic lighting, gloves of any color, extra fingers, more hands than the HANDS part says, an extra unused hand in a corner, hands or fingers touching what only the tool should touch, fake logos, watermarks, signatures, the YouTube logo, a mascot or logo stamp in any corner, borders, frames, small inset image boxes in any corner, split screens, arrows, emoji, radial lines, any object, peak or head reaching into the top 25%, blurry colors.
```

**Close-up version:** replace HANDS with `One big cartoon hand (bare peach skin, two-tone shading, navy sleeve with a gold cuff) comes in from the bottom-right and holds up [ITEM] right in front of the camera in a natural grip.`

## Fixing a result (don't start over)

Reply in the same chat with the image and change only 1–3 things:

- **Looks flat / clip art:** "Keep everything the same. Make all outlines twice as thick and the same width. Add one hard-edged dark shadow shape on every object. Make the colors brighter and cleaner. Remove every small background detail."
- **Bad grip:** "Keep everything exactly the same. Only fix the hand: the fingers must wrap around the [tool] handle in a natural fist grip, with the thumb on top of the handle. Add one hard-edged darker shadow shape on the hand (two-tone cel shading). Do not change anything else."
- **Top band not empty:** "Keep everything exactly the same, but move the [main object] lower and make it about 15% smaller, so the top 25% of the image is only clear [sky]. Nothing may touch that top band."
- **Object too small:** "Keep everything exactly the same, but make the [object] 40% bigger and closer."
- **Hand not doing the job:** "Keep everything the same, but the hand must be [scooping the dirt], not just holding the [spoon]."
- **Wrong sleeve:** "Keep everything the same, but the sleeve must be dark navy with a thin gold cuff, and the hand bare peach skin, no gloves."
- **Text appeared:** "Keep everything the same, but remove all text."

## Text style v3 (Canva)

- **Font: Lilita One**, all CAPS, one straight line, top center, about 60% of the image width, **never touching the main object**.
- **Two flat colors split by words:** first words **white #FFFFFF**, last word **gold #FFC83D** ("MOVE THE" white · "MOUNTAIN" gold). On a yellow, sand or gold background use **red #E63946** for the last word.
- **Thick black outline:** Effects → Outline, black, **thickness 85**.
- **Solid 3D drop = a black copy behind the text** (Canva can't do Outline + Shadow on one text): select the text → Cmd+D → Position → Advanced: copy at **X +2 px, Y +8 px** from the top text → **Backward** → text color **black**.
- Flat colors only: no gradient, no bevel, no glow, no tilt, no curve.
- **Canva template:** "Brimlo Thumbnail Template", https://www.canva.com/design/DAHcU2V5TVo/edit (Lilita One 60.7, Outline 85, top text X 241.3 / Y 23.6, black copy X 243.3 / Y 31.6). Each video: **File → Make a copy** (never edit the template itself) → change the words in **both layers** (select both first) → right-click the background → Replace background → Download PNG/JPG, 1280×720, under 2 MB.

## Text test (from 28 Nov 2026, 5 videos)

The next 5 videos get 2–3 chore words at the top in text style v3 (not the title's words: "EMPTY THE LAKE"). Then compare their CTR with the last 5 no-text videos in `/weekly-review` and keep the winner. Background: [four-channel study](../research/reports/2026-11-27-four-channel-study/README.md) (IdleAlex and KitGain use 2–3 big words, LuckyLemon uses none).

## Your 10-second check before upload

1. **Premium paint:** next to the [reference](thumbnail-examples/2026-11-30-move-the-mountain-premium-v4.webp), is it the same quality? Thick even outlines, two-tone shading, clean bright colors, no clutter. If not, use "Looks flat".
2. No text in the AI image, and the **top 25% is empty** for the Canva text.
3. Only as many hands as the action needs, five fingers each, a **natural grip**, navy sleeve + gold cuff, **doing** the job.
4. The center object looks like the real game.
5. Still clear at phone size (shrink it to ~160 px wide).
6. Text added in Canva in v3 and not covering the object. Thumbnail shows the action, title tells the joke, no repeated words; both match the first 30 seconds.

## Rules (always)

1. **One idea only.** One object, one action.
2. **Use the real game look.** Never promise what the video doesn't show.
3. **No Brimlo mascot or logo stamp in any corner.**
4. **No small square or framed image box in any corner.** One big subject fills the picture.
5. **No "100%" badge** unless you really finished the full game 100%.
6. **Never a number you did not read on screen.**
7. **Text never repeats the title.**
8. **Don't replace a thumbnail that works** (real CTR above ~5%).

## Screenshot plan while recording

Take screenshots (or note timestamps) of:
- the main object up close (to attach to the prompt)
- the world / the resource at its biggest
- the funniest moment (for the small funny detail)
- the biggest true number on screen (only if you want a number in the text)
