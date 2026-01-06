import os
import lancedb
from openai import OpenAI
import pandas as pd

# 1. Setup Vector DB (The "FAT Table" of our OS)
db = lancedb.connect("./os_memory")
try:
    tbl = db.create_table("files", schema={"vector": vector(1536), "path": str, "content_summary": str})
except:
    tbl = db.open_table("files")

client = OpenAI()

def get_embedding(text):
    return client.embeddings.create(input=text, model="text-embedding-3-small").data[0].embedding

class VectorFS:
    def __init__(self, root_dir):
        self.root = root_dir
        self.cwd = root_dir

    def index_system(self):
        """Scans the real HDD and builds the Vector Index."""
        print("🧠 OS: Indexing Filesystem...")
        data = []
        for root, dirs, files in os.walk(self.root):
            for file in files:
                path = os.path.join(root, file)
                # In reality, read file content here. We mock it with the filename.
                summary = f"File named {file}" 
                data.append({
                    "vector": get_embedding(summary),
                    "path": path,
                    "content_summary": summary
                })
        
        if data:
            tbl.add(data)
        print("✅ Indexing Complete.")

    def semantic_cd(self, query):
        """Changes directory based on Meaning, not Name."""
        print(f"📂 User wants to go to: '{query}'")
        
        # Search for the most relevant file/folder
        query_vec = get_embedding(query)
        result = tbl.search(query_vec).limit(1).to_pandas()
        
        if not result.empty:
            target_path = result.iloc[0]["path"]
            # If it's a file, go to its parent dir
            target_dir = os.path.dirname(target_path)
            self.cwd = target_dir
            print(f"➡ Jumping to: {self.cwd}")
        else:
            print("❌ Location not found.")

    def semantic_ls(self, query=None):
        """Lists files relevant to the context."""
        if not query:
            print(os.listdir(self.cwd))
            return

        query_vec = get_embedding(query)
        results = tbl.search(query_vec).limit(5).to_pandas()
        print(f"🔎 Files related to '{query}':")
        for _, row in results.iterrows():
            print(f" - {row['path']} (Score: {row['_distance']:.4f})")

# Usage
# vfs = VectorFS("./my_documents")
# vfs.index_system()
# vfs.semantic_cd("financial documents")