# Posting the next quote image to @realmofthegreats

Used by the scheduled task. Each run posts exactly ONE image.

1. Read quote_queue.json and quote_posted.json (create `{}` if missing) in this folder.
   The next item is the first queue entry whose id is not a key in quote_posted.json.
   If none is left, post nothing and report "queue finished".
2. Instagram goes through Composio, connected account id `instagram_moony-pol` (alias `realmofthegreats`, IG user_id 17841450061999230)
   (NOT the default @brixton.bruno account). Always pass account="instagram_moony-pol".
   First call INSTAGRAM_GET_USER_INFO (ig_user_id "me") and check username == realmofthegreats.
   If it isn't, STOP and report. Never post to another account.
3. INSTAGRAM_POST_IG_USER_MEDIA: ig_user_id from step 2, image_url and caption from the item (caption as-is).
4. INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH with that creation_id.
5. Add `"<id>": {"media_id": ..., "at": "<UTC time>"}` to quote_posted.json, write it, re-read it 10 s later to confirm.
6. If any step fails, don't retry more than once. Report the error.
