"""
Task model for the Project Management CLI Tool.
Implements many-to-many relationship with Projects and Users.
"""

from datetime import datetime
from typing import List, Optional
from enum import Enum


class TaskStatus(Enum):
    """Enumeration for task status."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Task:
    """Task class representing a task with project assignment and contributors."""
    
    # Class attribute for ID counter
    _next_id = 1
    
    def __init__(self, title: str, description: str = ""):
        """
        Initialize a Task with title and description.
        
        Args:
            title (str): The task title
            description (str): The task description
        """
        self._id = Task._next_id
        Task._next_id += 1
        self.title = title  # Use setter for validation
        self.description = description  # Use setter for validation
        self._status = TaskStatus.TODO
        self._created_at = datetime.now()
        self._completed_at: Optional[datetime] = None
        self._project: Optional['Project'] = None
        self._contributors: List['User'] = []
    
    @property
    def id(self) -> int:
        """Get the task's unique ID."""
        return self._id
    
    @property
    def title(self) -> str:
        """Get the task title."""
        return self._title
    
    @title.setter
    def title(self, value: str):
        """Set the task title with validation."""
        if not value or not value.strip():
            raise ValueError("Task title cannot be empty")
        self._title = value.strip()
    
    @property
    def description(self) -> str:
        """Get the task description."""
        return self._description
    
    @description.setter
    def description(self, value: str):
        """Set the task description."""
        self._description = value.strip() if value else ""
    
    @property
    def status(self) -> TaskStatus:
        """Get the task status."""
        return self._status
    
    @status.setter
    def status(self, value: TaskStatus):
        """Set the task status."""
        self._status = value
        if value == TaskStatus.COMPLETED and not self._completed_at:
            self._completed_at = datetime.now()
        elif value != TaskStatus.COMPLETED:
            self._completed_at = None
    
    @property
    def created_at(self) -> datetime:
        """Get the creation timestamp."""
        return self._created_at
    
    @property
    def completed_at(self) -> Optional[datetime]:
        """Get the completion timestamp."""
        return self._completed_at
    
    @property
    def project(self) -> Optional['Project']:
        """Get the assigned project."""
        return self._project
    
    @property
    def contributors(self) -> List['User']:
        """Get a copy of the contributors list."""
        return self._contributors.copy()
    
    @property
    def is_completed(self) -> bool:
        """Check if the task is completed."""
        return self._status == TaskStatus.COMPLETED
    
    def set_project(self, project: 'Project') -> None:
        """
        Assign this task to a project.
        
        Args:
            project (Project): The project to assign to
        """
        # Remove from previous project if assigned
        if self._project:
            self._project.remove_task(self)
        
        self._project = project
        project.add_task(self)
    
    def unset_project(self) -> None:
        """Remove the task from its assigned project."""
        if self._project:
            self._project.remove_task(self)
            self._project = None
    
    def add_contributor(self, user: 'User') -> None:
        """
        Add a user as a contributor to this task.
        
        Args:
            user (User): The user to add as contributor
        """
        if user not in self._contributors:
            self._contributors.append(user)
    
    def remove_contributor(self, user: 'User') -> None:
        """
        Remove a user from contributors.
        
        Args:
            user (User): The user to remove
        """
        if user in self._contributors:
            self._contributors.remove(user)
    
    def get_contributors_count(self) -> int:
        """Get the number of contributors."""
        return len(self._contributors)
    
    def complete(self) -> None:
        """Mark the task as completed."""
        self.status = TaskStatus.COMPLETED
    
    def cancel(self) -> None:
        """Mark the task as cancelled."""
        self.status = TaskStatus.CANCELLED
    
    def start(self) -> None:
        """Mark the task as in progress."""
        self.status = TaskStatus.IN_PROGRESS
    
    def reset(self) -> None:
        """Reset the task to todo status."""
        self.status = TaskStatus.TODO
    
    def get_duration(self) -> Optional[float]:
        """
        Get the duration from creation to completion in hours.
        
        Returns:
            Optional[float]: Duration in hours if completed, None otherwise
        """
        if self._completed_at:
            duration = self._completed_at - self._created_at
            return duration.total_seconds() / 3600  # Convert to hours
        return None
    
    def __str__(self) -> str:
        """String representation of the task."""
        project_name = self._project.title if self._project else "Unassigned"
        return f"Task {self._id}: {self._title} (Project: {project_name})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"Task(id={self._id}, title='{self._title}', status='{self._status.value}')"
    
    def to_dict(self) -> dict:
        """Convert task to dictionary for JSON serialization."""
        return {
            'id': self._id,
            'title': self._title,
            'description': self._description,
            'status': self._status.value,
            'created_at': self._created_at.isoformat(),
            'completed_at': self._completed_at.isoformat() if self._completed_at else None,
            'project_id': self._project.id if self._project else None,
            'contributor_ids': [user.id for user in self._contributors]
        }
    
    @classmethod
    def from_dict(cls, data: dict, projects: List['Project'] = None, users: List['User'] = None) -> 'Task':
        """
        Create a Task instance from dictionary data.
        
        Args:
            data (dict): Dictionary containing task data
            projects (List[Project], optional): List of projects for assignment
            users (List[User], optional): List of users for contributors
            
        Returns:
            Task: The created Task instance
        """
        task = cls(
            title=data['title'],
            description=data.get('description', '')
        )
        
        task._id = data['id']
        task._status = TaskStatus(data['status'])
        task._created_at = datetime.fromisoformat(data['created_at'])
        
        if data.get('completed_at'):
            task._completed_at = datetime.fromisoformat(data['completed_at'])
        
        # Store relationship data for rebuilding
        task._project_id = data.get('project_id')
        task._contributor_ids = data.get('contributor_ids', [])
        
        # Update the next_id counter to avoid conflicts
        if data['id'] >= Task._next_id:
            Task._next_id = data['id'] + 1
        
        # Relationships will be rebuilt by DataManager._rebuild_relationships
        return task
