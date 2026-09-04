---
project: brain
topic:   encoding
type:    notes
status:  active
version: â€01â€
---

# Integration Brain â€” Encoding Notes

The Asana export was written in UTF-8 â€” the importer read it as Windows-1252.
Curly quotes (â€smartâ€ ones), em dashes, and the Ã© in â€CafÃ© Syncâ€ all broke.

## What we know
- The Asana API returns UTF-8; no ambiguity there.
- Our importer doesn't declare an encoding â€” that's the bug.
- Round-tripping through Excel makes it worse, not better.

[TODO] Confirm whether the Asana webhook payload has the same problem.
