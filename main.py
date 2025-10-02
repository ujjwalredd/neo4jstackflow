#!/usr/bin/env python3
"""Neo4j AI Agent - Natural language to Cypher query converter."""

import logging
import sys
import os
import webbrowser
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.text import Text
from rich import print as rprint
import typer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

console = Console()
app = typer.Typer(help="Neo4j AI Agent - Natural language to Cypher query converter")

def get_ai_agent():
    """Lazy load the AI agent to avoid side effects during import."""
    from ai_agent import get_ai_agent as _get_ai_agent
    return _get_ai_agent()

@app.command()
def interactive():
    """Start interactive CLI session."""
    ai_agent = get_ai_agent()
    
    console.print(Panel.fit(
        "[bold blue]Neo4j AI Agent[/bold blue]\n"
        "Ask questions about your Neo4j database in natural language!\n"
        "Type 'exit' or 'quit' to leave, 'help' for commands, 'clear' to clear history.",
        title="Welcome",
        border_style="blue"
    ))
    
    # Show database info
    db_info = ai_agent.get_database_info()
    if db_info["connection_status"] == "connected":
        console.print("✅ [green]Connected to Neo4j database[/green]")
        
        # Show schema summary
        schema = db_info["schema"]
        if schema["labels"]:
            console.print(f"📊 [cyan]Found {len(schema['labels'])} node labels[/cyan]")
        if schema["relationship_types"]:
            console.print(f"🔗 [cyan]Found {len(schema['relationship_types'])} relationship types[/cyan]")
    else:
        console.print("❌ [red]Failed to connect to Neo4j database[/red]")
        console.print(f"Error: {db_info.get('error', 'Unknown error')}")
        return
    
    console.print("\n" + "="*60 + "\n")
    
    while True:
        try:
            user_input = Prompt.ask("[bold green]Ask a question[/bold green]").strip()
            
            if user_input.lower() in ['exit', 'quit']:
                console.print("[yellow]Goodbye![/yellow]")
                break
            
            elif user_input.lower() == 'help':
                show_help()
                continue
            
            elif user_input.lower() == 'clear':
                ai_agent.clear_conversation_history()
                console.print("[green]Conversation history cleared![/green]")
                continue
            
            elif user_input.lower() == 'schema':
                show_schema_diagram()
                continue
            
            elif user_input.lower() == 'history':
                show_history()
                continue
            
            elif user_input.lower() == 'dbinfo':
                show_database_info()
                continue
            
            elif user_input.lower() == 'stats':
                show_conversation_statistics()
                continue
            
            elif not user_input:
                continue
            
            # Process the natural language query
            console.print("\n[cyan]Processing your question...[/cyan]")
            result = ai_agent.process_query(user_input)
            
            if result["success"]:
                # Show retry information if applicable
                if result.get("retry_count", 0) > 0:
                    console.print(f"\n[bold yellow]🔄 Query succeeded after {result['retry_count']} retry attempts[/bold yellow]")
                
                # Show all attempts if there were retries
                if result.get("all_attempts"):
                    console.print("\n[bold cyan]Attempt History:[/bold cyan]")
                    for attempt in result["all_attempts"]:
                        status = "✅" if attempt == result["all_attempts"][-1] and result["success"] else "❌"
                        console.print(f"  {status} Attempt {attempt['attempt']}: {attempt.get('query', 'N/A')[:50]}...")
                        if attempt.get("error"):
                            console.print(f"     Error: {attempt['error']}")
                
                # Show the final Cypher query
                console.print("\n[bold blue]Final Cypher Query:[/bold blue]")
                console.print(Panel(
                    result["cypher_query"],
                    title="Cypher Query",
                    border_style="blue"
                ))
                
                # Show raw Neo4j terminal output
                if result.get("raw_output"):
                    console.print("\n[bold green]Neo4j Terminal Output:[/bold green]")
                    console.print(Panel(
                        result["raw_output"],
                        title="Neo4j Output",
                        border_style="green"
                    ))
                
                # Show query execution results
                query_result = result["query_result"]
                if query_result["success"]:
                    console.print(f"\n[green]✅ Query executed successfully! Found {query_result['count']} results.[/green]")
                    
                    # Show detailed summary if available
                    if query_result.get("summary"):
                        summary = query_result["summary"]
                        console.print(f"\n[dim]Query Type: {summary.get('query_type', 'Unknown')}[/dim]")
                        console.print(f"[dim]Database: {summary.get('database', 'Unknown')}[/dim]")
                        if summary.get("result_available_after"):
                            console.print(f"[dim]Available after: {summary['result_available_after']}ms[/dim]")
                    
                    # Show results if any
                    if query_result["data"]:
                        show_query_results(query_result["data"])
                    
                    # Show AI explanation
                    console.print("\n[bold yellow]AI Explanation:[/bold yellow]")
                    console.print(Panel(
                        result["explanation"],
                        title="Result Explanation",
                        border_style="yellow"
                    ))
                else:
                    console.print(f"\n[red]❌ Query execution failed: {query_result.get('error', 'Unknown error')}[/red]")
            else:
                error_message = result.get('error', 'Unknown error')
                error_type = result.get('error_type', 'unknown')
                
                # Handle different types of errors with appropriate messaging
                if error_type == 'api_overload':
                    console.print(f"\n[yellow]⚠️ Claude API is temporarily overloaded[/yellow]")
                    console.print(f"[dim]Error: {error_message}[/dim]")
                    console.print("\n[bold yellow]What you can do:[/bold yellow]")
                    console.print("• Wait a few moments and try again")
                    console.print("• The system will automatically retry with exponential backoff")
                    console.print("• Your Neo4j database is working fine - this is just an AI service issue")
                else:
                    console.print(f"\n[red]❌ Failed to process query: {error_message}[/red]")
                    if result.get("error_analysis"):
                        console.print("\n[bold red]AI Error Analysis:[/bold red]")
                        console.print(f"  [red]Type:[/red] {result['error_analysis'].get('error_type', 'N/A')}")
                        console.print(f"  [red]Explanation:[/red] {result['error_analysis'].get('explanation', 'N/A')}")
                        console.print(f"  [red]Root Cause:[/red] {result['error_analysis'].get('root_cause', 'N/A')}")
                        if result['error_analysis'].get('suggested_fixes'):
                            console.print("  [red]Suggested Fixes:[/red]")
                            for fix in result['error_analysis']['suggested_fixes']:
                                console.print(f"    - {fix}")
                
                if result.get("raw_output"):
                    console.print("\n[bold red]Neo4j Terminal Output (Error):[/bold red]")
                    console.print(Panel(
                        result["raw_output"],
                        title="Neo4j Error Output",
                        border_style="red"
                    ))
            
            console.print("\n" + "="*60 + "\n")
            
        except EOFError:
            console.print("\n[yellow]Exiting interactive mode.[/yellow]")
            break
        except KeyboardInterrupt:
            console.print("\n[yellow]Operation cancelled.[/yellow]")
        except Exception as e:
            logger.error(f"Unexpected error in interactive mode: {e}")
            console.print(f"[red]Unexpected error: {e}[/red]")

@app.command()
def query(natural_language_query: str):
    """Process a natural language query."""
    ai_agent = get_ai_agent()
    console.print(f"[bold blue]Processing your query:[/bold blue] {natural_language_query}")
    
    # Check for schema visualization keywords
    schema_keywords = ["schema", "diagram", "visualize", "graph", "structure", "model"]
    if any(keyword in natural_language_query.lower() for keyword in schema_keywords):
        console.print("[cyan]Detected schema visualization request. Generating diagram...[/cyan]")
        show_schema_diagram()
        return
        
    result = ai_agent.process_query(natural_language_query)
    
    if result["success"]:
        console.print(f"\n[green]✅ Query successful![/green]")
        if result.get("retry_count", 0) > 0:
            console.print(f"[yellow]🔄 Succeeded after {result['retry_count']} retry attempts.[/yellow]")
        
        # Show all attempts if there were retries
        if result.get("all_attempts"):
            console.print("\n[bold cyan]Attempt History:[/bold cyan]")
            for attempt in result["all_attempts"]:
                status = "✅" if attempt == result["all_attempts"][-1] and result["success"] else "❌"
                console.print(f"  {status} Attempt {attempt['attempt']}: {attempt.get('query', 'N/A')[:50]}...")
                if attempt.get("error"):
                    console.print(f"     Error: {attempt['error']}")
        
        console.print("\n[bold blue]Cypher Query:[/bold blue]")
        console.print(Panel(result["cypher_query"], title="Generated Cypher", border_style="blue"))
        
        if result.get("raw_output"):
            console.print("\n[bold green]Neo4j Terminal Output:[/bold green]")
            console.print(Panel(result["raw_output"], title="Neo4j Output", border_style="green"))
        
        if result["query_result"]["data"]:
            show_query_results(result["query_result"]["data"])
        
        console.print("\n[bold yellow]AI Explanation:[/bold yellow]")
        console.print(Panel(result["explanation"], title="Explanation", border_style="yellow"))
        
    else:
        error_message = result.get('error', 'Unknown error')
        error_type = result.get('error_type', 'unknown')
        
        # Handle different types of errors with appropriate messaging
        if error_type == 'api_overload':
            console.print(f"\n[yellow]⚠️ Claude API is temporarily overloaded[/yellow]")
            console.print(f"[dim]Error: {error_message}[/dim]")
            console.print("\n[bold yellow]What you can do:[/bold yellow]")
            console.print("• Wait a few moments and try again")
            console.print("• The system will automatically retry with exponential backoff")
            console.print("• Your Neo4j database is working fine - this is just an AI service issue")
        else:
            console.print(f"\n[red]❌ Query failed: {error_message}[/red]")
            if result.get("all_attempts"):
                console.print("\n[bold cyan]Attempt History:[/bold cyan]")
                for attempt in result["all_attempts"]:
                    status = "❌"
                    console.print(f"  {status} Attempt {attempt['attempt']}: {attempt.get('query', 'N/A')[:50]}...")
                    if attempt.get("error"):
                        console.print(f"     Error: {attempt['error']}")
            if result.get("error_analysis"):
                console.print("\n[bold red]AI Error Analysis:[/bold red]")
                console.print(f"  [red]Type:[/red] {result['error_analysis'].get('error_type', 'N/A')}")
                console.print(f"  [red]Explanation:[/red] {result['error_analysis'].get('explanation', 'N/A')}")
                console.print(f"  [red]Root Cause:[/red] {result['error_analysis'].get('root_cause', 'N/A')}")
                if result['error_analysis'].get('suggested_fixes'):
                    console.print("  [red]Suggested Fixes:[/red]")
                    for fix in result['error_analysis']['suggested_fixes']:
                        console.print(f"    - {fix}")
        
        if result.get("raw_output"):
            console.print("\n[bold red]Neo4j Terminal Output (Error):[/bold red]")
            console.print(Panel(result["raw_output"], title="Neo4j Error Output", border_style="red"))

@app.command()
def cypher(cypher_query: str):
    """Execute a raw Cypher query."""
    from neo4j_client import get_neo4j_client
    neo4j_client = get_neo4j_client()
    console.print(f"[bold blue]Executing Cypher query:[/bold blue] {cypher_query}")
    result = neo4j_client.execute_query(cypher_query)
    
    if result["success"]:
        console.print(f"\n[green]✅ Query executed successfully! Found {result['count']} results.[/green]")
        if result.get("raw_output"):
            console.print("\n[bold green]Neo4j Terminal Output:[/bold green]")
            console.print(Panel(result["raw_output"], title="Neo4j Output", border_style="green"))
        if result["data"]:
            show_query_results(result["data"])
    else:
        console.print(f"\n[red]❌ Query execution failed: {result.get('error', 'Unknown error')}[/red]")
        if result.get("raw_output"):
            console.print("\n[bold red]Neo4j Terminal Output (Error):[/bold red]")
            console.print(Panel(result["raw_output"], title="Neo4j Error Output", border_style="red"))

@app.command()
def schema():
    """Show Neo4j schema diagram with GraphViz visualization."""
    show_schema_diagram()

@app.command()
def info():
    """Show database connection and schema information."""
    show_database_info()

@app.command()
def stats():
    """Show conversation statistics and error patterns."""
    show_conversation_statistics()

def show_conversation_statistics():
    """Display conversation statistics and error patterns."""
    ai_agent = get_ai_agent()
    console.print("\n[bold blue]📊 Conversation Statistics[/bold blue]")
    console.print("=" * 50)
    
    # Get conversation statistics from AI agent
    conversation_stats = ai_agent.get_conversation_statistics()
    
    console.print(f"\n[bold green]Current Conversation:[/bold green]")
    console.print(f"Total Queries: {conversation_stats['total_queries']}")
    console.print(f"Successful Queries: {conversation_stats['successful_queries']}")
    console.print(f"Failed Queries: {conversation_stats['failed_queries']}")
    console.print(f"Success Rate: {conversation_stats['success_rate']:.1f}%")
    
    # Show recent queries
    if conversation_stats['recent_queries']:
        console.print(f"\n[bold cyan]📝 Recent Queries:[/bold cyan]")
        
        queries_table = Table(title="Recent Conversation")
        queries_table.add_column("#", style="yellow", width=3)
        queries_table.add_column("Status", style="green", width=8)
        queries_table.add_column("User Query", style="cyan", width=40)
        queries_table.add_column("Retries", style="magenta", justify="right", width=8)
        
        for i, query in enumerate(conversation_stats['recent_queries'], 1):
            status = "✅" if query.get('success') else "❌"
            user_query = query.get('user', 'N/A')[:35] + "..." if len(query.get('user', '')) > 35 else query.get('user', 'N/A')
            retries = str(query.get('retry_count', 0))
            
            queries_table.add_row(str(i), status, user_query, retries)
        
        console.print(queries_table)
    
    # Error statistics
    try:
        from error_handler import get_enhanced_error_analyzer
        enhanced_error_analyzer = get_enhanced_error_analyzer()
        error_stats = enhanced_error_analyzer.get_error_statistics()
        if error_stats['total_errors'] > 0:
            console.print(f"\n[bold red]🔍 Error Analysis:[/bold red]")
            console.print(f"Total Errors: {error_stats['total_errors']}")
            console.print(f"Error Types: {error_stats['total_error_types']}")
            
            if error_stats['most_common_errors']:
                console.print("\n[bold yellow]Most Common Errors:[/bold yellow]")
                for error_type, pattern in error_stats['most_common_errors']:
                    console.print(f"• {error_type}: {pattern['count']} occurrences")
    except Exception as e:
        console.print(f"[dim]Error statistics not available: {e}[/dim]")

def show_help():
    """Show available commands."""
    console.print("\n[bold blue]Available Commands:[/bold blue]")
    console.print("• Ask any question about your database in natural language")
    console.print("• [bold]schema[/bold] - Show Neo4j schema diagram with GraphViz visualization")
    console.print("• [bold]stats[/bold] - Show conversation statistics and error patterns")
    console.print("• [bold]history[/bold] - Show conversation history")
    console.print("• [bold]dbinfo[/bold] - Show database information")
    console.print("• [bold]clear[/bold] - Clear conversation history")
    console.print("• [bold]help[/bold] - Show this help message")
    console.print("• [bold]exit/quit[/bold] - Exit the application")

def show_query_results(data: list):
    """Display query results in a formatted table."""
    if not data:
        console.print("[yellow]No results found.[/yellow]")
        return

    # Extract headers from the first row (assuming all rows have same keys)
    headers = list(data[0].keys())
    
    table = Table(show_header=True, header_style="bold magenta")
    for header in headers:
        table.add_column(header)
    
    for row in data:
        table.add_row(*[str(row[header]) for header in headers])
    
    console.print(table)
    
    if len(data) > 10:
        console.print(f"[yellow]... and {len(data) - 10} more results[/yellow]")

def show_history():
    """Display conversation history."""
    ai_agent = get_ai_agent()
    history = ai_agent.get_conversation_history()
    
    if not history:
        console.print("[yellow]No conversation history[/yellow]")
        return
    
    console.print("\n[bold blue]Conversation History:[/bold blue]")
    
    for i, entry in enumerate(history, 1):
        status = "✅" if entry.get('success', False) else "❌"
        console.print(f"\n[bold cyan]Exchange {i}: {status}[/bold cyan]")
        console.print(f"[green]User:[/green] {entry['user']}")
        console.print(f"[blue]Query:[/blue] {entry['cypher_query']}")
        console.print(f"[yellow]Assistant:[/yellow] {entry['assistant'][:200]}{'...' if len(entry['assistant']) > 200 else ''}")
        if entry.get('retry_count', 0) > 0:
            console.print(f"[dim]Retries: {entry['retry_count']}[/dim]")
        if entry.get('timestamp'):
            console.print(f"[dim]Time: {entry['timestamp'][:19]}[/dim]")

def show_database_info():
    """Display database information."""
    ai_agent = get_ai_agent()
    db_info = ai_agent.get_database_info()
    
    console.print("\n[bold blue]ℹ️ Database Information[/bold blue]")
    console.print("=" * 50)
    
    console.print(f"Connection Status: [bold { 'green' if db_info['connection_status'] == 'connected' else 'red' }]{db_info['connection_status']}[/bold]")
    if db_info["connection_status"] == "error":
        console.print(f"[red]Error: {db_info.get('error', 'N/A')}[/red]")
        return
    
    console.print("\n[bold cyan]Schema Summary:[/bold cyan]")
    schema = db_info["schema"]
    console.print(f"Node Labels: {len(schema.get('labels', []))}")
    console.print(f"Relationship Types: {len(schema.get('relationship_types', []))}")
    console.print(f"Property Keys: {len(schema.get('property_keys', []))}")
    
    if schema.get('labels'):
        console.print("\n[bold yellow]Node Labels:[/bold yellow]")
        for label in schema['labels']:
            console.print(f"  - {label}")
    
    if schema.get('relationship_types'):
        console.print("\n[bold magenta]Relationship Types:[/bold magenta]")
        for rel_type in schema['relationship_types']:
            console.print(f"  - {rel_type}")
    
    if db_info.get('sample_data'):
        console.print("\n[bold green]Sample Data (first 5 results):[/bold green]")
        show_query_results(db_info['sample_data'])

def show_schema_diagram():
    """Generate and display the visual schema diagram."""
    console.print("\n[bold blue]Generating Visual Schema Diagram...[/bold blue]")
    try:
        from graphviz_schema import graphviz_schema_generator
        visual_result = graphviz_schema_generator.get_visual_schema()
        
        if visual_result["success"]:
            console.print("\n[bold green]✅ Visual Schema Diagram Generated![/bold green]")
            console.print(Panel(
                visual_result["visual_diagram"],
                title="ASCII Schema Diagram",
                border_style="green"
            ))
            
            if visual_result.get("html_url"):
                console.print(f"\n[link={visual_result['html_url']}]Open interactive HTML diagram in browser[/link]")
            
            if visual_result.get("graphviz_files"):
                console.print("\n[bold cyan]GraphViz Files Saved:[/bold cyan]")
                for fmt, path in visual_result['graphviz_files'].items():
                    console.print(f"  - {fmt.upper()}: [link=file://{os.path.abspath(path)}]{path}[/link]")
            
            console.print(f"\n[bold green]💡 Tips:[/bold green]")
            console.print("• This is a terminal-based visual representation of your Neo4j schema")
            console.print("• The HTML file provides an interactive, printable version")
            console.print("• For interactive visual exploration, use Neo4j Browser at http://localhost:7474")
            console.print("• The diagram shows all node types, relationships, and their patterns")
            
        else:
            console.print(f"\n[red]❌ Failed to generate visual schema: {visual_result.get('error', 'Unknown error')}[/red]")
            console.print(f"[red]Raw output: {visual_result.get('raw_output', 'No output')}[/red]")
    
    except Exception as e:
        console.print(f"\n[red]❌ Error generating visual schema diagram: {e}[/red]")
        logger.error(f"Error generating visual schema diagram: {e}")

if __name__ == "__main__":
    try:
        app()
    except KeyboardInterrupt:
        console.print("\n[yellow]Application interrupted[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Application error: {e}[/red]")
        logger.error(f"Application error: {e}")
        sys.exit(1)