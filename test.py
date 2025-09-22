try:
    import torch
    print("torch imported successfully:", torch.__version__)
except ImportError:
    print("Error: torch not installed")

try:
    import clip
    print("clip imported successfully")
except ImportError:
    print("Error: clip not installed")

try:
    import fitz
    print("pymupdf (fitz) imported successfully")
except ImportError:
    print("Error: pymupdf not installed")

try:
    import docx
    print("python-docx imported successfully")
except ImportError:
    print("Error: python-docx not installed")

try:
    import faiss
    print("faiss imported successfully")
except ImportError:
    print("Error: faiss not installed")
except AttributeError:
    print("FAISS import issue (likely missing some methods)")
