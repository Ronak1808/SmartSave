import os
from src.extractor import get_file_content
from src.embedder import embed_and_store, get_or_create_collection

def index_file(filepath: str):
    """Extracts and embeds a single file."""
    print(f"Processing: {filepath}")
    text = get_file_content(filepath)
    embed_and_store(filepath, text)

def search_files(query: str, n_results: int = 3):
    """Searches the vector database for files matching the semantic query."""
    collection = get_or_create_collection()
    
    # Check if the DB is empty
    if collection.count() == 0:
        print("The database is empty! Add some files first.")
        return
        
    print(f"\n🔍 Searching for: '{query}'...")
    
    # Query ChromaDB (it automatically generates the vector for your search term!)
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    
    print("\n--- Top Results ---")
    if not results['documents'] or not results['documents'][0]:
        print("No distinct matches found.")
        return
        
    match_found = False
    results_to_return = []
    
    for i in range(len(results['documents'][0])):
        # In Vector Mathematics, 'distance' represents how far apart two concepts are.
        # A distance of 0 is an exact match. Anything > 1.2 is usually totally unrelated.
        distance = results['distances'][0][i]
        if distance > 1.2:
            continue
            
        match_found = True
        source = results['metadatas'][0][i]['source']
        context_snippet = results['documents'][0][i]
        
        # Add to return payload for the GUI
        results_to_return.append({
            "source": source, 
            "snippet": context_snippet, 
            "distance": distance
        })
        
        # Still print for CLI backwards compatibility
        print(f"\n[{i+1}] 📄 File: {source} (Vector Distance: {distance:.2f})")
        print(f"    Snippet: \"{context_snippet}...\"")
        
    if not match_found:
        print("\nNo highly relevant files found for that search. Try phrasing it differently!")

    return results_to_return

if __name__ == "__main__":
    # We will use this to test our code!
    pass
