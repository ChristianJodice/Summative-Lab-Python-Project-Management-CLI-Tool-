"""
Main CLI interface for the Project Management CLI Tool.
Implements argparse-based command-line interface with subcommands.
"""

import argparse
import sys
from typing import List, Optional
from datetime import datetime

from models import User, Project, Task, ProjectStatus, TaskStatus
from utils import DataManager, CLIUtils, Validators, SearchUtils


class ProjectManagerCLI:
    """Main CLI class for the Project Management Tool."""
    
    def __init__(self):
        """Initialize the CLI with data manager and utilities."""
        self.data_manager = DataManager()
        self.cli_utils = CLIUtils()
        self.users: List[User] = []
        self.projects: List[Project] = []
        self.tasks: List[Task] = []
        
        # Load existing data
        self.load_data()
    
    def load_data(self) -> None:
        """Load all data from files."""
        self.users, self.projects, self.tasks = self.data_manager.load_all()
        self.cli_utils.print_info(f"Loaded {len(self.users)} users, {len(self.projects)} projects, {len(self.tasks)} tasks")
    
    def save_data(self) -> bool:
        """Save all data to files."""
        success = self.data_manager.save_all(self.users, self.projects, self.tasks)
        if success:
            self.cli_utils.print_success("Data saved successfully")
        else:
            self.cli_utils.print_error("Failed to save data")
        return success
    
    def add_user(self, name: str, email: str) -> None:
        """Add a new user."""
        if not Validators.validate_name(name):
            self.cli_utils.print_error("Invalid name. Name must be at least 2 characters long.")
            return
        
        if not Validators.validate_email(email):
            self.cli_utils.print_error("Invalid email format.")
            return
        
        # Check if user already exists
        existing_user = SearchUtils.find_user_by_email(self.users, email)
        if existing_user:
            self.cli_utils.print_error(f"User with email '{email}' already exists.")
            return
        
        try:
            user = User(name, email)
            self.users.append(user)
            self.save_data()
            self.cli_utils.print_success(f"User '{name}' added successfully with ID {user.id}")
        except Exception as e:
            self.cli_utils.print_error(f"Failed to add user: {e}")
    
    def list_users(self) -> None:
        """List all users."""
        self.cli_utils.format_user_list(self.users)
    
    def add_project(self, title: str, description: str = "", user_name: str = "", due_date_str: str = "") -> None:
        """Add a new project."""
        if not Validators.validate_name(title):
            self.cli_utils.print_error("Invalid project title. Title must be at least 2 characters long.")
            return
        
        # Check if project already exists
        existing_project = SearchUtils.find_project_by_title(self.projects, title)
        if existing_project:
            self.cli_utils.print_error(f"Project with title '{title}' already exists.")
            return
        
        try:
            project = Project(title, description)
            
            # Set due date if provided
            if due_date_str:
                due_date = Validators.validate_date(due_date_str)
                if due_date:
                    project.due_date = due_date
                else:
                    self.cli_utils.print_error("Invalid date format. Use YYYY-MM-DD or MM/DD/YYYY")
                    return
            
            # Assign user if provided
            if user_name:
                user = SearchUtils.find_user_by_name(self.users, user_name)
                if user:
                    project.assign_user(user)
                else:
                    self.cli_utils.print_error(f"User '{user_name}' not found.")
                    return
            
            self.projects.append(project)
            self.save_data()
            self.cli_utils.print_success(f"Project '{title}' added successfully with ID {project.id}")
        except Exception as e:
            self.cli_utils.print_error(f"Failed to add project: {e}")
    
    def list_projects(self, user_name: str = "") -> None:
        """List all projects or projects for a specific user."""
        if user_name:
            user = SearchUtils.find_user_by_name(self.users, user_name)
            if not user:
                self.cli_utils.print_error(f"User '{user_name}' not found.")
                return
            
            user_projects = SearchUtils.filter_projects_by_user(self.projects, user)
            self.cli_utils.format_project_list(user_projects)
        else:
            self.cli_utils.format_project_list(self.projects)
    
    def add_task(self, title: str, description: str = "", project_title: str = "", contributor_names: str = "") -> None:
        """Add a new task."""
        if not Validators.validate_name(title):
            self.cli_utils.print_error("Invalid task title. Title must be at least 2 characters long.")
            return
        
        # Check if task already exists
        existing_task = SearchUtils.find_task_by_title(self.tasks, title)
        if existing_task:
            self.cli_utils.print_error(f"Task with title '{title}' already exists.")
            return
        
        try:
            task = Task(title, description)
            
            # Assign to project if provided
            if project_title:
                project = SearchUtils.find_project_by_title(self.projects, project_title)
                if project:
                    task.set_project(project)
                else:
                    self.cli_utils.print_error(f"Project '{project_title}' not found.")
                    return
            
            # Add contributors if provided
            if contributor_names:
                contributor_list = [name.strip() for name in contributor_names.split(",")]
                for contributor_name in contributor_list:
                    user = SearchUtils.find_user_by_name(self.users, contributor_name)
                    if user:
                        task.add_contributor(user)
                    else:
                        self.cli_utils.print_warning(f"User '{contributor_name}' not found, skipping.")
            
            self.tasks.append(task)
            self.save_data()
            self.cli_utils.print_success(f"Task '{title}' added successfully with ID {task.id}")
        except Exception as e:
            self.cli_utils.print_error(f"Failed to add task: {e}")
    
    def list_tasks(self, project_title: str = "", status: str = "") -> None:
        """List all tasks or tasks for a specific project/status."""
        filtered_tasks = self.tasks
        
        if project_title:
            project = SearchUtils.find_project_by_title(self.projects, project_title)
            if not project:
                self.cli_utils.print_error(f"Project '{project_title}' not found.")
                return
            filtered_tasks = SearchUtils.filter_tasks_by_project(filtered_tasks, project)
        
        if status:
            valid_status = Validators.validate_status(status, "task")
            if not valid_status:
                self.cli_utils.print_error(f"Invalid status '{status}'. Valid statuses: {', '.join([s.value for s in TaskStatus])}")
                return
            filtered_tasks = SearchUtils.filter_tasks_by_status(filtered_tasks, TaskStatus(valid_status))
        
        self.cli_utils.format_task_list(filtered_tasks)
    
    def complete_task(self, task_title: str) -> None:
        """Mark a task as completed."""
        task = SearchUtils.find_task_by_title(self.tasks, task_title)
        if not task:
            self.cli_utils.print_error(f"Task '{task_title}' not found.")
            return
        
        task.complete()
        
        # Update project status if task is assigned to a project
        if task.project:
            task.project.update_status_based_on_tasks()
        
        self.save_data()
        self.cli_utils.print_success(f"Task '{task_title}' marked as completed")
    
    def assign_project(self, project_title: str, user_name: str) -> None:
        """Assign a project to a user."""
        project = SearchUtils.find_project_by_title(self.projects, project_title)
        if not project:
            self.cli_utils.print_error(f"Project '{project_title}' not found.")
            return
        
        user = SearchUtils.find_user_by_name(self.users, user_name)
        if not user:
            self.cli_utils.print_error(f"User '{user_name}' not found.")
            return
        
        project.assign_user(user)
        self.save_data()
        self.cli_utils.print_success(f"Project '{project_title}' assigned to user '{user_name}'")
    
    def show_project_details(self, project_title: str) -> None:
        """Show detailed information about a project."""
        project = SearchUtils.find_project_by_title(self.projects, project_title)
        if not project:
            self.cli_utils.print_error(f"Project '{project_title}' not found.")
            return
        
        self.cli_utils.format_project_details(project)
    
    def show_task_details(self, task_title: str) -> None:
        """Show detailed information about a task."""
        task = SearchUtils.find_task_by_title(self.tasks, task_title)
        if not task:
            self.cli_utils.print_error(f"Task '{task_title}' not found.")
            return
        
        self.cli_utils.format_task_details(task)
    
    def show_stats(self) -> None:
        """Show system statistics."""
        total_users = len(self.users)
        total_projects = len(self.projects)
        total_tasks = len(self.tasks)
        
        completed_projects = len(SearchUtils.filter_projects_by_status(self.projects, ProjectStatus.COMPLETED))
        completed_tasks = len(SearchUtils.filter_tasks_by_status(self.tasks, TaskStatus.COMPLETED))
        
        overdue_projects = len([p for p in self.projects if p.is_overdue])
        
        stats_content = f"""
[bold]System Statistics[/bold]

[bold]Users:[/bold] {total_users}
[bold]Projects:[/bold] {total_projects} ({completed_projects} completed)
[bold]Tasks:[/bold] {total_tasks} ({completed_tasks} completed)

[bold]Overdue Projects:[/bold] {overdue_projects}

[bold]Completion Rates:[/bold]
- Projects: {(completed_projects/total_projects*100) if total_projects > 0 else 0:.1f}%
- Tasks: {(completed_tasks/total_tasks*100) if total_tasks > 0 else 0:.1f}%
"""
        
        self.cli_utils.print_panel(stats_content, "Project Management Statistics")
    
    def run(self) -> None:
        """Run the CLI application."""
        parser = argparse.ArgumentParser(
            description="Project Management CLI Tool",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  python main.py add-user --name "John Doe" --email "john@example.com"
  python main.py add-project --title "Web App" --user "John Doe" --due-date "2024-12-31"
  python main.py add-task --title "Setup Database" --project "Web App" --contributors "John Doe,Jane Smith"
  python main.py list-projects --user "John Doe"
  python main.py complete-task --title "Setup Database"
  python main.py show-stats
            """
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Add user command
        add_user_parser = subparsers.add_parser('add-user', help='Add a new user')
        add_user_parser.add_argument('--name', required=True, help='User name')
        add_user_parser.add_argument('--email', required=True, help='User email')
        
        # List users command
        subparsers.add_parser('list-users', help='List all users')
        
        # Add project command
        add_project_parser = subparsers.add_parser('add-project', help='Add a new project')
        add_project_parser.add_argument('--title', required=True, help='Project title')
        add_project_parser.add_argument('--description', default='', help='Project description')
        add_project_parser.add_argument('--user', help='Assign to user by name')
        add_project_parser.add_argument('--due-date', help='Project due date (YYYY-MM-DD)')
        
        # List projects command
        list_projects_parser = subparsers.add_parser('list-projects', help='List projects')
        list_projects_parser.add_argument('--user', help='Filter by user name')
        
        # Add task command
        add_task_parser = subparsers.add_parser('add-task', help='Add a new task')
        add_task_parser.add_argument('--title', required=True, help='Task title')
        add_task_parser.add_argument('--description', default='', help='Task description')
        add_task_parser.add_argument('--project', help='Assign to project by title')
        add_task_parser.add_argument('--contributors', help='Comma-separated list of contributor names')
        
        # List tasks command
        list_tasks_parser = subparsers.add_parser('list-tasks', help='List tasks')
        list_tasks_parser.add_argument('--project', help='Filter by project title')
        list_tasks_parser.add_argument('--status', help='Filter by status (todo, in_progress, completed, cancelled)')
        
        # Complete task command
        complete_task_parser = subparsers.add_parser('complete-task', help='Mark a task as completed')
        complete_task_parser.add_argument('--title', required=True, help='Task title')
        
        # Assign project command
        assign_project_parser = subparsers.add_parser('assign-project', help='Assign a project to a user')
        assign_project_parser.add_argument('--project', required=True, help='Project title')
        assign_project_parser.add_argument('--user', required=True, help='User name')
        
        # Show project details command
        show_project_parser = subparsers.add_parser('show-project', help='Show project details')
        show_project_parser.add_argument('--title', required=True, help='Project title')
        
        # Show task details command
        show_task_parser = subparsers.add_parser('show-task', help='Show task details')
        show_task_parser.add_argument('--title', required=True, help='Task title')
        
        # Show stats command
        subparsers.add_parser('show-stats', help='Show system statistics')
        
        # Parse arguments
        args = parser.parse_args()
        
        if not args.command:
            parser.print_help()
            return
        
        # Execute commands
        try:
            if args.command == 'add-user':
                self.add_user(args.name, args.email)
            elif args.command == 'list-users':
                self.list_users()
            elif args.command == 'add-project':
                self.add_project(args.title, args.description, args.user, args.due_date)
            elif args.command == 'list-projects':
                self.list_projects(args.user)
            elif args.command == 'add-task':
                self.add_task(args.title, args.description, args.project, args.contributors)
            elif args.command == 'list-tasks':
                self.list_tasks(args.project, args.status)
            elif args.command == 'complete-task':
                self.complete_task(args.title)
            elif args.command == 'assign-project':
                self.assign_project(args.project, args.user)
            elif args.command == 'show-project':
                self.show_project_details(args.title)
            elif args.command == 'show-task':
                self.show_task_details(args.title)
            elif args.command == 'show-stats':
                self.show_stats()
        except KeyboardInterrupt:
            self.cli_utils.print_info("Operation cancelled by user")
        except Exception as e:
            self.cli_utils.print_error(f"Unexpected error: {e}")


def main():
    """Main entry point for the CLI application."""
    cli = ProjectManagerCLI()
    cli.run()


if __name__ == "__main__":
    main()
