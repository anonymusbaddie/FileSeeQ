import clip
import torch
import numpy as np
import os
import re
from PIL import Image
from processor import DocumentProcessor
import nltk
from nltk.corpus import stopwords
import pickle

# Download stopwords if not already present
try:
    stopwords.words('english')
except LookupError:
    nltk.download('stopwords')

class MultimodalSearchEngine:
    def __init__(self):
        print("Loading CLIP model...")
        self.device = "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        self.processor = DocumentProcessor()
        self.indexed_items = []
        self.stop_words = set(stopwords.words('english'))
        self.embeddings_dir = "saved_embeddings"
        os.makedirs(self.embeddings_dir, exist_ok=True)
        self.load_embeddings_from_last_session()

    def load_embeddings_from_last_session(self):
        saved_folders = self.get_saved_folders()
        if saved_folders:
            last_indexed_folder = saved_folders[-1]
            self.load_embeddings_from_folder(last_indexed_folder)
        else:
            print("No saved embeddings found, starting fresh.")

    def get_saved_folders(self):
        folders = []
        for file in os.listdir(self.embeddings_dir):
            if file.endswith(".pkl"):
                folders.append(os.path.join(self.embeddings_dir, file))
        return folders

    def load_embeddings_from_folder(self, folder_file_path):
        try:
            with open(folder_file_path, 'rb') as f:
                self.indexed_items = pickle.load(f)
            print(f"Loaded {len(self.indexed_items)} embeddings from {folder_file_path}")
        except (pickle.UnpicklingError, EOFError, FileNotFoundError) as e:
            print(f"Error loading embeddings file: {e}")
            self.indexed_items = []

    def save_embeddings(self, folder_path):
        folder_name = os.path.basename(folder_path)
        safe_folder_name = re.sub(r'[\\/:*?"<>|]', '', folder_name)
        embeddings_file = os.path.join(self.embeddings_dir, f"{safe_folder_name}.pkl")
        with open(embeddings_file, 'wb') as f:
            pickle.dump(self.indexed_items, f)
        print(f"Saved {len(self.indexed_items)} embeddings to {embeddings_file}")


    def create_text_embedding(self, text):
        if not text or not text.strip():
            return np.zeros(512)
        
        # Simple stop word and punctuation removal
        text = ' '.join([word for word in text.lower().split() if word not in self.stop_words])
        text = re.sub(r'[^\w\s]', '', text)

        try:
            tokens = clip.tokenize([text]).to(self.device)
            with torch.no_grad():
                features = self.model.encode_text(tokens)
                features /= features.norm(dim=-1, keepdim=True)
            return features.cpu().numpy()[0]
        except Exception as e:
            print(f"Text embedding error: {e}")
            return np.zeros(512)

    def create_image_embedding(self, image_path):
        try:
            img = Image.open(image_path).convert("RGB")
            input_image = self.preprocess(img).unsqueeze(0).to(self.device)
            with torch.no_grad():
                features = self.model.encode_image(input_image)
                features /= features.norm(dim=-1, keepdim=True)
            return features.cpu().numpy()[0]
        except Exception as e:
            print(f"Image embedding error: {e}")
            return np.zeros(512)
    
    def chunk_text(self, text, max_len=1000):
        # Improved chunking by trying to respect sentence boundaries
        chunks = []
        sentences = text.split('. ')
        current_chunk = ""
        for sentence in sentences:
            if len(current_chunk) + len(sentence) + 1 > max_len:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + '.'
            else:
                if current_chunk:
                    current_chunk += " "
                current_chunk += sentence + '.'
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        return chunks

    def index_folder(self, folder_path, progress_callback=None):
        all_files = []
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                ext = os.path.splitext(filename)[1].lower()
                if ext in self.processor.supported_extensions:
                    all_files.append(os.path.join(root, filename))

        total_files = len(all_files)
        self.indexed_items = []
        for i, file_path in enumerate(all_files):
            ext = os.path.splitext(file_path)[1].lower()
            try:
                if ext in [".jpg", ".jpeg", ".png", ".bmp"]:
                    emb = self.create_image_embedding(file_path)
                    if not np.all(emb == 0):
                        self.indexed_items.append({
                            "path": file_path,
                            "type": "image",
                            "embedding": emb,
                            "content": ""
                        })
                else:
                    text = self.processor.process_file(file_path)
                    if not text:
                        text = os.path.basename(file_path)
                    
                    chunks = self.chunk_text(text)
                    for chunk in chunks:
                        emb = self.create_text_embedding(chunk)
                        if not np.all(emb == 0):
                            self.indexed_items.append({
                                "path": file_path,
                                "type": "document",
                                "embedding": emb,
                                "content": chunk
                            })
            except Exception as e:
                print(f"Indexing error for {file_path}: {e}")
            
            if progress_callback:
                progress_callback(i + 1, total_files)
        
        # Save embeddings after indexing is complete
        self.save_embeddings(folder_path)

    def cosine_similarity(self, v1, v2):
        if np.linalg.norm(v1) == 0 or np.linalg.norm(v2) == 0:
            return 0.0
        return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

    def search(self, query, top_k=10):
        if not self.indexed_items:
            return []

        q_emb = self.create_text_embedding(query)
        file_scores = {}

        for item in self.indexed_items:
            sim = self.cosine_similarity(q_emb, item["embedding"])
            path = item["path"]
            if path not in file_scores:
                file_scores[path] = {"max_sim": sim, "sum_sim": sim, "count": 1, "type": item["type"], "filename": os.path.basename(path)}
            else:
                file_scores[path]["max_sim"] = max(file_scores[path]["max_sim"], sim)
                file_scores[path]["sum_sim"] += sim
                file_scores[path]["count"] += 1

        for path in file_scores:
            score = 0.8 * file_scores[path]["max_sim"] + 0.2 * (file_scores[path]["sum_sim"] / file_scores[path]["count"])
            file_scores[path]["blended_score"] = score

        sorted_files = sorted(file_scores.items(), key=lambda item: item[1]["blended_score"], reverse=True)

        results = []
        for path, data in sorted_files[:top_k]:
            results.append({
                "path": path,
                "type": data["type"],
                "similarity": data["blended_score"] * 100,
                "filename": data["filename"]
            })
        
        return results

    def find_duplicates(self, threshold=0.99):
        duplicates = {}
        processed_paths = set()
        
        # Group files by a combination of file name and size for an initial check
        file_groups = {}
        for item in self.indexed_items:
            # Check for non-zero embeddings before proceeding
            if np.all(item["embedding"] == 0):
                continue
            
            # Use name and size as a key
            try:
                file_key = (os.path.basename(item["path"]), os.path.getsize(item["path"]))
            except FileNotFoundError:
                print(f"File not found, skipping: {item['path']}")
                continue
            
            if file_key not in file_groups:
                file_groups[file_key] = []
            file_groups[file_key].append(item)

        # Now, iterate through the groups to find duplicates
        for key, group in file_groups.items():
            if len(group) > 1:
                # Use the first item as the canonical item for comparison
                canonical_item = group[0]
                
                # Compare all other items in the group to the canonical item
                duplicate_group = [canonical_item]
                for i in range(1, len(group)):
                    other_item = group[i]
                    if self.cosine_similarity(canonical_item["embedding"], other_item["embedding"]) > threshold:
                        duplicate_group.append(other_item)
                
                # If we found duplicates within the group, add them to the main duplicates dictionary
                if len(duplicate_group) > 1:
                    duplicates[canonical_item["path"]] = duplicate_group

        return list(duplicates.values())

    def search_by_keywords(self, query):
        if not self.indexed_items:
            return []
        
        results = []
        lower_query = query.lower().strip()
        
        # First, check for an exact file name match (case-insensitive)
        for item in self.indexed_items:
            if lower_query == os.path.basename(item["path"]).lower():
                results.append(item)
                
        # If no exact match is found, perform a keyword search on content/names
        if not results:
            for item in self.indexed_items:
                if item["type"] == "document":
                    if lower_query in item["content"].lower() or lower_query in os.path.basename(item["path"]).lower():
                        results.append(item)
                elif item["type"] == "image":
                    if lower_query in os.path.basename(item["path"]).lower():
                        results.append(item)
                    
        # Filter for unique file paths
        unique_results = []
        seen_paths = set()
        for item in results:
            if item["path"] not in seen_paths:
                unique_results.append(item)
                seen_paths.add(item["path"])
                
        return unique_results
