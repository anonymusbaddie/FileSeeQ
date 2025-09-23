# FileSeeQ

**FileSeeQ** is a desktop application that combines an AI-powered multimodal search engine with a traditional file finder, allowing you to quickly locate files and images on your computer using natural language queries. It also includes a duplicate file finder to help you manage your storage.

---

## Features

- **AI Assistant Search**: Describe the file you need in plain English (e.g., "Find the marketing presentation from last quarter") and the AI will find the most relevant documents and images.
- **Global File Search**: A traditional keyword search to find files by their name or content.
- **Duplicate Finder**: Scans your indexed folders to identify and list duplicate files based on their content and metadata, giving you the option to delete them.
- **Folder Indexing**: Register specific folders on your computer for fast, efficient, and AI-driven searches. FileSeeQ creates and saves embeddings locally for a faster experience.
- **Multimodal Search**: The search engine can process both text and images, allowing it to find relevant images based on text descriptions and vice-versa.
- **Clean and Intuitive UI**: Built with customtkinter for a modern and easy-to-use interface.

---

## Prerequisites

Before running the application, make sure you have the following installed:

- Python 3.8 or higher
- pip (Python package installer)

---

## Installation

1. **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/FileSeeQ.git
    cd FileSeeQ
    ```
    > _Replace `your-username` with the actual repository owner's username_

2. **Install the required libraries:**
    ```bash
    pip install -r requirements.txt
    ```
    This will install:
    - customtkinter
    - clip
    - torch
    - numpy
    - Pillow
    - PyMuPDF (fitz)
    - python-docx

3. **Download NLTK stopwords:**
    The `ai_engine.py` script automatically downloads the necessary NLTK stopwords. If you encounter any issues, you can download them manually by running a Python interpreter and executing:
    ```python
    import nltk
    nltk.download('stopwords')
    ```

---

## Usage

1. **Run the application:**
    ```bash
    python main.py
    ```

2. **Register a Folder:**
    - Navigate to the "Register Folder" tab.
    - Click the "..." button to select a folder you want to index.
    - Click "Register Folder Metadata". The application will then scan all supported files in that folder and create embeddings for them. This may take some time depending on the number of files.

3. **Search with AI:**
    - Go to the "AI Assistant Search" tab.
    - Type your query in the textbox (e.g., "the latest project plan" or "photos from my trip to the mountains").
    - Click "Search with AI" to see the most relevant results.

4. **Find Duplicates:**
    - Switch to the "Duplicate Finder" tab.
    - Click "Find Duplicates" to scan your indexed folders for duplicate files.
    - Review the list of duplicates and use the "Delete" button to remove unwanted copies.

---

## Project Structure

- `main.py`: The main application file, containing the customtkinter GUI and all the user interaction logic.
- `ai_engine.py`: The core of the search functionality. It uses the CLIP model to create multimodal embeddings for both text and images and handles the search and duplicate finding logic.
- `processor.py`: Handles the extraction of text from different document types like `.pdf` and `.docx`.
- `saved_embeddings/`: A directory created automatically to store the serialized embeddings of your indexed folders for persistent, fast loading.

---

## Built With

- **Python** - The programming language used.
- **customtkinter** - Modern GUI library for Python.
- **CLIP** - OpenAI's powerful model for connecting text and images.
- **PyTorch** - An open-source machine learning framework used by CLIP.
- **PyMuPDF (fitz)** - For PDF text extraction.
- **python-docx** - For Word document text extraction.
- **NLTK** - Used for natural language processing tasks like stopword removal.

---
