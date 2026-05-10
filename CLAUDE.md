# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**estoque-unopar** is an academic stock management system for e-commerce developed as part of the Integrated ADS Project (Projeto Integrado de ADS at UNOPAR). The system manages product registration, stock updates, location tracking, inventory reports, and models use cases and logical behavior (truth tables).

**Primary Language:** Python (Django-based web application, based on .gitignore patterns)

## Language Conventions

**Code identifiers must be in English. Documentation may be in Portuguese.**

- **English (mandatory):** file names, directory names, module names, package names, class names, function names, method names, variable names, parameter names, constants, database table names, column names, URL paths, environment variable names, settings keys, app labels, migration names, branch names, commit subjects, test names, fixture names.
- **Portuguese (allowed):** docstrings, inline comments (when necessary), Markdown documentation, user-facing strings (UI labels, error messages shown to end users), `verbose_name` / `help_text` in Django models, README content, ADRs.
- Bounded contexts use English domain terms: `product`, `stock`, `location`, `report` — not `produto`, `estoque`, `localizacao`, `relatorio`.
- Existing identifiers in Portuguese must be renamed before merge. No mixed-language identifiers (e.g., `produto_repository` is wrong; `product_repository` is correct).

## Expected Structure

Once developed, the project should contain:

- **Backend/Core Logic:** Django application with models for products, stock, locations, and orders
- **Database:** SQLite for development (configured in .gitignore); migrations managed through Django
- **API Layer:** REST endpoints for inventory management operations
- **Reports Module:** Tools for generating inventory reports and analytics
- **Use Case Models:** Documentation and implementation of business logic (product registration, stock updates, location tracking, etc.)

## Development Setup

When setting up the development environment:

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies (once requirements.txt is created)
pip install -r requirements.txt

# Run database migrations
python manage.py migrate

# Create a superuser for admin access
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

## Common Development Commands

(These commands will be relevant once the Django project structure is initialized.)

```bash
# Run tests
python manage.py test

# Run a specific test module/class
python manage.py test app_name.tests.TestClassName

# Make database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Access Django shell for testing models
python manage.py shell

# Collect static files (for production)
python manage.py collectstatic

# Check code style/linting
ruff check .
mypy .
```

## Key Features to Implement

Based on the project description, prioritize these core features:

1. **Product Registration:** Model for products with details, categories, and pricing
2. **Stock Management:** Track inventory levels, updates, and movements
3. **Location Tracking:** System for tracking product locations in warehouse/storage
4. **Reporting:** Generate inventory reports, stock status, and analytics
5. **Use Case Modeling:** Implement documented use cases for core business operations
6. **Admin Interface:** Leverage Django admin for management operations

## Architecture Notes

- **Django Apps:** Create separate apps for distinct domains (e.g., `products`, `inventory`, `reports`, `locations`)
- **Models:** Define clear relationships between Product, Stock, Location, and Order models
- **API Design:** Follow RESTful principles for API endpoints
- **Business Logic:** Keep business rules in service layers, separate from views/serializers
- **Testing:** Write tests for models, views, and API endpoints alongside development

## Database

- Development uses SQLite (db.sqlite3) - managed by Django
- Migrations are version-controlled in the application
- When adding models or modifying existing ones, create migrations with `python manage.py makemigrations`

## IDE Configuration

The project uses PyCharm (evidenced by .idea/ directory). Ensure:
- Python interpreter is set to the virtual environment
- Mark `venv` directory as excluded from indexing
- Django project support is enabled in settings

## Additional Resources

- `.gitignore` indicates support for multiple Python tools: pytest, coverage, mypy, ruff
- Consider setting up pre-commit hooks for linting and type checking before commits
- Document all API endpoints and use cases as they are implemented
