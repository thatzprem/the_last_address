#!/bin/bash
# ─────────────────────────────────────────────────────────────
# THE LAST ADDRESS — Elastic Agent Builder Setup
# Run these commands in order. Total: ~10 minutes.
# ─────────────────────────────────────────────────────────────

# STEP 1 — Set your Elastic Cloud credentials
# Get these from your Elastic Cloud deployment page
export ES_URL="https://YOUR-DEPLOYMENT.es.cloud.es.io"
export ES_API_KEY="YOUR_API_KEY_HERE"

# STEP 2 — Create the index with a mapping that supports semantic search
curl -X PUT "$ES_URL/ghost-atlas" \
  -H "Authorization: ApiKey $ES_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "mappings": {
      "properties": {
        "name":    { "type": "keyword" },
        "years":   { "type": "keyword" },
        "area":    { "type": "text" },
        "lat":     { "type": "float" },
        "lon":     { "type": "float" },
        "fed_by":  { "type": "text" },
        "litters": { "type": "integer" },
        "status":  { "type": "keyword" },
        "story":   { "type": "text", "copy_to": "semantic_field" },
        "tags":    { "type": "keyword" },
        "semantic_field": { "type": "semantic_text" }
      }
    }
  }'

# STEP 3 — Bulk-load the 9 dogs
curl -X POST "$ES_URL/_bulk" \
  -H "Authorization: ApiKey $ES_API_KEY" \
  -H "Content-Type: application/x-ndjson" \
  --data-binary "@dogs.ndjson"

# STEP 4 — Verify
curl -X GET "$ES_URL/ghost-atlas/_count" \
  -H "Authorization: ApiKey $ES_API_KEY"

# Expected output: {"count":9,...}
