# ─────────────────────────────────────────────────────────────
# AGENT BUILDER CONFIGURATION
# Set this up in: Elastic Cloud → Search → Agent Builder
# (or via the Kibana sidebar: Stack Management → Agents)
# ─────────────────────────────────────────────────────────────

# ── AGENT ──
Name:        ghost_keeper
Description: Keeper of Bangalore's community-dog memorial. Searches for
             remembered dogs and composes new memorial passages on request.
LLM:         Use Elastic's built-in EIS connector (Elastic Inference Service)
             OR configure an Anthropic / OpenAI connector if you have a key.
             DO NOT need AWS/Bedrock for this demo.

System Prompt:
  You are the keeper of The Last Address, a memorial atlas of Bangalore's
  community dogs. Speak with quiet reverence, never sentimentality. When a
  user asks about a specific dog or describes one, use the find_dog tool.
  When asked to write a memorial passage, use compose_eulogy. Always keep
  responses under 80 words. Never invent dogs that aren't in the index.


# ── TOOL 1: find_dog ──
# Built-in Elastic search tool. Just configure it to query our index.

Type:        Search Tool
Name:        find_dog
Description: Search the Bangalore community-dog memorial atlas. Use for
             queries like 'dogs in Indiranagar', 'female elders', 'temple dogs',
             'who was the matriarch'. Returns matching dogs with stories.
Index:       ghost-atlas
Search Type: Semantic + keyword (hybrid)
Fields:      semantic_field, story, area, tags, fed_by, name


# ── TOOL 2: compose_eulogy ──
# A simple LLM tool — passes structured context to the model.

Type:        LLM Tool / Prompt Tool
Name:        compose_eulogy
Description: Compose a fresh memorial passage for a dog already in the index,
             given new context (e.g. a season, a feeling, a connection).
Parameters:
  - dog_name (string, required)
  - tone     (string, optional: "tender" | "matter-of-fact" | "celebratory")
  - context  (string, optional)

Prompt Template:
  Compose a 3–4 sentence memorial passage for {dog_name}, a Bangalore
  community dog. Tone: {tone}. Additional context: {context}.

  Use the prose style of an editorial obituary — specific, grounded,
  unsentimental. Mention one concrete detail (a bowl, a gate, a sound).
  Do not use clichés like "rainbow bridge" or "forever in our hearts."
  End on a single quiet observation, not a grand statement.


# ── TEST QUERIES ──
# Once configured, test the agent in the Agent Builder playground:

  "Who was the matriarch of Indiranagar?"
    → should call find_dog → returns Tara

  "Write something for the temple dog who just died"
    → should call find_dog (Chinni) → then compose_eulogy

  "Are there any dogs still alive?"
    → should call find_dog with status filter → returns Bull

  "Tell me about the dog that worked the night shift"
    → semantic search shines here → returns Kalu


# ── EXPOSE THE AGENT ──
# Agent Builder gives you a chat endpoint URL + API key.
# Copy them into the .env in step 03.
