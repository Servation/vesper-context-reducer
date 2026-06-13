# 🦇 Vesper

> **Context-Engineered Local Knowledge Base (PKM & Productivity)**

Vesper is a precise, offline-first "Intent Isolator" designed to solve LLM context drowning. 

Instead of dumping massive, noisy Markdown files (like your entire Obsidian vault) into ChatGPT or Claude and wasting tokens on irrelevant filler, Vesper mathematically scans your local folders, extracts only the most topically dense paragraphs, and compiles them into highly optimized **Context Packets** formatted for instant LLM ingestion.

---

## 🚀 Why Vesper?

When you use Retrieval-Augmented Generation (RAG) or feed long notes into an LLM, the model's reasoning degrades due to noise (YAML frontmatter, unrelated side-tangents, huge code blocks). 

**Vesper acts as a scalpel:**
- 🧮 **Pure Mathematics (No AI Needed):** Uses Scikit-Learn's TF-IDF to find the most relevant paragraphs. No embeddings, no cloud databases, 100% private.
- 📦 **XML Structuring:** Automatically formats extracted blocks into `<context_packet>` XML tags, which modern LLMs are explicitly trained to parse perfectly.
- 💸 **Token Economy:** Displays an "Economy Metric" (Relevance ÷ Word Count) so you know exactly how dense your payload is before spending a single API token.

---

## 🛠️ Features

- **Streamlit Dashboard:** A beautiful local web UI to browse your directories and instantly generate Context Packets.
- **Optional LLM Generation:** Plug in an OpenAI API key or point it to a local model via **Ollama** to synthesize your Context Packets directly inside the app.
- **Native MCP Server:** Run Vesper as a **Model Context Protocol (MCP)** server! Connect it directly to Claude Desktop or Antigravity, giving your autonomous AI agents native search access to your Markdown vaults without hallucination.

---

## 💻 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/vesper.git
   cd vesper
   ```

2. Create a virtual environment (Recommended):
   ```bash
   python -m venv venv
   # On Windows
   .\venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🏃‍♂️ Usage

### 1. The Streamlit Dashboard
To run the local web dashboard:
```bash
streamlit run app.py
```
- Click the **📁 Browse** button to select your Markdown folder (e.g., your Obsidian vault).
- Enter a search query (e.g., *"Market metrics"*).
- Adjust the slider for how many blocks you want to extract.
- Copy the generated `<context_packet>` payload into your favorite LLM!

### 2. Using the MCP Server
To allow AI agents (like Claude Desktop) to use Vesper natively to search your notes, add Vesper to your MCP configuration JSON file:
```json
{
  "mcpServers": {
    "vesper": {
      "command": "python",
      "args": ["/absolute/path/to/vesper/mcp_server.py"]
    }
  }
}
```

---

## 🧪 Testing

Vesper includes a robust test suite covering edge cases, chunking algorithms, and vocabulary misses.
To run the tests:
```bash
pytest test_vesper.py -v
```

---

## 🛡️ Privacy First
Vesper's core extraction engine is 100% offline. No notes are ever sent to the cloud unless you explicitly enable the Optional LLM feature and provide a remote API key.
