"""
Unit tests for the Project Management CLI Tool models.
Tests User, Project, and Task classes with their relationships.
"""

import unittest
from datetime import datetime, timedelta
from models import User, Project, Task, ProjectStatus, TaskStatus


class TestUser(unittest.TestCase):
    """Test cases for the User class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User("John Doe", "john@example.com")
    
    def test_user_creation(self):
        """Test user creation with valid data."""
        self.assertEqual(self.user.name, "John Doe")
        self.assertEqual(self.user.email, "john@example.com")
        self.assertIsInstance(self.user.created_at, datetime)
        self.assertGreater(self.user.id, 0)
    
    def test_user_name_validation(self):
        """Test user name validation."""
        with self.assertRaises(ValueError):
            User("", "test@example.com")
        
        with self.assertRaises(ValueError):
            User("   ", "test@example.com")
        
        # Test setter
        with self.assertRaises(ValueError):
            self.user.name = ""
    
    def test_user_email_validation(self):
        """Test user email validation."""
        with self.assertRaises(ValueError):
            User("Test User", "")
        
        with self.assertRaises(ValueError):
            User("Test User", "invalid-email")
        
        # Test setter
        with self.assertRaises(ValueError):
            self.user.email = "invalid"
    
    def test_user_projects_management(self):
        """Test user project management."""
        project1 = Project("Test Project 1")
        project2 = Project("Test Project 2")
        
        # Initially no projects
        self.assertEqual(self.user.get_projects_count(), 0)
        
        # Add projects
        self.user.add_project(project1)
        self.user.add_project(project2)
        self.assertEqual(self.user.get_projects_count(), 2)
        
        # Test duplicate addition
        self.user.add_project(project1)
        self.assertEqual(self.user.get_projects_count(), 2)
        
        # Remove project
        self.user.remove_project(project1)
        self.assertEqual(self.user.get_projects_count(), 1)
        
        # Test project retrieval
        found_project = self.user.get_project_by_title("Test Project 2")
        self.assertEqual(found_project, project2)
        
        found_project = self.user.get_project_by_title("Non-existent")
        self.assertIsNone(found_project)
    
    def test_user_string_representation(self):
        """Test user string representation."""
        str_repr = str(self.user)
        self.assertIn("John Doe", str_repr)
        self.assertIn("john@example.com", str_repr)
    
    def test_user_to_dict(self):
        """Test user to dictionary conversion."""
        project = Project("Test Project")
        self.user.add_project(project)
        
        user_dict = self.user.to_dict()
        self.assertEqual(user_dict['name'], "John Doe")
        self.assertEqual(user_dict['email'], "john@example.com")
        self.assertEqual(user_dict['id'], self.user.id)
        self.assertIn(project.id, user_dict['project_ids'])
    
    def test_user_from_dict(self):
        """Test user creation from dictionary."""
        user_data = {
            'id': 1,
            'name': 'Jane Doe',
            'email': 'jane@example.com',
            'created_at': datetime.now().isoformat(),
            'project_ids': []
        }
        
        user = User.from_dict(user_data)
        self.assertEqual(user.name, "Jane Doe")
        self.assertEqual(user.email, "jane@example.com")
        self.assertEqual(user.id, 1)


class TestProject(unittest.TestCase):
    """Test cases for the Project class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.project = Project("Test Project", "A test project", datetime.now() + timedelta(days=30))
        self.user = User("Test User", "test@example.com")
    
    def test_project_creation(self):
        """Test project creation with valid data."""
        self.assertEqual(self.project.title, "Test Project")
        self.assertEqual(self.project.description, "A test project")
        self.assertIsInstance(self.project.due_date, datetime)
        self.assertEqual(self.project.status, ProjectStatus.NOT_STARTED)
        self.assertIsInstance(self.project.created_at, datetime)
        self.assertGreater(self.project.id, 0)
    
    def test_project_title_validation(self):
        """Test project title validation."""
        with self.assertRaises(ValueError):
            Project("", "Description")
        
        with self.assertRaises(ValueError):
            Project("   ", "Description")
        
        # Test setter
        with self.assertRaises(ValueError):
            self.project.title = ""
    
    def test_project_user_assignment(self):
        """Test project user assignment."""
        # Initially no assigned user
        self.assertIsNone(self.project.assigned_user)
        
        # Assign user
        self.project.assign_user(self.user)
        self.assertEqual(self.project.assigned_user, self.user)
        self.assertIn(self.project, self.user.projects)
        
        # Unassign user
        self.project.unassign_user()
        self.assertIsNone(self.project.assigned_user)
        self.assertNotIn(self.project, self.user.projects)
    
    def test_project_tasks_management(self):
        """Test project task management."""
        task1 = Task("Task 1")
        task2 = Task("Task 2")
        
        # Initially no tasks
        self.assertEqual(self.project.get_tasks_count(), 0)
        
        # Add tasks
        self.project.add_task(task1)
        self.project.add_task(task2)
        self.assertEqual(self.project.get_tasks_count(), 2)  # Tasks are now assigned to project
        
        # Properly assign tasks
        task1.set_project(self.project)
        task2.set_project(self.project)
        self.assertEqual(self.project.get_tasks_count(), 2)
        
        # Test task retrieval
        found_task = self.project.get_task_by_title("Task 1")
        self.assertEqual(found_task, task1)
        
        found_task = self.project.get_task_by_title("Non-existent")
        self.assertIsNone(found_task)
    
    def test_project_completion_tracking(self):
        """Test project completion tracking."""
        task1 = Task("Task 1")
        task2 = Task("Task 2")
        
        task1.set_project(self.project)
        task2.set_project(self.project)
        
        # Initially no completed tasks
        self.assertEqual(self.project.get_completed_tasks_count(), 0)
        self.assertEqual(self.project.get_completion_percentage(), 0.0)
        
        # Complete one task
        task1.complete()
        self.assertEqual(self.project.get_completed_tasks_count(), 1)
        self.assertEqual(self.project.get_completion_percentage(), 50.0)
        
        # Complete all tasks
        task2.complete()
        self.assertEqual(self.project.get_completed_tasks_count(), 2)
        self.assertEqual(self.project.get_completion_percentage(), 100.0)
    
    def test_project_status_updates(self):
        """Test project status updates based on tasks."""
        task = Task("Test Task")
        task.set_project(self.project)
        
        # Initially not started
        self.assertEqual(self.project.status, ProjectStatus.NOT_STARTED)
        
        # Start task
        task.start()
        self.project.update_status_based_on_tasks()
        self.assertEqual(self.project.status, ProjectStatus.IN_PROGRESS)
        
        # Complete task
        task.complete()
        self.project.update_status_based_on_tasks()
        self.assertEqual(self.project.status, ProjectStatus.COMPLETED)
    
    def test_project_overdue_check(self):
        """Test project overdue checking."""
        # Project with past due date
        past_project = Project("Past Project", due_date=datetime.now() - timedelta(days=1))
        self.assertTrue(past_project.is_overdue)
        
        # Project with future due date
        future_project = Project("Future Project", due_date=datetime.now() + timedelta(days=1))
        self.assertFalse(future_project.is_overdue)
        
        # Completed project should not be overdue
        future_project.status = ProjectStatus.COMPLETED
        self.assertFalse(future_project.is_overdue)
    
    def test_project_string_representation(self):
        """Test project string representation."""
        str_repr = str(self.project)
        self.assertIn("Test Project", str_repr)
    
    def test_project_to_dict(self):
        """Test project to dictionary conversion."""
        self.project.assign_user(self.user)
        
        project_dict = self.project.to_dict()
        self.assertEqual(project_dict['title'], "Test Project")
        self.assertEqual(project_dict['description'], "A test project")
        self.assertEqual(project_dict['status'], ProjectStatus.NOT_STARTED.value)
        self.assertEqual(project_dict['assigned_user_id'], self.user.id)
    
    def test_project_from_dict(self):
        """Test project creation from dictionary."""
        project_data = {
            'id': 1,
            'title': 'Test Project',
            'description': 'Test Description',
            'due_date': (datetime.now() + timedelta(days=30)).isoformat(),
            'status': ProjectStatus.NOT_STARTED.value,
            'created_at': datetime.now().isoformat(),
            'assigned_user_id': None,
            'task_ids': []
        }
        
        project = Project.from_dict(project_data)
        self.assertEqual(project.title, "Test Project")
        self.assertEqual(project.description, "Test Description")
        self.assertEqual(project.status, ProjectStatus.NOT_STARTED)


class TestTask(unittest.TestCase):
    """Test cases for the Task class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.task = Task("Test Task", "A test task")
        self.project = Project("Test Project")
        self.user = User("Test User", "test@example.com")
    
    def test_task_creation(self):
        """Test task creation with valid data."""
        self.assertEqual(self.task.title, "Test Task")
        self.assertEqual(self.task.description, "A test task")
        self.assertEqual(self.task.status, TaskStatus.TODO)
        self.assertIsInstance(self.task.created_at, datetime)
        self.assertIsNone(self.task.completed_at)
        self.assertGreater(self.task.id, 0)
    
    def test_task_title_validation(self):
        """Test task title validation."""
        with self.assertRaises(ValueError):
            Task("", "Description")
        
        with self.assertRaises(ValueError):
            Task("   ", "Description")
        
        # Test setter
        with self.assertRaises(ValueError):
            self.task.title = ""
    
    def test_task_project_assignment(self):
        """Test task project assignment."""
        # Initially no assigned project
        self.assertIsNone(self.task.project)
        
        # Assign project
        self.task.set_project(self.project)
        self.assertEqual(self.task.project, self.project)
        self.assertIn(self.task, self.project.tasks)
        
        # Unassign project
        self.task.unset_project()
        self.assertIsNone(self.task.project)
        self.assertNotIn(self.task, self.project.tasks)
    
    def test_task_contributors_management(self):
        """Test task contributors management."""
        user2 = User("User 2", "user2@example.com")
        
        # Initially no contributors
        self.assertEqual(self.task.get_contributors_count(), 0)
        
        # Add contributors
        self.task.add_contributor(self.user)
        self.task.add_contributor(user2)
        self.assertEqual(self.task.get_contributors_count(), 2)
        
        # Test duplicate addition
        self.task.add_contributor(self.user)
        self.assertEqual(self.task.get_contributors_count(), 2)
        
        # Remove contributor
        self.task.remove_contributor(self.user)
        self.assertEqual(self.task.get_contributors_count(), 1)
    
    def test_task_status_changes(self):
        """Test task status changes."""
        # Initially todo
        self.assertEqual(self.task.status, TaskStatus.TODO)
        self.assertFalse(self.task.is_completed)
        
        # Start task
        self.task.start()
        self.assertEqual(self.task.status, TaskStatus.IN_PROGRESS)
        
        # Complete task
        self.task.complete()
        self.assertEqual(self.task.status, TaskStatus.COMPLETED)
        self.assertTrue(self.task.is_completed)
        self.assertIsNotNone(self.task.completed_at)
        
        # Cancel task
        self.task.cancel()
        self.assertEqual(self.task.status, TaskStatus.CANCELLED)
        self.assertFalse(self.task.is_completed)
        self.assertIsNone(self.task.completed_at)
        
        # Reset task
        self.task.reset()
        self.assertEqual(self.task.status, TaskStatus.TODO)
    
    def test_task_duration_calculation(self):
        """Test task duration calculation."""
        # Initially no duration
        self.assertIsNone(self.task.get_duration())
        
        # Complete task
        self.task.complete()
        duration = self.task.get_duration()
        self.assertIsNotNone(duration)
        self.assertGreater(duration, 0)
    
    def test_task_string_representation(self):
        """Test task string representation."""
        str_repr = str(self.task)
        self.assertIn("Test Task", str_repr)
    
    def test_task_to_dict(self):
        """Test task to dictionary conversion."""
        self.task.set_project(self.project)
        self.task.add_contributor(self.user)
        
        task_dict = self.task.to_dict()
        self.assertEqual(task_dict['title'], "Test Task")
        self.assertEqual(task_dict['description'], "A test task")
        self.assertEqual(task_dict['status'], TaskStatus.TODO.value)
        self.assertEqual(task_dict['project_id'], self.project.id)
        self.assertIn(self.user.id, task_dict['contributor_ids'])
    
    def test_task_from_dict(self):
        """Test task creation from dictionary."""
        task_data = {
            'id': 1,
            'title': 'Test Task',
            'description': 'Test Description',
            'status': TaskStatus.TODO.value,
            'created_at': datetime.now().isoformat(),
            'completed_at': None,
            'project_id': None,
            'contributor_ids': []
        }
        
        task = Task.from_dict(task_data)
        self.assertEqual(task.title, "Test Task")
        self.assertEqual(task.description, "Test Description")
        self.assertEqual(task.status, TaskStatus.TODO)


class TestRelationships(unittest.TestCase):
    """Test cases for relationships between models."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User("Test User", "test@example.com")
        self.project = Project("Test Project")
        self.task = Task("Test Task")
    
    def test_user_project_relationship(self):
        """Test user-project relationship."""
        # Assign project to user
        self.project.assign_user(self.user)
        
        # Check bidirectional relationship
        self.assertEqual(self.project.assigned_user, self.user)
        self.assertIn(self.project, self.user.projects)
        
        # Remove project from user
        self.user.remove_project(self.project)
        self.assertIsNone(self.project.assigned_user)
        self.assertNotIn(self.project, self.user.projects)
    
    def test_project_task_relationship(self):
        """Test project-task relationship."""
        # Assign task to project
        self.task.set_project(self.project)
        
        # Check bidirectional relationship
        self.assertEqual(self.task.project, self.project)
        self.assertIn(self.task, self.project.tasks)
        
        # Remove task from project
        self.project.remove_task(self.task)
        self.assertIsNone(self.task.project)
        self.assertNotIn(self.task, self.project.tasks)
    
    def test_task_contributor_relationship(self):
        """Test task-contributor relationship."""
        # Add user as contributor
        self.task.add_contributor(self.user)
        
        # Check relationship
        self.assertIn(self.user, self.task.contributors)
        
        # Remove contributor
        self.task.remove_contributor(self.user)
        self.assertNotIn(self.user, self.task.contributors)


if __name__ == '__main__':
    unittest.main()
