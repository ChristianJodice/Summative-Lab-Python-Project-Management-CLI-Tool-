"""
Models package for the Project Management CLI Tool.
Contains User, Project, and Task classes with proper relationships.
"""

from .user import User, Person
from .project import Project, ProjectStatus
from .task import Task, TaskStatus

__all__ = ['User', 'Person', 'Project', 'ProjectStatus', 'Task', 'TaskStatus']
