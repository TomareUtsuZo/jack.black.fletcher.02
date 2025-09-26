# Jack Black Fletcher - Naval Warfare Simulation

A turn-based naval warfare simulation featuring realistic naval units, real-time position tracking with nautical miles, day/night cycle effects on detection, fuel consumption, and combat with range-based damage calculations.

## Features

- **Naval Units**: Destroyers, cruisers, battleships, carriers with realistic attributes
- **Real-time Position Tracking**: Uses nautical miles for game units (1 unit = 1 nautical mile)
- **Environmental Effects**: Day/night cycle affects detection ranges using astronomical calculations
- **Resource Management**: Fuel consumption and resource tracking
- **Combat System**: Range-based damage calculations between naval units
- **Lifecycle Management**: Units progress from operating → sinking → sunk states
- **Web Interface**: Flask-based REST API with React frontend (planned)

## Quick Start

### Prerequisites

- Python 3.8.1 or higher
- [UV](https://github.com/astral-sh/uv) - Fast Python package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd jack.black.fletcher.02
   ```

2. **Set up UV Virtual Environment**
   ```bash
   # Create virtual environment
   uv venv --clear

   # Install dependencies
   uv sync
   ```

3. **Verify Installation**
   ```bash
   # Check Python version in venv
   uv run python --version

   # Test dependencies
   uv run python -c "import astral; print('astral version:', astral.__version__)"
   ```

### Daily Development Workflow

#### Preferred: Using UV Run (Always use this!)
```bash
# Run any Python command in the virtual environment
uv run python --version
uv run python -m pytest
uv run python src/backend/app.py
uv run black src/
uv run flake8 src/
```

#### Alternative: Manual Activation
```powershell
# PowerShell activation
.venv\Scripts\Activate.ps1

# Your prompt shows (.venv)
(.venv) PS > python --version

# Deactivate when done
deactivate
```

### Project Structure

```
src/
├── backend/
│   ├── app.py                    # Flask web server (planned)
│   ├── models/
│   │   ├── common/              # Shared utilities
│   │   │   ├── geometry/        # Position, Bearing, NauticalMiles, Vincenty
│   │   │   └── time/           # GameTime, DayNightCycle
│   │   ├── game/               # Game orchestration (planned)
│   │   │   ├── scenarios/      # Test scenarios
│   │   │   ├── unit_manager.py # Unit lifecycle management
│   │   │   └── time_controller.py # Time progression
│   │   └── units/              # Naval unit system
│   │       ├── unit.py         # Core Unit class
│   │       ├── unit_interface.py # Unit contract
│   │       └── types/          # UnitType enum
│   └── services/               # Business logic
│       ├── game_service.py     # Game operations
│       └── unit_factory.py     # Unit creation
└── frontend/                   # React/TypeScript UI (planned)
```

### Dependencies

#### Core Dependencies
- **astral** (>=3.2): Astronomical calculations for day/night cycle
- **flask** (>=2.0.0): Web framework for REST API
- **flask-cors** (>=4.0.0): CORS support for web interface

#### Development Dependencies
- **pytest** (>=7.0.0): Testing framework
- **black** (>=23.0.0): Code formatter
- **flake8** (>=6.0.0): Linting tool

### Development Commands

```bash
# Install new dependencies
uv add requests
uv add --dev mypy

# Update all dependencies
uv sync

# Run tests
uv run python -m pytest

# Format code
uv run black src/

# Lint code
uv run flake8 src/

# Clean and reinstall
uv venv --clear
uv sync
```

### Key Design Principles

- **Self-Documenting Code**: Descriptive variable/method names
- **Single Responsibility**: Each class/method has one clear purpose
- **Dependency Injection**: Pass dependencies explicitly
- **Immutable State**: Use dataclasses for attributes
- **Clear Interfaces**: Define contracts with abstract base classes
- **Test-Driven**: Write tests alongside implementation
- **Incremental Progress**: Build working features end-to-end

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Run `uv run python -m pytest` and `uv run black src/`
5. Submit a pull request

### License

[Add license information here]