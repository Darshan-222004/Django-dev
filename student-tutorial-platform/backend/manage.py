#!/usr/bin/env python

"""
====================================================================================================
FILE PURPOSE: DJANGO PROJECT MANAGEMENT SCRIPT
====================================================================================================

WHY THIS FILE EXISTS:
- This is the main command-line utility for your Django project
- It's like the "control panel" of your entire backend application
- You use this file to run the server, create database tables, create admin users, etc.

WHAT IT DOES:
- Acts as a wrapper around Django's built-in management commands
- Allows you to interact with your Django project from the command line
- Sets up the environment needed to run Django commands

COMMON USES:
1. python manage.py runserver          → Start the development server
2. python manage.py makemigrations     → Create database migration files
3. python manage.py migrate            → Apply migrations to database
4. python manage.py createsuperuser    → Create admin user
5. python manage.py shell              → Open Django Python shell

IMPORTANT NOTE:
- This file is automatically created by Django when you start a new project
- You rarely need to modify this file
- It must be in the same directory as your Django apps

====================================================================================================
"""

import os
import sys


def main():
    """
    MAIN FUNCTION - Entry point for all Django management commands
    
    HOW IT WORKS (Step by step):
    1. Sets the settings module environment variable (tells Django where your settings are)
    2. Imports Django's command execution tool
    3. Executes whatever command you typed (like runserver, migrate, etc.)
    4. If Django is not installed, shows a helpful error message
    """
    
    # STEP 1: Tell Django where to find your project settings
    # This points to the settings.py file in the student_platform folder
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_platform.settings')
    
    try:
        # STEP 2: Import Django's command-line tool
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        # If Django is not installed or can't be found, show this helpful error
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    
    # STEP 3: Execute the command you typed in the terminal
    # sys.argv contains the command and its arguments
    # For example: ['manage.py', 'runserver', '8000']
    execute_from_command_line(sys.argv)


# This checks if the script is being run directly (not imported)
if __name__ == '__main__':
    main()
