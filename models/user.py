"""
Base Person class and User model for the Project Management CLI Tool.
Implements inheritance and encapsulation with proper OOP design.
"""

from datetime import datetime
from typing import List, Optional


class Person:
    """Base class for person entities with common attributes."""
    
    def __init__(self, name: str, email: str):
        """
        Initialize a Person with name and email.
        
        Args:
            name (str): The person's name
            email (str): The person's email address
        """
        self.name = name  # Use setter for validation
        self.email = email  # Use setter for validation
        self._created_at = datetime.now()
    
    @property
    def name(self) -> str:
        """Get the person's name."""
        return self._name
    
    @name.setter
    def name(self, value: str):
        """Set the person's name with validation."""
        if not value or not value.strip():
            raise ValueError("Name cannot be empty")
        self._name = value.strip()
    
    @property
    def email(self) -> str:
        """Get the person's email."""
        return self._email
    
    @email.setter
    def email(self, value: str):
        """Set the person's email with basic validation."""
        if not value or "@" not in value:
            raise ValueError("Email must be valid")
        self._email = value.strip()
    
    @property
    def created_at(self) -> datetime:
        """Get the creation timestamp."""
        return self._created_at
    
    def __str__(self) -> str:
        """String representation of the person."""
        return f"{self._name} ({self._email})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"Person(name='{self._name}', email='{self._email}')"


class User(Person):
    """User class extending Person with project management capabilities."""
    
    # Class attribute for ID counter
    _next_id = 1
    
    def __init__(self, name: str, email: str):
        """
        Initialize a User with unique ID and project list.
        
        Args:
            name (str): The user's name
            email (str): The user's email address
        """
        super().__init__(name, email)
        self._id = User._next_id
        User._next_id += 1
        self._projects: List['Project'] = []
    
    @property
    def id(self) -> int:
        """Get the user's unique ID."""
        return self._id
    
    @property
    def projects(self) -> List['Project']:
        """Get a copy of the user's projects list."""
        return self._projects.copy()
    
    def add_project(self, project: 'Project') -> None:
        """
        Add a project to the user's project list.
        
        Args:
            project (Project): The project to add
        """
        if project not in self._projects:
            self._projects.append(project)
    
    def remove_project(self, project: 'Project') -> None:
        """
        Remove a project from the user's project list.
        
        Args:
            project (Project): The project to remove
        """
        if project in self._projects:
            self._projects.remove(project)
            # Also unassign the user from the project
            if project.assigned_user == self:
                project._assigned_user = None
    
    def get_project_by_title(self, title: str) -> Optional['Project']:
        """
        Get a project by its title.
        
        Args:
            title (str): The project title to search for
            
        Returns:
            Optional[Project]: The project if found, None otherwise
        """
        for project in self._projects:
            if project.title.lower() == title.lower():
                return project
        return None
    
    def get_projects_count(self) -> int:
        """Get the number of projects assigned to this user."""
        return len(self._projects)
    
    def get_completed_projects_count(self) -> int:
        """Get the number of completed projects."""
        return sum(1 for project in self._projects if project.is_completed)
    
    def __str__(self) -> str:
        """String representation of the user."""
        return f"User {self._id}: {self._name} ({self._email})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"User(id={self._id}, name='{self._name}', email='{self._email}')"
    
    def to_dict(self) -> dict:
        """Convert user to dictionary for JSON serialization."""
        return {
            'id': self._id,
            'name': self._name,
            'email': self._email,
            'created_at': self._created_at.isoformat(),
            'project_ids': [project.id for project in self._projects]
        }
    
    @classmethod
    def from_dict(cls, data: dict, projects: List['Project'] = None) -> 'User':
        """
        Create a User instance from dictionary data.
        
        Args:
            data (dict): Dictionary containing user data
            projects (List[Project], optional): List of projects to assign
            
        Returns:
            User: The created User instance
        """
        user = cls(data['name'], data['email'])
        user._id = data['id']
        user._created_at = datetime.fromisoformat(data['created_at'])
        
        # Store relationship data for rebuilding
        user._project_ids = data.get('project_ids', [])
        
        # Update the next_id counter to avoid conflicts
        if data['id'] >= User._next_id:
            User._next_id = data['id'] + 1
        
        # Relationships will be rebuilt by DataManager._rebuild_relationships
        return user
