# Project Management CLI Tool

A comprehensive Python-based Command-Line Interface (CLI) application for managing a multi-user project tracker system. This tool allows administrators to manage users, projects, and tasks through structured CLI commands with full data persistence and relationship management.

## Features

- **User Management**: Create and manage users with email validation
- **Project Management**: Create projects with descriptions, due dates, and user assignments
- **Task Management**: Create tasks with project assignments and contributor management
- **Data Persistence**: JSON-based file I/O for data storage and retrieval
- **Rich CLI Interface**: Beautiful command-line interface with colored output and tables
- **Relationship Management**: Proper one-to-many and many-to-many relationships
- **Status Tracking**: Track project and task completion status
- **Search and Filtering**: Find users, projects, and tasks by various criteria
- **Statistics**: View system-wide statistics and completion rates

## Project Structure

```
├── main.py                 # CLI entry point
├── models/                 # Data models
│   ├── __init__.py
│   ├── user.py            # User and Person classes
│   ├── project.py         # Project class
│   └── task.py            # Task class
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── data_manager.py    # Data persistence
│   └── cli_utils.py      # CLI utilities and formatting
├── tests/                 # Unit tests
│   ├── __init__.py
│   ├── test_models.py     # Model tests
│   └── test_cli.py        # CLI and utility tests
├── data/                  # Data storage directory
│   ├── users.json         # User data
│   ├── projects.json      # Project data
│   └── tasks.json         # Task data
└── requirements.txt       # External dependencies
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd project-management-cli-tool
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**:
   ```bash
   python main.py --help
   ```

## Usage

### Basic Commands

#### User Management

**Add a new user**:
```bash
python main.py add-user --name "John Doe" --email "john@example.com"
```

**List all users**:
```bash
python main.py list-users
```

#### Project Management

**Add a new project**:
```bash
python main.py add-project --title "Web Application" --description "A modern web app" --user "John Doe" --due-date "2024-12-31"
```

**List all projects**:
```bash
python main.py list-projects
```

**List projects for a specific user**:
```bash
python main.py list-projects --user "John Doe"
```

**Assign a project to a user**:
```bash
python main.py assign-project --project "Web Application" --user "John Doe"
```

**Show project details**:
```bash
python main.py show-project --title "Web Application"
```

#### Task Management

**Add a new task**:
```bash
python main.py add-task --title "Setup Database" --description "Configure PostgreSQL database" --project "Web Application" --contributors "John Doe,Jane Smith"
```

**List all tasks**:
```bash
python main.py list-tasks
```

**List tasks for a specific project**:
```bash
python main.py list-tasks --project "Web Application"
```

**List tasks by status**:
```bash
python main.py list-tasks --status "completed"
```

**Complete a task**:
```bash
python main.py complete-task --title "Setup Database"
```

**Show task details**:
```bash
python main.py show-task --title "Setup Database"
```

#### System Information

**Show system statistics**:
```bash
python main.py show-stats
```

### Command Reference

| Command | Description | Required Arguments | Optional Arguments |
|---------|-------------|-------------------|-------------------|
| `add-user` | Add a new user | `--name`, `--email` | - |
| `list-users` | List all users | - | - |
| `add-project` | Add a new project | `--title` | `--description`, `--user`, `--due-date` |
| `list-projects` | List projects | - | `--user` |
| `add-task` | Add a new task | `--title` | `--description`, `--project`, `--contributors` |
| `list-tasks` | List tasks | - | `--project`, `--status` |
| `complete-task` | Mark task as completed | `--title` | - |
| `assign-project` | Assign project to user | `--project`, `--user` | - |
| `show-project` | Show project details | `--title` | - |
| `show-task` | Show task details | `--title` | - |
| `show-stats` | Show system statistics | - | - |

### Status Values

**Task Statuses**:
- `todo` - Task not started
- `in_progress` - Task in progress
- `completed` - Task completed
- `cancelled` - Task cancelled

**Project Statuses**:
- `not_started` - Project not started
- `in_progress` - Project in progress
- `completed` - Project completed
- `on_hold` - Project on hold

### Date Formats

Supported date formats:
- `YYYY-MM-DD` (e.g., `2024-12-31`)
- `MM/DD/YYYY` (e.g., `12/31/2024`)
- `DD/MM/YYYY` (e.g., `31/12/2024`)
- `YYYY-MM-DD HH:MM` (e.g., `2024-12-31 14:30`)
- `MM/DD/YYYY HH:MM` (e.g., `12/31/2024 14:30`)

## Data Model

### Relationships

- **User → Projects**: One-to-many (a user can have multiple projects)
- **Project → Tasks**: One-to-many (a project can have multiple tasks)
- **Task → Contributors**: Many-to-many (a task can have multiple contributors)

### Data Persistence

All data is stored in JSON files in the `data/` directory:
- `users.json` - User information and project assignments
- `projects.json` - Project information and task assignments
- `tasks.json` - Task information and contributor assignments

The system automatically rebuilds relationships when loading data from files.

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or run specific test files:

```bash
python -m pytest tests/test_models.py
python -m pytest tests/test_cli.py
```

### Test Coverage

The test suite covers:
- Model creation and validation
- Relationship management
- Data persistence (save/load)
- CLI utilities and validation
- Search and filtering functionality
- Complete workflow integration

## Development

### Adding New Features

1. **Models**: Add new classes in the `models/` directory
2. **Utilities**: Add helper functions in the `utils/` directory
3. **CLI Commands**: Add new subcommands in `main.py`
4. **Tests**: Add corresponding tests in the `tests/` directory

### Code Structure

- **Models**: Use proper OOP with inheritance, encapsulation, and relationships
- **CLI**: Use argparse for command-line interface with subcommands
- **Data**: Use JSON for persistence with proper error handling
- **Utilities**: Separate concerns with dedicated utility classes

## Dependencies

- **rich**: For beautiful CLI output and formatting
- **tabulate**: For table formatting (optional, can use rich tables)

## Known Issues

- Large datasets may have performance issues with JSON serialization
- Concurrent access to data files is not supported
- Date validation could be more robust

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
1. Check the test suite for usage examples
2. Review the command reference above
3. Create an issue in the repository

---

**Note**: This tool is designed for educational purposes and demonstrates proper Python OOP, CLI development, and data persistence techniques.
