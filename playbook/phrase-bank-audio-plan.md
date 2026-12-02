# Phrase practice audiobook: plan

Status: **built 2 Dec 2026.** Tool: [tools/practice-audio/](../tools/practice-audio/README.md) · spoken script: [script.md](../tools/practice-audio/script.md). Voice: **ElevenLabs v4, gamer Liam, teacher Jessica** (Mamunur picked it after a test of 7 voices; the plan below said Gemini). Slow = the normal clip at 80% speed.

Source: [phrase-bank-practice.md](phrase-bank-practice.md) (313 lines, ~2,850 words). The audiobook teaches what is in that file. When the file changes, we make the audio again.

## Goal

Two audiobooks with a natural **American English** voice, the way people really talk every day (gonna, wanna, gotta, let's, I'm, it's), not textbook English.

| Audiobook | How each sentence plays | Use it for |
|---|---|---|
| **A: Learn (3×)** | slow → pause → normal → pause → normal → pause | Learning new lines, copying the accent |
| **B: Practice (1×)** | normal → pause | Fast review, a run-through before recording |

**The pause is the most important part.** After the voice says a line, there is silence so **you say it out loud** (this is called *shadowing*). The pause is about 1.5× the length of the line, plus 1 second. Without pauses, it is just listening; with pauses, it is speaking practice.

## How it sounds (one example)

Audiobook A, section 3, phrase *let's see*:

> **Teacher:** Phrase: let's see. Listen, then say it after me.
> **Voice (slow):** Let's see what happens. *(pause: you say it)*
> **Voice (normal):** Let's see what happens. *(pause: you say it)*
> **Voice (normal):** Let's see what happens. *(pause: you say it)*
> **Voice (slow):** Let's see how much this one costs. *(pause)* … and so on.

Audiobook B, the same part:

> **Teacher:** Phrase: let's see.
> **Voice:** Let's see what happens. *(pause)*
> **Voice:** Let's see how much this one costs. *(pause)*

## Two voices

- **Teacher voice:** says the section names and short instructions ("Section 3. The 20 useful phrases. Listen, then say it after me."). Calm, clear, friendly.
- **Gamer voice:** says every practice sentence, like a calm American gamer playing live. This is the voice you copy.

Before making everything, we make **one test sentence in 4 voices**. You pick the 2 you like. (Gemini has many American voices; I will pick 4 good ones for the test.)

## Real American speech

Each line goes through a **spoken version** before the voice reads it. The written file stays as it is; the spoken version lives in a separate script file you can read along with.

**Mamunur, 2 Dec 2026: use ALL the short forms and linked sounds Americans use in day-to-day talk**, not only gonna / wanna / gotta.

**1. Short forms written in the script** (you see them and hear them):

| Full | Spoken | Example |
|---|---|---|
| going to | gonna | I'm gonna buy it. |
| want to · want a | wanna | I wanna try this. |
| have got to · have to | gotta | I gotta get more money. |
| got to | gotta | We gotta go faster. |
| kind of · sort of | kinda · sorta | It's kinda slow. |
| a lot of · out of | a lotta · outta | I'm outta money. |
| don't know | dunno (casual) | I dunno what this does. |
| let me | lemme | Lemme try this. |
| give me | gimme | Gimme the money. |
| come on | c'mon | C'mon, one more. |
| because | 'cause | I'll buy it, 'cause it's faster. |
| okay | 'kay / okay | 'Kay, what's next? |
| yes | yeah | Yeah, that's good. |
| all right | alright | Alright, what's next? |
| is not · are not · do not · cannot … | isn't · aren't · don't · can't … (always) | I can't buy it yet. |
| it is · that is · what is · there is · I will · we are · you would … | it's · that's · what's · there's · I'll · we're · you'd … (always) | That's crazy. |
| would have · should have · could have | would've · should've · could've (said "woulda / shoulda / coulda") | I should've bought that. |

**2. Linked sounds (said, not written).** The voice does these by itself; the prompt tells it to:

- **Flap T** (t between vowels sounds like a soft d): *a little bit* → "a liddle bit", *get it* → "geddit", *what is* → "whaddis", *water*, *better*.
- **Words run together:** *what do you* → "whaddaya", *did you* → "didja", *don't you* → "doncha", *got you* → "gotcha", *what are you* → "whatcha", *let's see* → "lessee", *I'm going to* → "I'm gonna / Imma".
- **Dropped sounds:** *and* → "n'" (rock 'n' roll), *them* → "'em" (kick 'em), *going* → "goin'", *probably* → "prob'ly", *suppose* → "s'pose".
- **Natural rhythm:** stress the important word, small words are quick and soft (*I wanna BUY it*, not *I WANT TO BUY IT*).

**3. Voice style prompt** (sent with every line): *a relaxed young American man, General American accent, playing a calm video game live at home, everyday casual speech with all natural contractions, reductions and linking (gonna, wanna, kinda, lemme, flap T), real conversational rhythm, not a narrator, not a teacher, not reading.*

**Rule:** Only what a normal American says in calm everyday talk. Meaning stays the same. **No heavy slang** you would not use on the channel (no "bro", "lit", "no cap", "sus", swearing). "Imma" and "dunno" are used a little, not in every line.

## What each section becomes

| Section in the practice file | In the audio |
|---|---|
| 1. How to practice | Teacher reads it once, short. No repeats. |
| 2. Your start | Every start, line by line. The greeting **5×** in A (it is the most important line). |
| 3. The 20 phrases | Teacher says the phrase name, then the 3 sentences. |
| 4–12 | Teacher says the section name, then every line. Notes like *(only after the first big upgrade)* are skipped. |
| 13. Full practice videos | Gamer voice plays the whole pretend video. In A: each line 3×. In B: once, like a real recording. |
| 14. Hard words | The word 3×, then the example sentence. Bangla is not spoken (the voice is English only); read the Bangla in the file. |

## Files you get

In `tools/practice-audio/out/` (not in git, MP3, play on Mac or phone):

```
A-learn/   01-how-to-practice.mp3  02-your-start.mp3  03-20-phrases.mp3 … 14-hard-words.mp3
B-practice/ 01 … 14 (same names)
A-learn-full.m4b   B-practice-full.m4b   (one file each, with chapters; works in Apple Books)
script.md          (the spoken version, to read along)
```

**One file per section**, so you can do one section a day (the plan in the practice file), and repeat a hard one.

**Length (guess):** B ≈ 40 min total. A ≈ 2 hours total (one section is ~5–25 min; section 13 is the longest).

## How it is built (the tool)

A new small tool **`tools/practice-audio/`**, next to `audio-check`. It reuses the same `OPENROUTER_API_KEY` in `.env`.

1. **Read** `phrase-bank-practice.md` → list of lines with their section.
2. **Spoken version:** make the casual American version of each line (rules above) → `script.md`. You can check and edit it.
3. **Make each sound once:** each line → Gemini TTS on OpenRouter, 2 versions (slow + normal). Saved in a cache by its text, so if you change 1 line later, only that 1 line is made again (cheap and fast).
4. **Build** both audiobooks locally with ffmpeg: join the clips, add the pauses, same loudness for all clips, small pause between sections.

Model: **Gemini Flash TTS on OpenRouter** (`google/gemini-3.8-flash-tts`, checked on OpenRouter 2 Dec 2026). Fallback: `google/gemini-2.5-pro-tts`.

**Cost (guess):** about **$1–2** for the full first build (~45 min of unique audio). Later changes cost cents.

**Why a new tool, not a new option in `audio-check`:** audio-check *listens* to your videos; this one *makes* audio. Keeping them apart keeps both simple. They share the same key.

## Steps

1. You approve this plan (and change anything you want).
2. I build the tool and make the **voice test** (1 sentence × 4 voices). You pick the voices.
3. I make **one section only** (section 3, the 20 phrases) in both versions. You listen and tell me: speed, pause length, voice, accent.
4. I fix it, then make all 14 sections.

## Later (ideas, not now)

- **Check my accent:** you record yourself reading a section; audio-check's AI ear compares it with the audiobook and tells you which words to fix.
- A section of **only the hard sounds for Bangla speakers** (th, v/w, z, final -s and -ed).
