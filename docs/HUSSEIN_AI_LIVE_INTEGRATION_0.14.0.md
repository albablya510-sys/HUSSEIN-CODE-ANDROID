# HUSSEIN AI live integration — 0.14.0

## Delivered in this stage
- Supabase Edge Function `hussein-ai-chat` deployed to project `vlyngtsrjbktragdrtit`.
- Function requires a Supabase-authenticated user JWT (`verify_jwt=true`) and independently resolves the user with `auth.getUser`.
- OpenAI API requests run server-side. The OpenAI key is read only from the Edge Function secret `OPENAI_API_KEY`; it is never included in Android source or APK.
- Model is configured by the Edge Function secret `OPENAI_MODEL` (default currently `gpt-5.5`).
- Android workspace receives a live chat entry, sends recent context to the Edge Function, renders responses, and stores per-account chat history locally.
- The existing owner-scoped Supabase project tables remain protected by RLS. The separate `hc_ai_conversations` table was added with owner-scoped RLS for the next cloud-sync stage.

## Required server configuration before live replies work
Set these Edge Function secrets in Supabase Dashboard → Edge Functions → Secrets:
- `OPENAI_API_KEY`: an OpenAI Platform API key.
- `OPENAI_MODEL`: a model enabled for the connected API project, e.g. `gpt-5.5`.

Do not put either secret in Android resources, BuildConfig, GitHub source, or the APK. The Edge Function returns a clear configuration error until the key exists.

## Next stages
1. Cloud conversation synchronization using `hc_ai_conversations`.
2. Project-aware context loading (project brief, phase, tasks, approvals).
3. Tool adapters for code review, file operations, and controlled build/test jobs.
4. Specialist media adapters for design, video, animation, and games.
5. Automated regression checks and a single consolidated APK build after the planned stages.

## Limitations
- This stage is a live text assistant endpoint and client UI; it does not yet edit files or execute builds through the model.
- Chat history is currently saved on the device per signed-in account. Cloud sync is a later stage.
- The Edge Function deployment is active, but real provider responses require the two server secrets above.
