"""
Utility functions for the Project Management CLI Tool.
Contains helper functions for CLI operations and data validation.
"""

import re
from typing import List, Optional, Any
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from models import User, Project, Task, ProjectStatus, TaskStatus


class CLIUtils:
    """Utility class for CLI operations and formatting."""
    
    def __init__(self):
        """Initialize CLI utilities with Rich console."""
        self.console = Console()
    
    def print_success(self, message: str) -> None:
        """Print a success message."""
        self.console.print(f"[green]✓ {message}[/green]")
    
    def print_error(self, message: str) -> None:
        """Print an error message."""
        self.console.print(f"[red]✗ {message}[/red]")
    
    def print_warning(self, message: str) -> None:
        """Print a warning message."""
        self.console.print(f"[yellow]⚠ {message}[/yellow]")
    
    def print_info(self, message: str) -> None:
        """Print an info message."""
        self.console.print(f"[blue]ℹ {message}[/blue]")
    
    def print_table(self, title: str, headers: List[str], rows: List[List[str]]) -> None:
        """Print a formatted table."""
        table = Table(title=title)
        
        for header in headers:
            table.add_column(header, style="cyan")
        
        for row in rows:
            table.add_row(*row)
        
        self.console.print(table)
    
    def print_panel(self, content: str, title: str = None) -> None:
        """Print content in a panel."""
        panel = Panel(content, title=title, border_style="blue")
        self.console.print(panel)
    
    def format_user_list(self, users: List[User]) -> None:
        """Format and display a list of users."""
        if not users:
            self.print_warning("No users found.")
            return
        
        headers = ["ID", "Name", "Email", "Projects", "Created"]
        rows = []
        
        for user in users:
            rows.append([
                str(user.id),
                user.name,
                user.email,
                str(user.get_projects_count()),
                user.created_at.strftime("%Y-%m-%d")
            ])
        
        self.print_table("Users", headers, rows)
    
    def format_project_list(self, projects: List[Project]) -> None:
        """Format and display a list of projects."""
        if not projects:
            self.print_warning("No projects found.")
            return
        
        headers = ["ID", "Title", "Status", "Assigned To", "Tasks", "Due Date"]
        rows = []
        
        for project in projects:
            assigned_to = project.assigned_user.name if project.assigned_user else "Unassigned"
            due_date = project.due_date.strftime("%Y-%m-%d") if project.due_date else "None"
            
            rows.append([
                str(project.id),
                project.title,
                project.status.value.replace("_", " ").title(),
                assigned_to,
                f"{project.get_completed_tasks_count()}/{project.get_tasks_count()}",
                due_date
            ])
        
        self.print_table("Projects", headers, rows)
    
    def format_task_list(self, tasks: List[Task]) -> None:
        """Format and display a list of tasks."""
        if not tasks:
            self.print_warning("No tasks found.")
            return
        
        headers = ["ID", "Title", "Status", "Project", "Contributors", "Created"]
        rows = []
        
        for task in tasks:
            project_name = task.project.title if task.project else "Unassigned"
            contributors = ", ".join([c.name for c in task.contributors]) if task.contributors else "None"
            
            rows.append([
                str(task.id),
                task.title,
                task.status.value.replace("_", " ").title(),
                project_name,
                contributors,
                task.created_at.strftime("%Y-%m-%d")
            ])
        
        self.print_table("Tasks", headers, rows)
    
    def format_project_details(self, project: Project) -> None:
        """Format and display detailed project information."""
        content = f"""
[bold]Title:[/bold] {project.title}
[bold]Description:[/bold] {project.description or 'No description'}
[bold]Status:[/bold] {project.status.value.replace('_', ' ').title()}
[bold]Assigned To:[/bold] {project.assigned_user.name if project.assigned_user else 'Unassigned'}
[bold]Due Date:[/bold] {project.due_date.strftime('%Y-%m-%d') if project.due_date else 'No due date'}
[bold]Tasks:[/bold] {project.get_completed_tasks_count()}/{project.get_tasks_count()} completed
[bold]Completion:[/bold] {project.get_completion_percentage():.1f}%
[bold]Created:[/bold] {project.created_at.strftime('%Y-%m-%d %H:%M')}
"""
        
        if project.is_overdue:
            content += "\n[red]⚠ This project is overdue![/red]"
        
        self.print_panel(content, f"Project #{project.id} Details")
    
    def format_task_details(self, task: Task) -> None:
        """Format and display detailed task information."""
        content = f"""
[bold]Title:[/bold] {task.title}
[bold]Description:[/bold] {task.description or 'No description'}
[bold]Status:[/bold] {task.status.value.replace('_', ' ').title()}
[bold]Project:[/bold] {task.project.title if task.project else 'Unassigned'}
[bold]Contributors:[/bold] {', '.join([c.name for c in task.contributors]) if task.contributors else 'None'}
[bold]Created:[/bold] {task.created_at.strftime('%Y-%m-%d %H:%M')}
"""
        
        if task.completed_at:
            duration = task.get_duration()
            content += f"[bold]Completed:[/bold] {task.completed_at.strftime('%Y-%m-%d %H:%M')}\n"
            if duration:
                content += f"[bold]Duration:[/bold] {duration:.1f} hours\n"
        
        self.print_panel(content, f"Task #{task.id} Details")


class Validators:
    """Validation utilities for CLI input."""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate email format.
        
        Args:
            email (str): Email to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_name(name: str) -> bool:
        """
        Validate name format.
        
        Args:
            name (str): Name to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        return name and len(name.strip()) >= 2
    
    @staticmethod
    def validate_date(date_str: str) -> Optional[datetime]:
        """
        Validate and parse date string.
        
        Args:
            date_str (str): Date string to validate
            
        Returns:
            Optional[datetime]: Parsed datetime if valid, None otherwise
        """
        formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M",
            "%m/%d/%Y %H:%M"
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        return None
    
    @staticmethod
    def validate_status(status_str: str, status_type: str = "task") -> Optional[str]:
        """
        Validate status string.
        
        Args:
            status_str (str): Status string to validate
            status_type (str): Type of status (task or project)
            
        Returns:
            Optional[str]: Valid status if found, None otherwise
        """
        if status_type == "task":
            valid_statuses = [status.value for status in TaskStatus]
        else:
            valid_statuses = [status.value for status in ProjectStatus]
        
        status_lower = status_str.lower().replace(" ", "_")
        
        for status in valid_statuses:
            if status_lower == status:
                return status
        
        return None


class SearchUtils:
    """Search and filtering utilities."""
    
    @staticmethod
    def find_user_by_name(users: List[User], name: str) -> Optional[User]:
        """Find user by name (case-insensitive)."""
        for user in users:
            if user.name.lower() == name.lower():
                return user
        return None
    
    @staticmethod
    def find_user_by_email(users: List[User], email: str) -> Optional[User]:
        """Find user by email (case-insensitive)."""
        for user in users:
            if user.email.lower() == email.lower():
                return user
        return None
    
    @staticmethod
    def find_project_by_title(projects: List[Project], title: str) -> Optional[Project]:
        """Find project by title (case-insensitive)."""
        for project in projects:
            if project.title.lower() == title.lower():
                return project
        return None
    
    @staticmethod
    def find_task_by_title(tasks: List[Task], title: str) -> Optional[Task]:
        """Find task by title (case-insensitive)."""
        for task in tasks:
            if task.title.lower() == title.lower():
                return task
        return None
    
    @staticmethod
    def filter_projects_by_user(projects: List[Project], user: User) -> List[Project]:
        """Filter projects by assigned user."""
        return [project for project in projects if project.assigned_user == user]
    
    @staticmethod
    def filter_tasks_by_project(tasks: List[Task], project: Project) -> List[Task]:
        """Filter tasks by project."""
        return [task for task in tasks if task.project == project]
    
    @staticmethod
    def filter_tasks_by_status(tasks: List[Task], status: TaskStatus) -> List[Task]:
        """Filter tasks by status."""
        return [task for task in tasks if task.status == status]
    
    @staticmethod
    def filter_projects_by_status(projects: List[Project], status: ProjectStatus) -> List[Project]:
        """Filter projects by status."""
        return [project for project in projects if project.status == status]
