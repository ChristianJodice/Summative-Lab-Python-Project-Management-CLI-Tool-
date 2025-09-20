"""
Data persistence module for the Project Management CLI Tool.
Handles JSON file I/O for users, projects, and tasks with proper error handling.
"""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

from models import User, Project, Task


class DataManager:
    """Manages data persistence for the Project Management CLI Tool."""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize the DataManager with a data directory.
        
        Args:
            data_dir (str): Directory to store data files
        """
        self.data_dir = data_dir
        self.users_file = os.path.join(data_dir, "users.json")
        self.projects_file = os.path.join(data_dir, "projects.json")
        self.tasks_file = os.path.join(data_dir, "tasks.json")
        
        # Ensure data directory exists
        self._ensure_data_dir()
    
    def _ensure_data_dir(self) -> None:
        """Create data directory if it doesn't exist."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def save_users(self, users: List[User]) -> bool:
        """
        Save users to JSON file.
        
        Args:
            users (List[User]): List of users to save
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            data = [user.to_dict() for user in users]
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving users: {e}")
            return False
    
    def load_users(self) -> List[User]:
        """
        Load users from JSON file.
        
        Returns:
            List[User]: List of loaded users
        """
        try:
            if not os.path.exists(self.users_file):
                return []
            
            with open(self.users_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            users = []
            for user_data in data:
                user = User.from_dict(user_data)
                users.append(user)
            
            return users
        except Exception as e:
            print(f"Error loading users: {e}")
            return []
    
    def save_projects(self, projects: List[Project]) -> bool:
        """
        Save projects to JSON file.
        
        Args:
            projects (List[Project]): List of projects to save
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            data = [project.to_dict() for project in projects]
            with open(self.projects_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving projects: {e}")
            return False
    
    def load_projects(self) -> List[Project]:
        """
        Load projects from JSON file.
        
        Returns:
            List[Project]: List of loaded projects
        """
        try:
            if not os.path.exists(self.projects_file):
                return []
            
            with open(self.projects_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            projects = []
            for project_data in data:
                project = Project.from_dict(project_data)
                projects.append(project)
            
            return projects
        except Exception as e:
            print(f"Error loading projects: {e}")
            return []
    
    def save_tasks(self, tasks: List[Task]) -> bool:
        """
        Save tasks to JSON file.
        
        Args:
            tasks (List[Task]): List of tasks to save
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            data = [task.to_dict() for task in tasks]
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving tasks: {e}")
            return False
    
    def load_tasks(self) -> List[Task]:
        """
        Load tasks from JSON file.
        
        Returns:
            List[Task]: List of loaded tasks
        """
        try:
            if not os.path.exists(self.tasks_file):
                return []
            
            with open(self.tasks_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            tasks = []
            for task_data in data:
                task = Task.from_dict(task_data)
                tasks.append(task)
            
            return tasks
        except Exception as e:
            print(f"Error loading tasks: {e}")
            return []
    
    def save_all(self, users: List[User], projects: List[Project], tasks: List[Task]) -> bool:
        """
        Save all data to their respective files.
        
        Args:
            users (List[User]): List of users
            projects (List[Project]): List of projects
            tasks (List[Task]): List of tasks
            
        Returns:
            bool: True if all saves successful, False otherwise
        """
        success = True
        success &= self.save_users(users)
        success &= self.save_projects(projects)
        success &= self.save_tasks(tasks)
        return success
    
    def load_all(self) -> tuple[List[User], List[Project], List[Task]]:
        """
        Load all data from their respective files.
        
        Returns:
            tuple: (users, projects, tasks) lists
        """
        users = self.load_users()
        projects = self.load_projects()
        tasks = self.load_tasks()
        
        # Rebuild relationships after loading
        self._rebuild_relationships(users, projects, tasks)
        
        return users, projects, tasks
    
    def _rebuild_relationships(self, users: List[User], projects: List[Project], tasks: List[Task]) -> None:
        """
        Rebuild relationships between users, projects, and tasks after loading.
        
        Args:
            users (List[User]): List of users
            projects (List[Project]): List of projects
            tasks (List[Task]): List of tasks
        """
        # Create lookup dictionaries
        users_dict = {user.id: user for user in users}
        projects_dict = {project.id: project for project in projects}
        tasks_dict = {task.id: task for task in tasks}
        
        # Rebuild project-user relationships
        for project in projects:
            if hasattr(project, '_assigned_user_id') and project._assigned_user_id:
                user = users_dict.get(project._assigned_user_id)
                if user:
                    project.assign_user(user)
        
        # Rebuild task-project relationships
        for task in tasks:
            if hasattr(task, '_project_id') and task._project_id:
                project = projects_dict.get(task._project_id)
                if project:
                    task.set_project(project)
        
        # Rebuild task-contributor relationships
        for task in tasks:
            if hasattr(task, '_contributor_ids'):
                contributor_ids = task._contributor_ids
                for user_id in contributor_ids:
                    user = users_dict.get(user_id)
                    if user:
                        task.add_contributor(user)
    
    def backup_data(self, backup_dir: str = None) -> bool:
        """
        Create a backup of all data files.
        
        Args:
            backup_dir (str): Directory for backup files
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if backup_dir is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_dir = os.path.join(self.data_dir, f"backup_{timestamp}")
            
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # Copy files
            import shutil
            for file_path in [self.users_file, self.projects_file, self.tasks_file]:
                if os.path.exists(file_path):
                    filename = os.path.basename(file_path)
                    shutil.copy2(file_path, os.path.join(backup_dir, filename))
            
            return True
        except Exception as e:
            print(f"Error creating backup: {e}")
            return False
    
    def clear_all_data(self) -> bool:
        """
        Clear all data files.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            for file_path in [self.users_file, self.projects_file, self.tasks_file]:
                if os.path.exists(file_path):
                    os.remove(file_path)
            return True
        except Exception as e:
            print(f"Error clearing data: {e}")
            return False
