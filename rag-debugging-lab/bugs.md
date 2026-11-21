# RAG Debugging Lab: Run and Fix the Intentional Bugs

This lab intentionally introduces defects at the document-ingestion and
question-answering stages. The `[Stage]` console messages show what happened;
use the hints below to investigate one stage at a time with Copilot or a
debugger.

## Pipeline map

**Ingestion:** documents -> chunks -> embeddings -> ChromaDB  
**Question answering:** question embedding -> retrieval -> context -> prompt ->
LLM answer

The stages run in order. Fix the first failure before expecting later stages to
run. Debug output is enabled by default; set `DEBUG_MODE=True` in `.env` to
keep it enabled.

## Run the lab

From the `rag-debugging-lab` directory:

```powershell
python main.py setup
```

This runs the ingestion stages. Continue with the first failure shown, make a
single fix, and rerun setup. Once setup completes, try:

```powershell
python -m app.debug --stage docs
python -m app.debug --stage chunks
python -m app.debug --stage retrieval --query "How many annual leaves do employees receive?"
python -m app.debug --stage context --query "How many annual leaves do employees receive?"
python -m app.debug --stage prompt --query "How many annual leaves do employees receive?"
python main.py demo
```

The `retrieval`, `context`, `prompt`, and `demo` checks need an initialized
vector store. The LLM stage additionally requires a valid `GEMINI_API_KEY` in
`.env` and network access. Do not display or paste the key into a prompt.

> **Data note:** `python main.py setup` resets the lab's ChromaDB collection
> before repopulating it. Run it only against this lab's local `chroma_db`
> directory.

## Intentional bug checklist

Work from top to bottom. The fix column is an instructor key; hide it during
the exercise if participants should diagnose the issue themselves. There are
**12 intentional defects** listed below. Line numbers refer to the current
files and will shift after edits.

| # | Stage | File and line | Console evidence / symptom | Diagnosis and fix |
|---:|---|---|---|---|
| 1 | Document loading | `app/documents.py:21` | A Markdown-looking file is reported as skipped. | The extension check is case-sensitive. Normalize the extension before comparing with `.md`. |
| 2 | Chunking: stride | `app/chunking.py:22` | The actual step is larger than expected; chunks do not overlap. | Use `chunk_size - chunk_overlap` for the next chunk's start offset. |
| 3 | Chunking: IDs | `app/chunking.py:48` | The summary reports duplicate chunk IDs. | Increment `chunk_index` for every chunk. |
| 4 | Document embeddings | `app/embeddings.py:47` | The embedding log says `tuple`; ChromaDB may reject the values. | Convert each NumPy embedding to a Python list with `emb.tolist()`. |
| 5 | Query embedding (small) | `app/embeddings.py:80` | A query longer than 100 characters is reported as only 100 characters embedded. | Embed the full query rather than slicing it. |
| 6 | Vector store | `app/vector_store.py:48-61` | Preflight reports duplicate IDs and/or tuple embeddings. | This is an upstream checkpoint, not a separate injected bug; fix chunk IDs and embedding types first. |
| 7 | Retrieval (small) | `app/retrieval.py:27,35` | The requested `top_k` is larger than the number queried. | Pass `top_k` unchanged as `n_results`. |
| 8 | Retrieval | `app/retrieval.py:57` | Retrieval raises `NameError` for `DIST`. | Use `dist` and compute similarity as `1.0 - dist`. |
| 9 | Context construction (small) | `app/context.py:30` | The log says fewer blocks are joined than were received. | Join all retrieved blocks, not only `blocks[:2]`. |
| 10 | Context construction | `app/context.py:30` | The separator check reports `False`; blocks run together. | Join blocks with `"\n\n"`. |
| 11 | Empty retrieval | `app/rag.py:54` | A warning says the pipeline continues with zero retrieved chunks. | Stop with a clear error before building context or calling the LLM. |
| 12 | Prompt construction | `app/prompt.py:25-26` | Prompt diagnostics say context was not included. | Add a `CONTEXT` section containing the supplied context to the prompt template. |
| 13 | LLM response | `app/llm.py:36` | The model returns a long response, but the pipeline returns one character. | Return the complete `answer`, not `answer[:1]`. |

The vector-store row is a checkpoint, not a defect. Therefore the table has
**12 defects and one diagnostic checkpoint**.

## Suggested Copilot debugging prompt

Share the relevant console output and only the code for the failing stage:

> “Here is the observed output and the relevant function. Explain what the
> output proves, identify the likely defect, and suggest one minimal fix. Don't
> change other stages. How can I verify the fix?”

After applying a fix, rerun that stage and compare the new output. Avoid fixing
several stages at once: later symptoms can be caused by earlier defects.

## Finish and verify

After the fixes, run:

```powershell
pytest tests/ -v
python main.py setup
python main.py demo
```

Check that document IDs are unique, embeddings are lists, similarity scores
match the distance calculation, context blocks are separated, context appears
in the prompt, empty retrieval is handled, and the complete answer is returned.
