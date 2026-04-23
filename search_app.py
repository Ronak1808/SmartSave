from src.main import search_files

def start_search():
    print("===========================================")
    print(" 🤖 ContextFS Semantic Search - Phase 3")
    print("===========================================")
    print("Type your semantic query below.")
    print("Type 'exit' or 'quit' to close.\n")
    
    while True:
        try:
            query = input("🔍 Search >> ")
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
            
            if query.strip():
                search_files(query)
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

if __name__ == "__main__":
    start_search()
