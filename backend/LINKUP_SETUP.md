# Linkup Search Integration

This document explains how to set up and use Linkup search tools with the Agno agent.

## What is Linkup?

Linkup connects AI applications to the internet, providing grounding data to enrich AI output and increase precision, accuracy, and factuality. It's recognized for its state-of-the-art factuality.

## Installation

1. Install the Linkup SDK:

```bash
pip install linkup-sdk
```

Or add to your requirements.txt:

```
linkup-sdk>=0.1.0
```

## Configuration

1. Get your Linkup API key from: https://www.linkup.so/

2. Add it to your `.env` file:

```bash
LINKUP_API_KEY=your_api_key_here
```

3. Restart the backend server

## Usage

Once configured, the Agno agent will automatically have access to web search capabilities through Linkup.

### Example Prompts

- "What are the latest developments in AI?"
- "Search for recent news about climate change"
- "What's the current stock price of Tesla?"
- "Find information about the latest iPhone release"

The agent will automatically determine when to use the search tool based on the query.

## Tool Details

The Linkup integration provides a `search_web` tool with the following features:

- **Function**: `search_web(query: str, depth: str = "standard")`
- **Parameters**:
  - `query`: The search query to look up
  - `depth`: "standard" (quick) or "deep" (comprehensive research)
- **Returns**: Sourced answers with citations

## How It Works

1. The agent receives a user prompt
2. Agno determines if web search is needed
3. The `search_web` tool is invoked with the query
4. Linkup searches the internet and returns results
5. The agent uses the search results to provide an accurate, sourced response

## Logging

The backend will log when Linkup is initialized and when searches are performed:

```
INFO: Linkup client initialized
INFO: Linkup search tool enabled
INFO: Searching Linkup for: latest AI developments
INFO: Linkup search completed for query: latest AI developments
```

## Troubleshooting

### Linkup tool not working

Check the backend logs for:
- `LINKUP_API_KEY not set` - Add your API key to the `.env` file
- `Linkup client initialized` - Confirms successful setup
- Search error messages - Check API key validity and network connectivity

### Agent not using search

The model autonomously decides when to use tools. To encourage search usage:
- Ask questions requiring current information
- Request recent news or developments
- Ask about facts that may have changed recently
