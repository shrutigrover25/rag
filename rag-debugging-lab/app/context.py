from app.config import DEBUG_MODE


def build_context(retrieved_chunks: list) -> str:
    """
    Constructs a structured context string from retrieved chunks.
    
    Args:
        retrieved_chunks (list of dict): Retrieved chunks with metadata and text.
        
    Returns:
        str: Formatted context blocks.
    """
    if not retrieved_chunks:
        return ""
        
    blocks = []
    for chunk in retrieved_chunks:
        doc_name = chunk["metadata"].get("document", "Unknown")
        text = chunk["text"].strip()
        blocks.append(f"[Document: {doc_name}]\n{text}")
    
    if DEBUG_MODE:
        print(
            f"[Context] Received {len(blocks)} retrieved blocks; "
            f"joining {len(blocks[:2])}."
        )

    # BUG #3: Missing separator - should join with \n\n
    context = "".join(blocks[:2])  # Intentional bugs: drops extra blocks and separators.
    if DEBUG_MODE:
        separator_present = "\n\n" in context
        print(
            f"[Context] Built {len(context)} characters; "
            f"block separator present: {separator_present}."
        )
    return context

def inspect_context(context: str):
    """
    Prints the constructed context block in a clean, inspectable format.
    """
    print("\n===== RETRIEVED CONTEXT =====")
    if not context.strip():
        print("[No context retrieved]")
    else:
        print(context)
    print("==============================\n")
