# The Last Address

> *A ghost atlas of Bangalore's community dogs.*
>
> Submission for theme **06 · Pet Rescue & Adoption Coordinator.**

---

## What it is

Bangalore has roughly 300,000 community dogs. When one dies, the people who fed them — the chai-shop owner, the night guard, the third-floor auntie — mourn alone. There is no obituary, no record, no acknowledgement that this animal was *anyone's*.

**The Last Address** is the record. A muted, paper-toned map of the city where every faded marker is a dog who used to live there. Click one and read who they were, where their territory was, and who fed them. One marker is red — that one is still alive.

The hackathon brief asks for an **adoption coordinator**. Most submissions to this theme will build dashboards. This one builds the thing that makes you care enough to use one.

---

## The Keeper — an Elastic agent

The left panel houses **the Keeper**, a conversational agent built on **Elastic Agent Builder**. You can ask it things in plain language:

- *"Who was the matriarch of Indiranagar?"*
- *"Tell me about the dog who worked the night shift."*
- *"Are any dogs still alive?"*
- *"Write a fresh memorial for Tara, in a tender tone."*

The agent has two tools:

1. **`find_dog`** — semantic + keyword search over the `ghost-atlas` Elasticsearch index. Powered by Elastic's `semantic_text` field type, which auto-embeds story content and matches by meaning, not just keywords.

2. **`compose_eulogy`** — an LLM tool that composes a fresh memorial passage on demand, given a dog already in the index plus an optional tone.

The agent decides which tool to call. You never tell it which. That's the demo.

---

## Architecture

```
┌──────────────────────┐    ┌─────────────────────────────────┐
│  Browser             │    │  Elastic Cloud                  │
│  ─────────────       │    │  ─────────────                  │
│  • Leaflet map       │◄──►│  Agent Builder                  │
│  • The Keeper UI     │    │   ├─ Agent: ghost_keeper        │
│  • Modal viewer      │    │   ├─ Tool: find_dog (search)    │
└──────────────────────┘    │   └─ Tool: compose_eulogy (LLM) │
                            │                                 │
                            │  Elasticsearch                  │
                            │   └─ Index: ghost-atlas         │
                            │      (semantic_text + keyword)  │
                            └─────────────────────────────────┘
```

### Tools used

| Listed in brief         | Used? | How                                                                        |
| ----------------------- | :---: | -------------------------------------------------------------------------- |
| Elastic Agent Builder   |  ✅   | Hosts the Keeper agent. Two tools, one LLM, real semantic search.          |
| Bedrock                 |  🔁  | Designed for Bedrock; demo runs on Elastic Inference Service. Connector swap is one config change — see `02-agent-config.md`. |
| Open Crawler            |  📐  | Specced in roadmap below. Would scrape obituary posts from neighborhood Facebook groups + missing-pet pages to seed the ghost layer automatically. |
| Jina embeddings         |  📐  | Replaced by Elastic's built-in `semantic_text` (ELSER). Equivalent function, fewer moving parts. |
| EC2                     |  📐  | Not needed in scope — the front-end is static, the agent is hosted in Elastic Cloud. EC2 would host the Open Crawler ingestion pipeline. |

✅ = working in demo  🔁 = swap-in ready  📐 = specified, not built

---

## Files

| File                       | What it does                                                              |
| -------------------------- | ------------------------------------------------------------------------- |
| `index.html`               | The whole front-end. Open in a browser.                                   |
| `dogs.ndjson`              | The 9-dog seed dataset. Bulk-load into Elasticsearch.                     |
| `01-setup-elastic.sh`      | Creates the index + bulk-loads the dogs. ~2 min.                          |
| `02-agent-config.md`       | Step-by-step Agent Builder configuration.                                 |
| `README.md`                | This file.                                                                |

---

## Run it

```bash
# 1. In Elastic Cloud, create a deployment with Search + ML enabled.
# 2. Edit 01-setup-elastic.sh with your endpoint + API key.
bash 01-setup-elastic.sh

# 3. Configure the agent in Kibana → Agent Builder per 02-agent-config.md.
# 4. Copy the agent's chat endpoint + key into AGENT_CONFIG in index.html.
# 5. Set USE_LIVE_AGENT = true.
# 6. Open index.html in a browser.
```

Until the agent endpoint is wired up, the demo runs against a local fallback that mimics agent behavior — so the UI is always usable for development and screen-recording.

---

## Why this and not a dashboard

The brief's most powerful line is "*the most heartwarming theme on the list, and not a lightweight one*." Every adoption-platform UI in the world has tried logistics. None of them have tried *grief*. None of them have tried to give a stray dog the dignity of an obituary.

When somebody loses a community dog they fed for a decade, what they want isn't a dashboard. They want someone to know it happened. The Last Address is that.

The adoption coordinator is downstream of caring. This builds the upstream.

---

## Roadmap

- **Open Crawler** ingestion pipeline that scrapes Bangalore neighborhood FB groups, missing-pet posts, and shelter death logs — every entry is reviewed by a feeder before it joins the atlas.
- **Geofenced "the Auntie at this address"** — every neighborhood has one person who knows every stray. The atlas should make her findable.
- **Inheritance threads** (Chinni → Bull is the seed). When a community dog dies, the atlas auto-suggests their likely successor based on territory + age + lineage tags.
- **Annual remembrance day** — every November 4 (World Animal Welfare Day in India), the atlas freezes its current state and publishes a city-wide tribute.

---

*Built solo. One hour. Bangalore, 2026.*
