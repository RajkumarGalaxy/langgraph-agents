# LangGraph Agents built from scratch

A hands-on, notebook-first playground for learning to build LLM agents with
[LangChain](https://python.langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/)
— starting from the absolute basics (talking to an LLM) and building up to tool-using agents.

If you are brand new, just work through the notebooks in order. Everything you need is below.

---

## 1. Prerequisites

- **Python 3.12** (the notebooks were built and tested on 3.12.x)
- An editor that can run Jupyter notebooks — **Cursor** or **VS Code** with the
  **Python** and **Jupyter** extensions, or plain `jupyter notebook`.
- API keys from the providers you want to try (see [section 4](#4-api-keys-keysyml)).
  Everything can be run with **free** keys (Gemini free tier, OpenRouter `:free` models, Tavily free tier).

---

## 2. Setup

```powershell
# 1. Create and activate a virtual environment (Windows / PowerShell)
python -m venv venv-lg
.\venv-lg\Scripts\Activate.ps1

# 2. Install the dependencies
pip install -r requirements.txt
```

> On macOS/Linux use `source venv-lg/bin/activate` instead of the `Activate.ps1` line.

The environment folder (`venv*`), the local `langchain-academy` clone, and your `keys*` file are all
**git-ignored** — they will never be committed.

---

## 3. Selecting the notebook kernel

After installing, point your notebook at the `venv-lg` interpreter:

1. Open any `.ipynb` file.
2. Click **Select Kernel** (top-right).
3. Choose the Python interpreter at `venv-lg/Scripts/python.exe`
   (it may be listed as **Python (venv-lg)**).

If the kernel list is empty, reload the editor window and make sure the **Jupyter** extension is enabled.

---

## 4. API keys (`keys.yml`)

The notebooks read all secrets from a single `keys.yml` file in the repo root. This file is
**git-ignored** (via the `keys*` pattern), so your keys stay local and are never pushed.

### Create `keys.yml`

Create a file named `keys.yml` in the project root with this structure (replace the
placeholders with your real keys):

```yaml
GOOGLE_API_KEY: "your-google-aistudio-key"
OPENROUTER_API_KEY: "your-openrouter-key"
OPENAI_API_KEY: "your-openai-key"
TAVILY_API_KEY: "your-tavily-key"
```

The notebooks load it like this and then export the values as environment variables:

```python
import yaml, os
with open("keys.yml", "r") as f:
    api_keys = yaml.safe_load(f)
os.environ["GOOGLE_API_KEY"] = api_keys["GOOGLE_API_KEY"]
```

### Where to get each key

| Key | Provider | Get it at | Notes |
| --- | --- | --- | --- |
| `GOOGLE_API_KEY` | Google AI Studio (Gemini) | https://aistudio.google.com/api-keys | Generous free tier |
| `OPENROUTER_API_KEY` | OpenRouter | https://openrouter.ai/workspaces/default/keys | Browse **free** models: https://openrouter.ai/models?output_modalities=text&variant=free |
| `OPENAI_API_KEY` | OpenAI Platform | https://platform.openai.com/account/api-keys | Paid / requires billing |
| `TAVILY_API_KEY` | Tavily (web search) | https://app.tavily.com/home | Free tier available |

> You only need the keys for the providers you actually run. For example, you can work through
> everything using just the Gemini and Tavily free keys and skip OpenAI.
>
> **DuckDuckGo** (`ddgs`) and **Wikipedia** search in `001` need **no API key at all** — so you can
> try tool calling even without a Tavily key.

---

## 5. Local LLM set up

Install Ollama to run LLMs locally that are unlimitted and free. 
Visit https://ollama.com/download for more details.
To install Ollama in Windows machine, open powershell and run the command
```bash
irm https://ollama.com/install.ps1 | iex
```

Download a free LLM that fits your system OS, RAM, and GPU capacity. For example to download Qwen 3.5 model with 4B parameters,
```bash
ollama pull qwen3.5:4b
```

## 6. Notebook walkthrough

Work through these in order.

### `000_llm_providers.ipynb` — Talking to LLMs

Your first contact with each provider. For every provider it shows the three-step pattern:
**import the chat class → set the API key → initialise the model and ping it.**

- **Google Gemini** — `ChatGoogleGenerativeAI` (`gemini-3.5-flash-lite`), inspect `.profile`, and invoke a prompt.
- **OpenRouter** — `ChatOpenRouter` against several free models (Flint, Baidu ERNIE, NVIDIA Nemotron),
  showing how one interface reaches many open models.
- **OpenAI GPT** — `ChatOpenAI` (`gpt-6-luna`).
- **Ollama** - `ChatOllama` that spins up local LLMs such as Qwen (`qwen3.5:4b`) and Google Gemma (`gemma3:1b`)

Each model answers the same sample question so you can compare responses side by side.

### `001_search_tools.ipynb` — Giving LLMs search tools

Introduces **tool calling** — letting a model fetch live/factual information instead of relying only
on its training data. It walks through **three** search tools, each used first on its own and then
wired into an LLM:

- **Tavily** (`langchain-tavily`) — the ready-made `TavilySearch` tool. Requires `TAVILY_API_KEY`.
- **DuckDuckGo** (`ddgs`) — wrapped in a custom `@tool` function. **No API key needed.**
- **Wikipedia** (`wikipedia`) — wrapped in a custom `@tool` that also handles disambiguation pages. **No API key needed.**

For each tool you see the same progression:

1. **Standalone** — call the tool directly and read the raw results.
2. **+ Gemini**, **+ OpenAI** and **+ Qwen** — `model.bind_tools([...])` so the LLM decides *when* to call the
   tool, followed by a manual **Human → AI → Tool** message loop that feeds the tool's output back to
   the model for a final answer.

That hand-written message loop is deliberate: it exposes the plumbing that a **ReAct agent** (covered
in later notebooks) automates — making this the conceptual bridge to LangGraph.

### `002_react_agent.ipynb` — Your first ReAct agent

Replaces the hand-written message loop from `001` with a ready-made agent from `langchain.agents.create_agent`.

**0. Python decorators (warm-up)**
- Builds a decorator in pure Python (`functools.wraps`) to show how a wrapper keeps a function's
  `__name__`, `__doc__` and `__annotations__`.
- Shows that LangChain's `@tool` relies on exactly those three things: the **name** identifies the tool,
  the **docstring** tells the LLM what it does, and the **annotations** define its arguments
  (`tool.args_schema.model_json_schema()`). A decorated function is no longer directly callable;
  use `.func(...)` for the original.

**1. Setup**
- Loads keys from `keys.yml` (`GOOGLE_API_KEY`, `TAVILY_API_KEY`) and initialises two LLMs:
  Gemini (`ChatGoogleGenerativeAI`) and a local Qwen (`ChatOllama`, see [section 5](#5-local-llm-set-up)).
- Gemini returns `content` as a *list of dicts* while Qwen returns a *string*, so a small
  `parse_llm_output` helper normalises both for display.
- Defines the toolbox: Tavily (`TavilySearch(max_results=5)`), custom `DuckDuckGoSearch` and
  `WikipediaSearch` tools, and four arithmetic tools (`add`, `subtract`, `multiply`, `divide`).



**2. The agent**
- `create_agent(model=llm_gemini, tools=[...], system_prompt=...)` builds a ReAct agent: the LLM reasons,
  decides whether to call a tool, reads the result, and repeats until it can answer.
- **Web search query** — asking for remarkable 2026 storms makes the agent call `tavily_search`, then
  summarise the results.
- **Arithmetic query** — "add 12345 and 67890, subtract 54321, multiply by 2" makes the agent chain three
  tool calls (`add` → `subtract` → `multiply`, giving 80235 → 25914 → 51828) before answering.
- Each run returns `{"messages": [...]}`: a Human message, AI messages (tool calls) and Tool messages
  (results), ending with the AI's final answer. The notebook loops over these to inspect the reasoning
  trace and uses `parse_llm_output(result["messages"][-1])` to display the final answer.

---

## 7. Repo layout

```
lg/
├── 000_llm_providers.ipynb   # Lesson 0: connect to Gemini, OpenRouter, OpenAI, Ollama
├── 001_search_tools.ipynb    # Lesson 1: Tavily/DuckDuckGo/Wikipedia search + tool calling
├── 002_react_agent.ipynb     # Lesson 2: @tool decorator + first ReAct agent (create_agent)
├── requirements.txt          # Pinned dependencies
├── keys.yml                  # Your API keys (git-ignored — you create this)
├── .gitignore                # Ignores venv*, langchain*, keys*
└── venv-lg/                  # Your virtual environment (git-ignored)
```

Happy building! 🚀
