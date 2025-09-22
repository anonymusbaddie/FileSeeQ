import clip
import torch
import numpy as np
from PIL import Image
import os
from processor import DocumentProcessor

class MultimodalSearchEngine:
    def __init__(self):
        print("Loading CLIP model...")
        self.device = "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        self.processor = DocumentProcessor()
        self.file_paths = []
        self.file_types = []
        self.embeddings = []

    def create_text_embedding(self, text):
        if not text or not text.strip():
            return np.zeros(512)
        text = text.strip()[:1000]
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

    def index_folder(self, folder_path, progress_callback=None):
        all_files = []
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                ext = os.path.splitext(filename)[1].lower()
                if ext in self.processor.supported_extensions:
                    all_files.append(os.path.join(root, filename))

        total_files = len(all_files)
        for i, file_path in enumerate(all_files):
            ext = os.path.splitext(file_path)[1].lower()
            if ext in [".jpg", ".jpeg", ".png", ".bmp"]:
                emb = self.create_image_embedding(file_path)
                self.file_types.append("image")
            else:
                text = self.processor.process_file(file_path)
                if not text:
                    text = os.path.basename(file_path)
                emb = self.create_text_embedding(text)
                self.file_types.append("document")

            self.file_paths.append(file_path)
            self.embeddings.append(emb)

            if progress_callback:
                progress_callback(i + 1, total_files)

    def cosine_similarity(self, v1, v2):
        return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

    def search(self, query, top_k=10):
        if not self.embeddings:
            return []

        q_emb = self.create_text_embedding(query)
        similarities = [(self.cosine_similarity(q_emb, emb), idx) for idx, emb in enumerate(self.embeddings)]
        similarities.sort(key=lambda x: x[0], reverse=True)

        results = []
        for sim, idx in similarities[:top_k]:
            results.append({
                "path": self.file_paths[idx],
                "type": self.file_types[idx],
                "similarity": sim * 100,
                "filename": os.path.basename(self.file_paths[idx])
            })
        return results

    def search_by_image(self, image_path, top_k=10):
        if not self.embeddings:
            return []

        q_emb = self.create_image_embedding(image_path)
        similarities = [(self.cosine_similarity(q_emb, emb), idx) for idx, emb in enumerate(self.embeddings)]
        similarities.sort(key=lambda x: x[0], reverse=True)

        results = []
        for sim, idx in similarities[:top_k]:
            results.append({
                "path": self.file_paths[idx],
                "type": self.file_types[idx],
                "similarity": sim * 100,
                "filename": os.path.basename(self.file_paths[idx])
            })
        return results
