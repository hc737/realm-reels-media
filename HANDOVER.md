# Handover: Realm of the Greats (@realmofthegreats)

Written 19 Dec 2026 for a fresh Claude account taking over this project from the old one. Read this whole file before doing anything. Everything the old project had is in this repo: this file, `project/` (all scripts, images, captions, research, queues and logs) and the voiced reels at the repo root on `main`.

## 1. Who and what

- **Owner:** Harshit. UK based, time zone **Europe/London**. Give him times in UK time.
- **Instagram page:** **@realmofthegreats** (creator account). Display name "Realm of the Greats | Mindset". Bio: "Notes on discipline, money and power, learned from emperors, dons and champions. / One new note every day. Save the ones that hit you."
- **Goal:** grow the page as fast as is safe, fully hands-off. Harshit wants Claude to make and post content without asking for approval. Only ask him for things that can only be done on his phone, and bundle those asks.
- **His other Instagram account is @brixton.bruno. NEVER post, like, follow or comment as brixton.bruno.** It's the default account in both his Chrome and his Composio. Always check which account you're on before acting.

## 2. Harshit's standing rules

1. Hands-off. Make decisions yourself and post without asking. He gets annoyed when nothing goes out (15 Dec he was angry nothing was posted).
2. **Images only** now (since 18 Dec). No more reels unless he asks again.
3. **Carousels: max 4 slides**, short and concise. He'd rather have fewer multi-slide posts.
4. Approved look = **batch 03 style** (see section 4). Topics = famous figures, fictional and real: Breaking Bad, Sopranos, Godfather, Power, Queen of the South, The Gentlemen, Peaky Blinders style, Roman emperors, Stoics, Ronaldo, Kohli and other athletes. Lessons in your own words. No long script dialogue copied from shows.
5. Only use quotes with solid attribution. Skip famous misattributions.
6. Every caption goes through the `ig-caption` linter and `ig-human` detector skills (no em dashes, no AI words, one ask, 3 hashtags).
7. Never ask for or type his passwords. He won't pay for ElevenLabs or other paid voice tools.
8. Volume he chose (18 Dec): **7 posts a day** = 5 queue posts + 2 fresh extras.

## 3. How posting works (the part that matters most)

### Composio Instagram connection
- Posting goes through **Composio's Instagram toolkit** (official Instagram API).
- Connected account id **`instagram_moony-pol`**, alias `realmofthegreats`, IG user id **17841450061999230**.
- Composio's DEFAULT Instagram account is brixton.bruno, so **always pass `account="instagram_moony-pol"`** and first call `INSTAGRAM_GET_USER_INFO` (ig_user_id "me") and check `username == realmofthegreats`. If not, stop.
- If Harshit signs in to the same Composio account on the new Claude account, this connection should already be there. If it isn't, reconnect: he must switch instagram.com to @realmofthegreats in his browser BEFORE approving the Composio link, or it attaches to brixton.bruno again (this happened once).
- Single image: `INSTAGRAM_POST_IG_USER_MEDIA` (image_url + caption) then `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH` (creation_id). Carousels and stories (media_type STORIES, no stickers possible) also work through the API.
- The API only accepts aspect ratios between 4:5 and 1.91:1. 3:4 images get rejected, so pad them to 4:5 (1080x1350).
- The API cannot attach Instagram music. Harshit adds music in the app himself if he wants it.

### Image hosting
- The API needs public image URLs. Images are pushed to this public GitHub repo and served via jsDelivr pinned to a commit:
  `https://cdn.jsdelivr.net/gh/hc737/realm-reels-media@<commit-sha>/<path>`
- Quote images: branch `claude/project-thread-tied2r`, folders `quotes/` and `quotes45/` (4:5 padded, the ones used).
- Carousels and growth assets: branch `claude/project-thread-foe54x`, folder `growth/`.
- Free lead magnet PDF "The Quiet Hours": `project/instagram-growth/the-quiet-hours.pdf`, public at https://cdn.jsdelivr.net/gh/hc737/realm-reels-media@093f7499730b95856bed806611f6a7114ed85f27/growth/the-quiet-hours.pdf . The bio link can only be changed on his phone; not added yet.

### The queue (5 a day)
- `project/instagram-posting/autopost/quote_queue.json`: 22 posts (batch 03 and 04 alternating), each with `id`, `image_url`, `caption`.
- `quote_posted.json` is the log. Steps in `QUOTE_POSTING_RUNBOOK.md`.
- On the old account it posted at **07:52, 10:52, 13:52, 16:52, 19:52 UK**. At handover (19 Dec 02:19 UTC) posted: b03-01, b04-01, b03-02. The old account's scheduled task may have posted more since. **Before posting from the queue, list recent media on @realmofthegreats (Composio Instagram "get user media" tool) and skip any caption that's already live.** The queue runs out around 22 Dec; after that the daily extras cover the empty slots.

### Daily extras + engagement (the other 2 posts)
- Full plan: `project/instagram-growth/daily-playbook.md`. Twice a day, **12:20 and 21:20 UK**:
  1. Make one extra post: 12:20 = single note image, 21:20 = 4-slide carousel. Pick the figure and lesson with `ig-viral`, fact-check, lint caption. Push images to the repo, publish via Composio. Log in `project/instagram-growth/extras-log.md`.
  2. Engagement round in Chrome as @realmofthegreats: ~35 likes, ~7 saves, 4-5 comments written for each post (never generic), ~10 follows, 1-2 reposts, in the stoic / Godfather / Breaking Bad / athlete-mindset niche.
  3. Reply to new comments on our posts (`ig-reply`); DM only people who engaged (`ig-dm`). Never cold DM.
  4. Stay quiet unless something breaks; one short daily summary on the evening run.
- Safe limits for a new account: 15-20 follows, 60-80 likes, 8-10 comments a day. Spread them out. Stop at any action block.

### Chrome (Claude in Chrome)
- Harshit prefers Claude in Chrome for browser work. He's signed in to Instagram there.
- **instagram.com in his Chrome defaults to @brixton.bruno.** Switch with More > Switch accounts > realmofthegreats (no password needed). Check the sidebar Profile link says realmofthegreats before every action.
- Tips that worked: JS click on the like button works on image posts (check `svg[aria-label="Unlike"]` after). Repost button on a post page works on web. Keep JS loops to ~4 posts per call (45s timeout). Stories can't be posted from web (use the API).
- Meta Business Suite bulk upload never reached Instagram (tried twice). Don't use it.

## 4. Content style and how it's made

- **Approved style (batch 03):** plain black background, notes-app voice, inspired by @thequiettgrind (don't copy their posts). First paragraph is a bold hook about 1.45x size, body in light grey, lines starting with `*` become bold white payoff lines. Handle @realmofthegreats in grey under the text plus a faint tiled diagonal watermark so it can't be stolen.
- Generator: `project/quote-posts/make_notes.py` (Python + PIL, Inter font in `project/quote-posts/fonts/`). Input is a .txt with posts separated by `---` (see `batch-03-notes.txt`, `batch-04-notes.txt`). Output 1080x1440, then pad to 1080x1350 (4:5) for the API. Older generator `make_posts.py` = centred serif quote style (batch 01).
- Batches: 01 (20 centred quotes), 02 (notes style v1), **03 (approved)**, **04 (12 icon posts: Breaking Bad, Sopranos, athletes etc.)**. Captions: `project/quote-posts/captions-batch-03.md`, `captions-batch-04.md`.
- Carousels 01-04 (Marcus Aurelius 9 slides, Walter White 7, Godfather 4, Seneca 4) are all posted. Folders in `project/instagram-growth/carousel-0X/` with `caption.txt`. None left in reserve, so new ones are needed.
- What works in the niche (ig-viral, 18 Dec): **one famous figure + one lesson, figure named in the first line.** Marcus Aurelius and Breaking Bad posts in the niche hit 128k and 276k likes. Algorithm: sends (DMs to a friend) matter most, then saves and likes; carousel slide 2 must stand alone.

## 5. Page state at handover (end of 18 Dec)

- 4 followers, 60 following. 8 posts live on 18 Dec (3 queue + 4 carousels + the first). Best so far: Walter White and Godfather carousels.
- Stories: frames 1, 3, 4 from `project/instagram-growth/stories/` posted via API. Highlight covers made in `highlight-covers/` (Start here, Emperors, Dons, Athletes, Your notes); highlights must be set up on his phone.
- Profile redesign done (name + bio live). Still to do, phone only: pin the best 3 posts, set category "Digital creator", add the PDF link in bio, set up highlights. Plan and DM templates: `project/instagram-growth/profile-redesign-and-dms.md` (also logs accounts already commented on).
- Name changes are limited to 2 per 14 days; one was used on 18 Dec.

## 6. Older work (reels, paused)

- 34 reels made (minimal white stick figure on black, one accent colour, kinetic text, @what_opia-inspired but original). Voiced versions of all 34 are at the root of this repo on `main`. Engine (Python/PIL + ffmpeg) in `project/video-variations/engine/`. Captions in `project/instagram-posting/captions-*.md`. Research: `project/research/viral-hooks-and-next-batch.md`.
- Voice: free Kokoro-82M "Narrator" (am_michael), via sherpa-onnx; weights from GitHub releases because huggingface.co is blocked in the cloud sandbox. Its lexicon silently skips unknown words, so convert digits to words and use the patched lexicon `engine/story/lexicon-us-en.patched.txt`.
- Harshit's Mac folder with all outputs: `/Users/harshit/Movies/RealmReels` (quote images in `quote-posts-v2/`, `quote-posts-icons/` etc.).
- `project/instagram-posting/autopost/publish_next.py` + `queue.json` = the old direct Graph API script for reels (needs an INSTAGRAM_TOKEN he never set up). Composio replaced it.

## 7. Setting up the new account (checklist)

1. Connect the GitHub repo `hc737/realm-reels-media` to the new Claude project.
2. Connect **Composio** (same Composio login, so `instagram_moony-pol` carries over). Check it with `INSTAGRAM_GET_USER_INFO` on that account: username must be realmofthegreats.
3. Connect Claude in Chrome and the Mac (folder `/Users/harshit/Movies/RealmReels`).
4. Recreate the two scheduled tasks on the new account:
   - "Post next quote image": 07:52, 10:52, 13:52, 16:52, 19:52 Europe/London, following `project/instagram-posting/autopost/QUOTE_POSTING_RUNBOOK.md`.
   - "Daily extras + engagement": 12:20 and 21:20 Europe/London, following `project/instagram-growth/daily-playbook.md`.
5. **Turn off the old account's two scheduled tasks once the new ones exist**, or posts go out twice. (Old task ids: trig_01HQ3rZEtQh4hR8HoC3pJcDp queue, trig_01C4MjKjB4JkAKXNwzydGUsQ extras.)
6. Write the rules in section 2 and the account warnings in section 3 into the new project's memory.

## 8. Paste this as the first message on the new account

> I'm moving my Instagram project here from another Claude account. Read HANDOVER.md in the repo hc737/realm-reels-media (branch claude/project-thread-wl9inf, or main once merged) and the project/ folder in it. Then: check Composio account instagram_moony-pol is @realmofthegreats, see what's already posted on the page, set up the two scheduled tasks from section 7, and save my rules to memory. Keep going hands-off like before.
