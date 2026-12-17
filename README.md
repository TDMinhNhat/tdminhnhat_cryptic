
# Part 2: Build AI Assistant & Programmatically Load Vector Store

## 2.1 Chunking strategy
Static chunking: 800 tokens per chunk, 400 tokens overlap.
- Support articles are short, so 800 tokens usually holds a complete how-to section.
- The large overlap keeps consecutive steps together instead of splitting them.
- Each file starts with an `Article URL:` line, so the first chunk carries the source link for citations.

## 2.2 Quick sanity check (Screenshot)
