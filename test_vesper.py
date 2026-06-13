import pytest
from pathlib import Path
from vesper_engine import clean_markdown, process_directory, generate_context_packet

def test_clean_markdown():
    markdown = """---
title: Test Frontmatter
---
# Header
This is a test paragraph with a [link](http://example.com) and an image ![img](http://example.com/img.png).

```python
print("code block")
```
"""
    cleaned = clean_markdown(markdown)
    assert "title: Test" not in cleaned
    assert "print(\"code block\")" not in cleaned
    assert "![img]" not in cleaned
    assert "link" in cleaned
    assert "(http://example.com)" not in cleaned
    # Check that the rest of the text survived correctly
    assert "This is a test paragraph with a link and an image ." in cleaned

def test_process_directory_empty(tmp_path):
    # Empty temp directory
    blocks, meta = process_directory(str(tmp_path))
    assert blocks == []
    assert meta == []

def test_process_directory_with_files(tmp_path):
    # Create valid md file
    f1 = tmp_path / "test1.md"
    f1.write_text("This is a valid paragraph with exactly seven words.\n\nThis is short.", encoding='utf-8')
    
    # Create non-md file
    f2 = tmp_path / "test2.txt"
    f2.write_text("This is a text file that should be ignored entirely.", encoding='utf-8')
    
    # Create empty md file
    f3 = tmp_path / "test3.md"
    f3.write_text("", encoding='utf-8')
    
    blocks, meta = process_directory(str(tmp_path))
    # Should only extract the first paragraph of test1.md (>= 5 words)
    assert len(blocks) == 1
    assert "This is a valid paragraph with exactly seven words." in blocks[0]
    assert meta[0]['file'] == "test1.md"

def test_generate_context_packet(tmp_path):
    f1 = tmp_path / "doc.md"
    # Both paragraphs have >= 5 words.
    f1.write_text("The unique keyword is serendipity.\n\nAnother paragraph with different normal words.", encoding='utf-8')
    
    # Happy path: Match 'serendipity'
    xml, meta, err = generate_context_packet(str(tmp_path), "serendipity", top_k=5)
    assert err is None
    assert "<context_packet>" in xml
    assert "serendipity" in xml
    # Only one paragraph contains the word, the other gets a score of 0 and is skipped
    assert len(meta) == 1  
    
def test_generate_context_packet_no_matches(tmp_path):
    f1 = tmp_path / "doc.md"
    f1.write_text("Standard paragraph with normal words that are long enough.\n\nAnother valid paragraph here that works.", encoding='utf-8')
    
    # Query a word that doesn't exist
    xml, meta, err = generate_context_packet(str(tmp_path), "xylophone", top_k=5)
    assert xml == ""
    assert err == "No relevant context found for your query."

def test_generate_context_packet_top_k_bounds(tmp_path):
    f1 = tmp_path / "doc.md"
    f1.write_text("Market metrics one is a valid block.\n\nMarket metrics two is also a valid block.\n\nMarket metrics three is yet another valid block.", encoding='utf-8')
    
    # Request 10 blocks, but only 3 exist.
    xml, meta, err = generate_context_packet(str(tmp_path), "Market metrics", top_k=10)
    assert err is None
    # Should safely return all 3 blocks without crashing
    assert len(meta) == 3

def test_generate_context_packet_invalid_directory():
    xml, meta, err = generate_context_packet("/path/does/not/exist/ever", "query", top_k=5)
    assert err == "Directory not found, empty, or contains no valid markdown blocks."

def test_real_world_vault():
    """
    Tests the engine against actual, real-world README.md files 
    (React, FastAPI, Flask) downloaded to the test_vault directory.
    """
    vault_path = Path("d:/vesper-text/test_vault")
    
    # Ensure the vault exists and has our test files
    if not vault_path.exists():
        pytest.skip("test_vault directory not found. Please run the download script first.")
        
    # Search for something specific to React
    xml, meta, err = generate_context_packet(str(vault_path), "user interfaces", top_k=3)
    
    assert err is None, f"Expected no error, got: {err}"
    assert len(meta) > 0, "Failed to extract any context blocks"
    
    # Verify that the extracted text doesn't contain markdown images
    # since these READMEs are full of badges and logos
    assert "![img]" not in xml
    assert "![" not in xml
    
    # Ensure it successfully found the React readme
    found_react = any('react_readme.md' in m['file'] for m in meta)
    assert found_react, "Failed to identify the React README when searching for 'user interfaces'."
