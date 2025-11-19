"""
Client Application - Legal Research Tool
This script uses the MCP server to search for legal information and
then uses OpenAI to generate a structured summary.
"""

import requests
import json
import os
from typing import Dict, Any

# Configuration
MCP_SERVER_URL = "http://localhost:5000"
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "your-api-key-here")

# The legal research question
LEGAL_QUESTION = (
    "What are the key requirements for a landlord in Ontario to issue an N12 eviction "
    "notice for 'landlord's own use,' and what are the potential penalties for issuing one "
    "in bad faith?"
)


def call_mcp_tool(tool_name: str, arguments: Dict[str, Any]) -> str:
    """
    Call a tool on the MCP server.
    
    Args:
        tool_name: Name of the tool to invoke
        arguments: Dictionary of arguments to pass to the tool
    
    Returns:
        The tool's response as a string
    """
    try:
        url = f"{MCP_SERVER_URL}/tools/call"
        payload = {
            "name": tool_name,
            "arguments": arguments
        }
        
        print(f"📞 Calling MCP tool: {tool_name}")
        print(f"   Query: {arguments.get('query', 'N/A')}")
        
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        # Extract the text content from the MCP response
        if "content" in result and len(result["content"]) > 0:
            return result["content"][0]["text"]
        else:
            return "No content returned from MCP server"
    
    except requests.exceptions.RequestException as e:
        return f"Error calling MCP server: {str(e)}"


def query_openai(prompt: str, model: str = "gpt-4o-mini") -> str:
    """
    Send a prompt to OpenAI API and get a response.
    
    Args:
        prompt: The prompt to send
        model: The model to use (default: gpt-4o-mini)
    
    Returns:
        The LLM's response
    """
    try:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a legal research assistant specializing in Canadian landlord-tenant law. Provide clear, structured summaries based on the search results provided."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3  # Lower temperature for more focused, factual responses
        }
        
        print(f"\n🤖 Querying OpenAI API with model: {model}")
        
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    except requests.exceptions.RequestException as e:
        return f"Error calling OpenAI API: {str(e)}"


def create_research_prompt(question: str, search_results: str) -> str:
    """
    Create a prompt for the LLM that includes the question and search results.
    
    Args:
        question: The legal research question
        search_results: Raw search results from the MCP tool
    
    Returns:
        A formatted prompt for the LLM
    """
    prompt = f"""Based on the following search results, please provide a comprehensive and structured answer to this legal research question:

QUESTION:
{question}

SEARCH RESULTS:
{search_results}

Please structure your response as follows:
1. KEY REQUIREMENTS for issuing an N12 notice
2. PENALTIES for bad faith evictions
3. ADDITIONAL IMPORTANT INFORMATION (if any)

Provide specific details, cite relevant laws or regulations mentioned in the results, and be as precise as possible."""
    
    return prompt


def main():
    """Main execution flow of the legal research tool."""
    
    print("=" * 80)
    print("🏛️  LEGAL RESEARCH TOOL - N12 EVICTION NOTICES IN ONTARIO")
    print("=" * 80)
    print(f"\n📋 Research Question:\n{LEGAL_QUESTION}\n")
    print("-" * 80)
    
    # Step 1: Derive a precise search query from the question
    search_query = "Ontario N12 eviction notice landlord own use requirements bad faith penalties"
    print(f"\n🔍 Step 1: Searching for information...")
    print(f"   Search query: {search_query}\n")
    
    # Step 2: Call the MCP server's Google Search tool
    search_results = call_mcp_tool("google_search", {"query": search_query})
    
    print("\n✅ Search results received from MCP server")
    print("-" * 80)
    print(search_results)
    print("-" * 80)
    
    # Step 3: Create a prompt combining the question and search results
    print("\n📝 Step 2: Creating prompt for LLM...")
    llm_prompt = create_research_prompt(LEGAL_QUESTION, search_results)
    
    # Step 4: Send to OpenAI API
    print("\n⏳ Step 3: Getting structured summary from OpenAI...\n")
    structured_summary = query_openai(llm_prompt)
    
    # Step 5: Display the final result
    print("\n" + "=" * 80)
    print("📊 FINAL STRUCTURED SUMMARY")
    print("=" * 80 + "\n")
    print(structured_summary)
    print("\n" + "=" * 80)
    print("✅ Legal research complete!")
    print("=" * 80)


if __name__ == "__main__":
    # Check if API key is set
    if OPENAI_API_KEY == "your-api-key-here":
        print("⚠️  WARNING: Please set your OPENAI_API_KEY environment variable")
        print("   export OPENAI_API_KEY='your-actual-api-key'")
        print("\nContinuing with placeholder key (will fail at OpenAI step)...\n")
    
    main()