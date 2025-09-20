"""
Project model for the Project Management CLI Tool.
Implements one-to-many relationship with User and Tasks.
"""

from datetime import datetime
from typing import List, Optional
from enum import Enum

# Import TaskStatus for status checking
try:
    from .task import TaskStatus
except ImportError:
    # For testing purposes, define TaskStatus locally
    class TaskStatus(Enum):
        TODO = "todo"
        IN_PROGRESS = "in_progress"
        COMPLETED = "completed"
        CANCELLED = "cancelled"


class ProjectStatus(Enum):
    """Enumeration for project status."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ON_HOLD = "on_hold"


class Project:
    """Project class representing a project with tasks and user assignment."""
    
    # Class attribute for ID counter
    _next_id = 1
    
    def __init__(self, title: str, description: str = "", due_date: Optional[datetime] = None):
        """
        Initialize a Project with title, description, and optional due date.
        
        Args:
            title (str): The project title
            description (str): The project description
            due_date (Optional[datetime]): The project due date
        """
        self._id = Project._next_id
        Project._next_id += 1
        self.title = title  # Use setter for validation
        self.description = description  # Use setter for validation
        self.due_date = due_date
        self._status = ProjectStatus.NOT_STARTED
        self._created_at = datetime.now()
        self._assigned_user: Optional['User'] = None
        self._tasks: List['Task'] = []
    
    @property
    def id(self) -> int:
        """Get the project's unique ID."""
        return self._id
    
    @property
    def title(self) -> str:
        """Get the project title."""
        return self._title
    
    @title.setter
    def title(self, value: str):
        """Set the project title with validation."""
        if not value or not value.strip():
            raise ValueError("Project title cannot be empty")
        self._title = value.strip()
    
    @property
    def description(self) -> str:
        """Get the project description."""
        return self._description
    
    @description.setter
    def description(self, value: str):
        """Set the project description."""
        self._description = value.strip() if value else ""
    
    @property
    def due_date(self) -> Optional[datetime]:
        """Get the project due date."""
        return self._due_date
    
    @due_date.setter
    def due_date(self, value: Optional[datetime]):
        """Set the project due date."""
        self._due_date = value
    
    @property
    def status(self) -> ProjectStatus:
        """Get the project status."""
        return self._status
    
    @status.setter
    def status(self, value: ProjectStatus):
        """Set the project status."""
        self._status = value
    
    @property
    def created_at(self) -> datetime:
        """Get the creation timestamp."""
        return self._created_at
    
    @property
    def assigned_user(self) -> Optional['User']:
        """Get the assigned user."""
        return self._assigned_user
    
    @property
    def tasks(self) -> List['Task']:
        """Get a copy of the project's tasks list."""
        return self._tasks.copy()
    
    @property
    def is_completed(self) -> bool:
        """Check if the project is completed."""
        return self._status == ProjectStatus.COMPLETED
    
    @property
    def is_overdue(self) -> bool:
        """Check if the project is overdue."""
        if not self._due_date:
            return False
        return datetime.now() > self._due_date and not self.is_completed
    
    def assign_user(self, user: 'User') -> None:
        """
        Assign a user to this project.
        
        Args:
            user (User): The user to assign
        """
        # Remove from previous user if assigned
        if self._assigned_user:
            self._assigned_user.remove_project(self)
        
        self._assigned_user = user
        user.add_project(self)
    
    def unassign_user(self) -> None:
        """Remove the assigned user from this project."""
        if self._assigned_user:
            self._assigned_user.remove_project(self)
            self._assigned_user = None
    
    def add_task(self, task: 'Task') -> None:
        """
        Add a task to this project.
        
        Args:
            task (Task): The task to add
        """
        if task not in self._tasks:
            self._tasks.append(task)
            # Only set the project reference if not already set to avoid recursion
            if task.project != self:
                task._project = self
    
    def remove_task(self, task: 'Task') -> None:
        """
        Remove a task from this project.
        
        Args:
            task (Task): The task to remove
        """
        if task in self._tasks:
            self._tasks.remove(task)
            # Only unset the project reference if it's set to this project
            if task.project == self:
                task._project = None
    
    def get_task_by_title(self, title: str) -> Optional['Task']:
        """
        Get a task by its title.
        
        Args:
            title (str): The task title to search for
            
        Returns:
            Optional[Task]: The task if found, None otherwise
        """
        for task in self._tasks:
            if task.title.lower() == title.lower():
                return task
        return None
    
    def get_tasks_count(self) -> int:
        """Get the number of tasks in this project."""
        return len(self._tasks)
    
    def get_completed_tasks_count(self) -> int:
        """Get the number of completed tasks."""
        return sum(1 for task in self._tasks if task.is_completed)
    
    def get_completion_percentage(self) -> float:
        """Get the completion percentage of tasks."""
        if not self._tasks:
            return 0.0
        return (self.get_completed_tasks_count() / len(self._tasks)) * 100
    
    def update_status_based_on_tasks(self) -> None:
        """Update project status based on task completion."""
        if not self._tasks:
            self._status = ProjectStatus.NOT_STARTED
        elif self.get_completed_tasks_count() == len(self._tasks):
            self._status = ProjectStatus.COMPLETED
        elif self.get_completed_tasks_count() > 0 or any(task.status == TaskStatus.IN_PROGRESS for task in self._tasks):
            self._status = ProjectStatus.IN_PROGRESS
        else:
            self._status = ProjectStatus.NOT_STARTED
    
    def __str__(self) -> str:
        """String representation of the project."""
        user_name = self._assigned_user.name if self._assigned_user else "Unassigned"
        return f"Project {self._id}: {self._title} (Assigned to: {user_name})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"Project(id={self._id}, title='{self._title}', status='{self._status.value}')"
    
    def to_dict(self) -> dict:
        """Convert project to dictionary for JSON serialization."""
        return {
            'id': self._id,
            'title': self._title,
            'description': self._description,
            'due_date': self._due_date.isoformat() if self._due_date else None,
            'status': self._status.value,
            'created_at': self._created_at.isoformat(),
            'assigned_user_id': self._assigned_user.id if self._assigned_user else None,
            'task_ids': [task.id for task in self._tasks]
        }
    
    @classmethod
    def from_dict(cls, data: dict, users: List['User'] = None, tasks: List['Task'] = None) -> 'Project':
        """
        Create a Project instance from dictionary data.
        
        Args:
            data (dict): Dictionary containing project data
            users (List[User], optional): List of users for assignment
            tasks (List[Task], optional): List of tasks to assign
            
        Returns:
            Project: The created Project instance
        """
        due_date = None
        if data.get('due_date'):
            due_date = datetime.fromisoformat(data['due_date'])
        
        project = cls(
            title=data['title'],
            description=data.get('description', ''),
            due_date=due_date
        )
        
        project._id = data['id']
        project._status = ProjectStatus(data['status'])
        project._created_at = datetime.fromisoformat(data['created_at'])
        
        # Store relationship data for rebuilding
        project._assigned_user_id = data.get('assigned_user_id')
        project._task_ids = data.get('task_ids', [])
        
        # Update the next_id counter to avoid conflicts
        if data['id'] >= Project._next_id:
            Project._next_id = data['id'] + 1
        
        # Relationships will be rebuilt by DataManager._rebuild_relationships
        return project
