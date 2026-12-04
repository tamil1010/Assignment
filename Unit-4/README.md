# Smart District: Multi-Agent System

A multi-agent application built with the **Gemini API**. The user asks a question in plain English
(for example, "I need a hospital in Erode"). An Orchestrator agent decides which specialist agents
to call, and returns one combined answer.

Supported districts: **Kovai, Chennai, Erode, Salem**

## Architecture

```
User
  |
  v
Orchestrator Agent (LLM)           <- understands the request, decides who to call
  |-- ask_hospital_agent --> Hospital Agent (LLM) --> search_places tool
  |-- ask_food_agent     --> Food Agent (LLM)     --> search_places tool
  |-- ask_shopping_agent --> Shopping Agent (LLM) --> search_places tool
  |
  v
Final combined answer
```

| Agent | Role |
|---|---|
| Orchestrator | Reads the user's question, delegates to one or more specialists, combines their results |
| Hospital Agent | Finds hospitals and matches the medical need to a speciality |
| Food Agent | Finds restaurants and matches taste or diet |
| Shopping Agent | Finds shopping places and matches what the user wants to buy |

Each agent is a separate LLM call with its own system prompt. The orchestrator's tools are the
specialist agents, so the LLM itself decides who to call (one, several, or none). Each specialist
has a `search_places` tool that reads from the `district_data` dictionary.

## Requirements

- Python 3.9 or newer
- A free Gemini API key
- Internet connection

## Installation (Windows PowerShell)

**1. Check Python is installed**
```powershell
python --version
```

**2. Install the Gemini library**
```powershell
pip install google-genai
```

**3. Get a Gemini API key**

Create a free key at https://aistudio.google.com/apikey

**4. Set the API key**

For the current PowerShell window only:
```powershell
$env:GEMINI_API_KEY="your_real_key_here"
```

To keep it permanently (close and reopen PowerShell afterwards):
```powershell
setx GEMINI_API_KEY "your_real_key_here"
```

Check that it is set:
```powershell
echo $env:GEMINI_API_KEY
```

**5. Go to the project folder and run**
```powershell
cd path\to\your\folder
python smart_district.py
```

(Use your own file name if it is different.)

## Usage

Type a question and press Enter. Type `exit` to quit.

Example questions:

- `I need a hospital in Erode`
- `Where can I eat idli and buy clothes in Chennai?`
- `Any good barbecue in Salem?`
- `Hospital in Mumbai` (tests an unsupported district)

Sample output:

```
You: I need a food in Kovai

>> Orchestrator Agent started

 >> Food Agent started
[Food Agent] -> using tool search_places(district='Kovai')

==================== ANSWER ====================
For food in Kovai, try Annapoorna (South Indian Food) in R.S. Puram.
================================================
```

