"""
Tests for Notebook Integrity and RAG Documents Knowledge Base
"""

import os
import glob
import json
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)
NOTEBOOKS_DIR = os.path.join(BASE_DIR, "notebooks")
RAG_DIR = os.path.join(ROOT_DIR, "rag_documents")

def test_notebooks_json_validity():
    notebooks = glob.glob(os.path.join(NOTEBOOKS_DIR, "*.ipynb"))
    assert len(notebooks) == 10, f"Expected 10 notebooks, found {len(notebooks)}"
    
    for nb in notebooks:
        with open(nb, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "cells" in data, f"Notebook {nb} missing cells"
        assert len(data["cells"]) > 0, f"Notebook {nb} has 0 cells"
        assert data.get("nbformat") == 4, f"Notebook {nb} is not nbformat 4"

def test_rag_documents_manifest_and_files():
    assert os.path.exists(RAG_DIR), "rag_documents directory missing"
    manifest_path = os.path.join(RAG_DIR, "manifest.json")
    assert os.path.exists(manifest_path), "rag_documents/manifest.json missing"
    
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    assert len(manifest) == 25, f"Expected 25 RAG documents, found {len(manifest)}"
    
    for doc in manifest:
        assert doc["filename"].startswith("PSI-"), f"Document {doc['filename']} missing PSI- prefix"
        doc_path = os.path.join(ROOT_DIR, doc["relative_path"])
        assert os.path.exists(doc_path), f"RAG document file does not exist: {doc_path}"
