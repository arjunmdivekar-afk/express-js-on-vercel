#!/usr/bin/env python3
"""
Max Level AI Assistant for LM Studio
A beautiful, minimal CLI interface using the Rich library.
Connects to LM Studio's local API for AI interactions.
"""

import sys
import json
import requests
from typing import List, Dict, Optional
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.text import Text
from rich.layout import Layout
from rich.live import Live
from rich.table import Table
from rich.style import Style
from rich import box

# Configuration
LM_STUDIO_API_URL = "http://localhost:1234/v1"
DEFAULT_MODEL = "local-model"

class ChatMessage:
    """Represents a single chat message."""
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
    
    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}

class AIAssistant:
    """Main AI Assistant class with LM Studio integration."""
    
    def __init__(self):
        self.console = Console()
        self.messages: List[ChatMessage] = []
        self.current_model = DEFAULT_MODEL
        self.available_models: List[str] = []
        self.system_prompt = "You are a helpful, intelligent AI assistant."
        
    def fetch_models(self) -> bool:
        """Fetch available models from LM Studio."""
        try:
            response = requests.get(f"{LM_STUDIO_API_URL}/models", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.available_models = [model["id"] for model in data.get("data", [])]
                if self.available_models:
                    self.current_model = self.available_models[0]
                return True
            return False
        except requests.exceptions.RequestException:
            return False
    
    def set_system_prompt(self, prompt: str):
        """Set or update the system prompt."""
        self.system_prompt = prompt
        # Update or add system message
        if self.messages and self.messages[0].role == "system":
            self.messages[0].content = prompt
        else:
            self.messages.insert(0, ChatMessage("system", prompt))
    
    def send_message(self, user_input: str) -> Optional[str]:
        """Send a message to LM Studio and get a response."""
        # Add user message
        self.messages.append(ChatMessage("user", user_input))
        
        # Prepare API payload
        payload = {
            "model": self.current_model,
            "messages": [msg.to_dict() for msg in self.messages],
            "temperature": 0.7,
            "max_tokens": -1,
            "stream": False
        }
        
        try:
            response = requests.post(
                f"{LM_STUDIO_API_URL}/chat/completions",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                assistant_message = data["choices"][0]["message"]["content"]
                self.messages.append(ChatMessage("assistant", assistant_message))
                return assistant_message
            else:
                return f"Error: API returned status code {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Error: Request timed out. The model might be loading or the server is not responding."
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to LM Studio. Make sure it's running on localhost:1234"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def clear_history(self):
        """Clear chat history while preserving system prompt."""
        self.messages = [ChatMessage("system", self.system_prompt)]
    
    def get_stats(self) -> Dict:
        """Get conversation statistics."""
        user_msgs = sum(1 for m in self.messages if m.role == "user")
        assistant_msgs = sum(1 for m in self.messages if m.role == "assistant")
        total_tokens = sum(len(m.content.split()) for m in self.messages)
        
        return {
            "user_messages": user_msgs,
            "assistant_messages": assistant_msgs,
            "total_words": total_tokens,
            "model": self.current_model
        }


class UI:
    """Beautiful CLI User Interface using Rich."""
    
    def __init__(self, assistant: AIAssistant):
        self.console = Console()
        self.assistant = assistant
        self.running = True
        
        # Color schemes
        self.colors = {
            "header": Style(color="cyan", bold=True),
            "user": Style(color="green"),
            "assistant": Style(color="blue"),
            "system": Style(color="yellow"),
            "error": Style(color="red"),
            "command": Style(color="magenta", bold=True),
            "info": Style(color="white", dim=True)
        }
    
    def show_header(self):
        """Display the application header."""
        header_text = Text()
        header_text.append("🤖 ", style=self.colors["header"])
        header_text.append("MAX LEVEL AI ASSISTANT", style=self.colors["header"])
        header_text.append(" | ", style="dim")
        header_text.append(f"Model: {self.assistant.current_model}", style=self.colors["info"])
        
        header = Panel(
            header_text,
            title="[bold cyan]LM Studio CLI[/bold cyan]",
            subtitle="[dim]Type /help for commands[/dim]",
            box=box.DOUBLE,
            border_style="cyan"
        )
        self.console.print(header)
    
    def show_welcome(self):
        """Display welcome message."""
        welcome = Panel(
            "[bold green]Welcome to Max Level AI Assistant![/bold green]\n\n"
            "Connect to your local LM Studio instance for powerful AI interactions.\n\n"
            "[bold yellow]Features:[/bold yellow]\n"
            "• Beautiful minimal interface\n"
            "• Full chat history support\n"
            "• Custom commands (/help, /clear, /model, etc.)\n"
            "• Markdown rendering\n"
            "• System prompt customization\n\n"
            "[dim]Make sure LM Studio is running with server enabled on port 1234[/dim]",
            title="[bold]Getting Started[/bold]",
            box=box.ROUNDED,
            border_style="green"
        )
        self.console.print(welcome)
    
    def display_message(self, role: str, content: str):
        """Display a chat message with appropriate styling."""
        if role == "user":
            panel = Panel(
                Text(content, style=self.colors["user"]),
                title="[bold green]You[/bold green]",
                box=box.ROUNDED,
                border_style="green"
            )
        elif role == "assistant":
            # Render markdown for assistant responses
            md_content = Markdown(content)
            panel = Panel(
                md_content,
                title="[bold blue]AI Assistant[/bold blue]",
                box=box.ROUNDED,
                border_style="blue"
            )
        elif role == "system":
            panel = Panel(
                Text(content, style=self.colors["system"]),
                title="[bold yellow]System[/bold yellow]",
                box=box.ROUNDED,
                border_style="yellow"
            )
        elif role == "error":
            panel = Panel(
                Text(content, style=self.colors["error"]),
                title="[bold red]Error[/bold red]",
                box=box.ROUNDED,
                border_style="red"
            )
        else:
            panel = Panel(content, title=role, box=box.ROUNDED)
        
        self.console.print(panel)
    
    def show_commands(self):
        """Display available commands in a table."""
        commands = [
            ["/help", "Show this help message"],
            ["/clear", "Clear chat history"],
            ["/model", "List and select available models"],
            ["/system", "Set system prompt"],
            ["/stats", "Show conversation statistics"],
            ["/history", "Show chat history"],
            ["/export <file>", "Export chat to JSON file"],
            ["/quit", "Exit the application"],
            ["/exit", "Exit the application"]
        ]
        
        table = Table(
            title="[bold cyan]Available Commands[/bold cyan]",
            box=box.ROUNDED,
            border_style="cyan",
            header_style="bold cyan"
        )
        
        table.add_column("Command", style=self.colors["command"], no_wrap=True)
        table.add_column("Description", style="white")
        
        for cmd, desc in commands:
            table.add_row(cmd, desc)
        
        self.console.print(table)
    
    def show_models(self):
        """Display available models."""
        if not self.assistant.available_models:
            self.console.print("[yellow]No models available. Make sure LM Studio has models loaded.[/yellow]")
            return
        
        table = Table(
            title=f"[bold cyan]Available Models[/bold cyan] (Current: {self.assistant.current_model})",
            box=box.ROUNDED,
            border_style="cyan"
        )
        
        table.add_column("#", style="dim")
        table.add_column("Model", style="white")
        table.add_column("Status", style="green")
        
        for i, model in enumerate(self.assistant.available_models, 1):
            status = "✓ Active" if model == self.assistant.current_model else "○ Available"
            table.add_row(str(i), model, status)
        
        self.console.print(table)
    
    def show_stats(self):
        """Display conversation statistics."""
        stats = self.assistant.get_stats()
        
        table = Table(
            title="[bold cyan]Conversation Statistics[/bold cyan]",
            box=box.ROUNDED,
            border_style="cyan"
        )
        
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("Current Model", stats["model"])
        table.add_row("User Messages", str(stats["user_messages"]))
        table.add_row("Assistant Responses", str(stats["assistant_messages"]))
        table.add_row("Total Words", str(stats["total_words"]))
        
        self.console.print(table)
    
    def show_history(self):
        """Display chat history."""
        if len(self.assistant.messages) <= 1:
            self.console.print("[yellow]No chat history yet.[/yellow]")
            return
        
        self.console.print("\n[bold cyan]=== Chat History ===[/bold cyan]\n")
        
        for i, msg in enumerate(self.assistant.messages[1:], 1):  # Skip system message
            prefix = f"[{i}] "
            if msg.role == "user":
                self.console.print(f"{prefix}[green][You][/green]: {msg.content[:100]}{'...' if len(msg.content) > 100 else ''}")
            elif msg.role == "assistant":
                self.console.print(f"{prefix}[blue][AI][/blue]: {msg.content[:100]}{'...' if len(msg.content) > 100 else ''}")
        
        self.console.print()
    
    def export_chat(self, filename: str):
        """Export chat history to a JSON file."""
        try:
            chat_data = {
                "model": self.assistant.current_model,
                "system_prompt": self.assistant.system_prompt,
                "messages": [msg.to_dict() for msg in self.assistant.messages]
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(chat_data, f, indent=2, ensure_ascii=False)
            
            self.console.print(f"[green]✓ Chat exported to {filename}[/green]")
        except Exception as e:
            self.console.print(f"[red]✗ Error exporting chat: {str(e)}[/red]")
    
    def process_command(self, user_input: str) -> bool:
        """Process slash commands. Returns True if should continue, False to exit."""
        parts = user_input.strip().split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        if command in ["/quit", "/exit"]:
            self.running = False
            return False
        
        elif command == "/help":
            self.show_commands()
        
        elif command == "/clear":
            self.assistant.clear_history()
            self.console.print("[green]✓ Chat history cleared[/green]")
        
        elif command == "/model":
            if args:
                # Try to set the model
                if args in self.assistant.available_models:
                    self.assistant.current_model = args
                    self.console.print(f"[green]✓ Model changed to: {args}[/green]")
                else:
                    self.console.print(f"[red]✗ Model '{args}' not found[/red]")
            else:
                # Refresh and show models
                if self.assistant.fetch_models():
                    self.show_models()
                else:
                    self.console.print("[red]✗ Could not fetch models from LM Studio[/red]")
        
        elif command == "/system":
            if args:
                self.assistant.set_system_prompt(args)
                self.console.print(f"[green]✓ System prompt updated[/green]")
            else:
                self.console.print(f"[yellow]Current system prompt: {self.assistant.system_prompt}[/yellow]")
        
        elif command == "/stats":
            self.show_stats()
        
        elif command == "/history":
            self.show_history()
        
        elif command == "/export":
            if args:
                self.export_chat(args)
            else:
                self.export_chat("chat_export.json")
        
        else:
            self.console.print(f"[red]✗ Unknown command: {command}[/red]")
            self.console.print("[dim]Type /help for available commands[/dim]")
        
        return True
    
    def run(self):
        """Main application loop."""
        self.console.clear()
        self.show_header()
        self.show_welcome()
        
        # Try to fetch models on startup
        if self.assistant.fetch_models():
            self.console.print(f"[green]✓ Connected to LM Studio - {len(self.assistant.available_models)} model(s) available[/green]\n")
        else:
            self.console.print("[yellow]⚠ Could not connect to LM Studio. Make sure it's running on localhost:1234[/yellow]\n")
        
        while self.running:
            try:
                # Get user input
                user_input = Prompt.ask(
                    "[bold green]You[/bold green]",
                    default=""
                ).strip()
                
                if not user_input:
                    continue
                
                # Check for commands
                if user_input.startswith("/"):
                    if not self.process_command(user_input):
                        break
                    continue
                
                # Send message to AI
                self.console.print()
                
                with self.console.status("[bold blue]AI is thinking...", spinner="dots"):
                    response = self.assistant.send_message(user_input)
                
                if response:
                    if response.startswith("Error:"):
                        self.display_message("error", response)
                    else:
                        self.display_message("assistant", response)
                
                self.console.print()
                
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Interrupted. Type /quit to exit.[/yellow]")
            except EOFError:
                break
        
        # Exit message
        self.console.print("\n[bold cyan]Thank you for using Max Level AI Assistant![/bold cyan]")
        self.console.print("[dim]Goodbye! 👋[/dim]\n")


def main():
    """Main entry point."""
    assistant = AIAssistant()
    ui = UI(assistant)
    ui.run()


if __name__ == "__main__":
    main()
