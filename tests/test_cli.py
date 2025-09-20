"""
Unit tests for the Project Management CLI Tool utilities and CLI functionality.
Tests data management, validation, and CLI operations.
"""

import unittest
import tempfile
import os
import json
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

from models import User, Project, Task, ProjectStatus, TaskStatus
from utils import DataManager, Validators, SearchUtils


class TestDataManager(unittest.TestCase):
    """Test cases for the DataManager class."""
    
    def setUp(self):
        """Set up test fixtures with temporary directory."""
        self.temp_dir = tempfile.mkdtemp()
        self.data_manager = DataManager(self.temp_dir)
        
        # Create test data
        self.user = User("Test User", "test@example.com")
        self.project = Project("Test Project", "Test Description")
        self.task = Task("Test Task", "Test Description")
        
        # Set up relationships
        self.project.assign_user(self.user)
        self.task.set_project(self.project)
        self.task.add_contributor(self.user)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_data_manager_initialization(self):
        """Test DataManager initialization."""
        self.assertEqual(self.data_manager.data_dir, self.temp_dir)
        self.assertTrue(os.path.exists(self.temp_dir))
    
    def test_save_and_load_users(self):
        """Test saving and loading users."""
        users = [self.user]
        
        # Save users
        success = self.data_manager.save_users(users)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(self.data_manager.users_file))
        
        # Load users
        loaded_users = self.data_manager.load_users()
        self.assertEqual(len(loaded_users), 1)
        self.assertEqual(loaded_users[0].name, "Test User")
        self.assertEqual(loaded_users[0].email, "test@example.com")
    
    def test_save_and_load_projects(self):
        """Test saving and loading projects."""
        projects = [self.project]
        
        # Save projects
        success = self.data_manager.save_projects(projects)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(self.data_manager.projects_file))
        
        # Load projects
        loaded_projects = self.data_manager.load_projects()
        self.assertEqual(len(loaded_projects), 1)
        self.assertEqual(loaded_projects[0].title, "Test Project")
        self.assertEqual(loaded_projects[0].description, "Test Description")
    
    def test_save_and_load_tasks(self):
        """Test saving and loading tasks."""
        tasks = [self.task]
        
        # Save tasks
        success = self.data_manager.save_tasks(tasks)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(self.data_manager.tasks_file))
        
        # Load tasks
        loaded_tasks = self.data_manager.load_tasks()
        self.assertEqual(len(loaded_tasks), 1)
        self.assertEqual(loaded_tasks[0].title, "Test Task")
        self.assertEqual(loaded_tasks[0].description, "Test Description")
    
    def test_save_and_load_all(self):
        """Test saving and loading all data."""
        users = [self.user]
        projects = [self.project]
        tasks = [self.task]
        
        # Save all
        success = self.data_manager.save_all(users, projects, tasks)
        self.assertTrue(success)
        
        # Load all
        loaded_users, loaded_projects, loaded_tasks = self.data_manager.load_all()
        
        self.assertEqual(len(loaded_users), 1)
        self.assertEqual(len(loaded_projects), 1)
        self.assertEqual(len(loaded_tasks), 1)
        
        # Check relationships are restored
        loaded_project = loaded_projects[0]
        loaded_task = loaded_tasks[0]
        
        self.assertEqual(loaded_project.assigned_user.name, "Test User")
        self.assertEqual(loaded_task.project.title, "Test Project")
        self.assertEqual(len(loaded_task.contributors), 1)
        self.assertEqual(loaded_task.contributors[0].name, "Test User")
    
    def test_load_nonexistent_files(self):
        """Test loading from nonexistent files."""
        # Should return empty lists for nonexistent files
        users = self.data_manager.load_users()
        projects = self.data_manager.load_projects()
        tasks = self.data_manager.load_tasks()
        
        self.assertEqual(len(users), 0)
        self.assertEqual(len(projects), 0)
        self.assertEqual(len(tasks), 0)
    
    def test_backup_data(self):
        """Test data backup functionality."""
        users = [self.user]
        projects = [self.project]
        tasks = [self.task]
        
        # Save data first
        self.data_manager.save_all(users, projects, tasks)
        
        # Create backup
        success = self.data_manager.backup_data()
        self.assertTrue(success)
        
        # Check backup directory exists
        backup_dirs = [d for d in os.listdir(self.temp_dir) if d.startswith('backup_')]
        self.assertGreater(len(backup_dirs), 0)
    
    def test_clear_all_data(self):
        """Test clearing all data."""
        users = [self.user]
        projects = [self.project]
        tasks = [self.task]
        
        # Save data first
        self.data_manager.save_all(users, projects, tasks)
        
        # Clear data
        success = self.data_manager.clear_all_data()
        self.assertTrue(success)
        
        # Check files are deleted
        self.assertFalse(os.path.exists(self.data_manager.users_file))
        self.assertFalse(os.path.exists(self.data_manager.projects_file))
        self.assertFalse(os.path.exists(self.data_manager.tasks_file))


class TestValidators(unittest.TestCase):
    """Test cases for the Validators class."""
    
    def test_validate_email(self):
        """Test email validation."""
        # Valid emails
        self.assertTrue(Validators.validate_email("test@example.com"))
        self.assertTrue(Validators.validate_email("user.name@domain.co.uk"))
        self.assertTrue(Validators.validate_email("test+tag@example.org"))
        
        # Invalid emails
        self.assertFalse(Validators.validate_email(""))
        self.assertFalse(Validators.validate_email("invalid-email"))
        self.assertFalse(Validators.validate_email("@example.com"))
        self.assertFalse(Validators.validate_email("test@"))
        self.assertFalse(Validators.validate_email("test.example.com"))
    
    def test_validate_name(self):
        """Test name validation."""
        # Valid names
        self.assertTrue(Validators.validate_name("John Doe"))
        self.assertTrue(Validators.validate_name("AB"))  # At least 2 characters
        self.assertTrue(Validators.validate_name("  Valid Name  "))
        
        # Invalid names
        self.assertFalse(Validators.validate_name(""))
        self.assertFalse(Validators.validate_name("   "))
        self.assertFalse(Validators.validate_name("a"))
    
    def test_validate_date(self):
        """Test date validation."""
        # Valid dates
        valid_date = Validators.validate_date("2024-12-31")
        self.assertIsInstance(valid_date, datetime)
        
        valid_date = Validators.validate_date("12/31/2024")
        self.assertIsInstance(valid_date, datetime)
        
        valid_date = Validators.validate_date("31/12/2024")
        self.assertIsInstance(valid_date, datetime)
        
        valid_date = Validators.validate_date("2024-12-31 14:30")
        self.assertIsInstance(valid_date, datetime)
        
        # Invalid dates
        self.assertIsNone(Validators.validate_date(""))
        self.assertIsNone(Validators.validate_date("invalid-date"))
        self.assertIsNone(Validators.validate_date("13/45/2024"))
    
    def test_validate_status(self):
        """Test status validation."""
        # Valid task statuses
        self.assertEqual(Validators.validate_status("todo", "task"), "todo")
        self.assertEqual(Validators.validate_status("in_progress", "task"), "in_progress")
        self.assertEqual(Validators.validate_status("completed", "task"), "completed")
        self.assertEqual(Validators.validate_status("cancelled", "task"), "cancelled")
        
        # Valid project statuses
        self.assertEqual(Validators.validate_status("not_started", "project"), "not_started")
        self.assertEqual(Validators.validate_status("in_progress", "project"), "in_progress")
        self.assertEqual(Validators.validate_status("completed", "project"), "completed")
        self.assertEqual(Validators.validate_status("on_hold", "project"), "on_hold")
        
        # Case insensitive
        self.assertEqual(Validators.validate_status("TODO", "task"), "todo")
        self.assertEqual(Validators.validate_status("In Progress", "task"), "in_progress")
        
        # Invalid statuses
        self.assertIsNone(Validators.validate_status("invalid", "task"))
        self.assertIsNone(Validators.validate_status("", "task"))


class TestSearchUtils(unittest.TestCase):
    """Test cases for the SearchUtils class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user1 = User("John Doe", "john@example.com")
        self.user2 = User("Jane Smith", "jane@example.com")
        self.users = [self.user1, self.user2]
        
        self.project1 = Project("Web App", "A web application")
        self.project2 = Project("Mobile App", "A mobile application")
        self.projects = [self.project1, self.project2]
        
        self.task1 = Task("Setup Database", "Configure database")
        self.task2 = Task("Create API", "Build REST API")
        self.tasks = [self.task1, self.task2]
    
    def test_find_user_by_name(self):
        """Test finding user by name."""
        # Case sensitive search
        user = SearchUtils.find_user_by_name(self.users, "John Doe")
        self.assertEqual(user, self.user1)
        
        # Case insensitive search
        user = SearchUtils.find_user_by_name(self.users, "john doe")
        self.assertEqual(user, self.user1)
        
        # Non-existent user
        user = SearchUtils.find_user_by_name(self.users, "Non-existent")
        self.assertIsNone(user)
    
    def test_find_user_by_email(self):
        """Test finding user by email."""
        # Case sensitive search
        user = SearchUtils.find_user_by_email(self.users, "john@example.com")
        self.assertEqual(user, self.user1)
        
        # Case insensitive search
        user = SearchUtils.find_user_by_email(self.users, "JOHN@EXAMPLE.COM")
        self.assertEqual(user, self.user1)
        
        # Non-existent user
        user = SearchUtils.find_user_by_email(self.users, "nonexistent@example.com")
        self.assertIsNone(user)
    
    def test_find_project_by_title(self):
        """Test finding project by title."""
        # Case sensitive search
        project = SearchUtils.find_project_by_title(self.projects, "Web App")
        self.assertEqual(project, self.project1)
        
        # Case insensitive search
        project = SearchUtils.find_project_by_title(self.projects, "web app")
        self.assertEqual(project, self.project1)
        
        # Non-existent project
        project = SearchUtils.find_project_by_title(self.projects, "Non-existent")
        self.assertIsNone(project)
    
    def test_find_task_by_title(self):
        """Test finding task by title."""
        # Case sensitive search
        task = SearchUtils.find_task_by_title(self.tasks, "Setup Database")
        self.assertEqual(task, self.task1)
        
        # Case insensitive search
        task = SearchUtils.find_task_by_title(self.tasks, "setup database")
        self.assertEqual(task, self.task1)
        
        # Non-existent task
        task = SearchUtils.find_task_by_title(self.tasks, "Non-existent")
        self.assertIsNone(task)
    
    def test_filter_projects_by_user(self):
        """Test filtering projects by user."""
        # Assign project to user
        self.project1.assign_user(self.user1)
        
        # Filter projects
        user_projects = SearchUtils.filter_projects_by_user(self.projects, self.user1)
        self.assertEqual(len(user_projects), 1)
        self.assertEqual(user_projects[0], self.project1)
        
        # Filter for user with no projects
        user_projects = SearchUtils.filter_projects_by_user(self.projects, self.user2)
        self.assertEqual(len(user_projects), 0)
    
    def test_filter_tasks_by_project(self):
        """Test filtering tasks by project."""
        # Assign task to project
        self.task1.set_project(self.project1)
        
        # Filter tasks
        project_tasks = SearchUtils.filter_tasks_by_project(self.tasks, self.project1)
        self.assertEqual(len(project_tasks), 1)
        self.assertEqual(project_tasks[0], self.task1)
        
        # Filter for project with no tasks
        project_tasks = SearchUtils.filter_tasks_by_project(self.tasks, self.project2)
        self.assertEqual(len(project_tasks), 0)
    
    def test_filter_tasks_by_status(self):
        """Test filtering tasks by status."""
        # Set task status
        self.task1.status = TaskStatus.COMPLETED
        
        # Filter tasks
        completed_tasks = SearchUtils.filter_tasks_by_status(self.tasks, TaskStatus.COMPLETED)
        self.assertEqual(len(completed_tasks), 1)
        self.assertEqual(completed_tasks[0], self.task1)
        
        # Filter for different status
        todo_tasks = SearchUtils.filter_tasks_by_status(self.tasks, TaskStatus.TODO)
        self.assertEqual(len(todo_tasks), 1)
        self.assertEqual(todo_tasks[0], self.task2)
    
    def test_filter_projects_by_status(self):
        """Test filtering projects by status."""
        # Set project status
        self.project1.status = ProjectStatus.COMPLETED
        
        # Filter projects
        completed_projects = SearchUtils.filter_projects_by_status(self.projects, ProjectStatus.COMPLETED)
        self.assertEqual(len(completed_projects), 1)
        self.assertEqual(completed_projects[0], self.project1)
        
        # Filter for different status
        not_started_projects = SearchUtils.filter_projects_by_status(self.projects, ProjectStatus.NOT_STARTED)
        self.assertEqual(len(not_started_projects), 1)
        self.assertEqual(not_started_projects[0], self.project2)


class TestCLIIntegration(unittest.TestCase):
    """Integration tests for CLI functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.data_manager = DataManager(self.temp_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_complete_workflow(self):
        """Test a complete workflow from user creation to task completion."""
        # Create user
        user = User("Test User", "test@example.com")
        self.data_manager.save_users([user])
        
        # Create project
        project = Project("Test Project", "Test Description")
        project.assign_user(user)
        self.data_manager.save_projects([project])
        
        # Create task
        task = Task("Test Task", "Test Description")
        task.set_project(project)
        task.add_contributor(user)
        self.data_manager.save_tasks([task])
        
        # Save all data
        success = self.data_manager.save_all([user], [project], [task])
        self.assertTrue(success)
        
        # Load all data
        loaded_users, loaded_projects, loaded_tasks = self.data_manager.load_all()
        
        # Verify data integrity
        self.assertEqual(len(loaded_users), 1)
        self.assertEqual(len(loaded_projects), 1)
        self.assertEqual(len(loaded_tasks), 1)
        
        # Verify relationships
        loaded_project = loaded_projects[0]
        loaded_task = loaded_tasks[0]
        
        self.assertEqual(loaded_project.assigned_user.name, "Test User")
        self.assertEqual(loaded_task.project.title, "Test Project")
        self.assertEqual(len(loaded_task.contributors), 1)
        self.assertEqual(loaded_task.contributors[0].name, "Test User")
        
        # Complete task
        loaded_task.complete()
        loaded_project.update_status_based_on_tasks()
        
        # Verify completion
        self.assertTrue(loaded_task.is_completed)
        self.assertEqual(loaded_project.status, ProjectStatus.COMPLETED)
        
        # Save updated data
        success = self.data_manager.save_all(loaded_users, loaded_projects, loaded_tasks)
        self.assertTrue(success)


if __name__ == '__main__':
    unittest.main()
