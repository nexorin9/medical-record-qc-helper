"""
Main Entry Point for Medical Record QC Helper

This module provides the main() function for running the application.
"""

from .cli import CLI


def main():
    """Main entry point for the application."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()