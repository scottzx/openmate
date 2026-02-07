"""CLI for OpenMate daemon control."""

import sys

import click

from openmate.daemon.process import Daemon


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """OpenMate - Claude-based task scheduler."""
    pass


@cli.command()
@click.option(
    "--foreground", is_flag=True, help="Run in foreground (don't daemonize)"
)
def start(foreground):
    """Start the OpenMate daemon."""
    if foreground:
        click.echo("Starting OpenMate in foreground mode...")
        # In foreground mode, we'd start the scheduler directly
        click.echo("Foreground mode not yet implemented")
        sys.exit(1)
    else:
        daemon = Daemon()
        daemon.start()


@cli.command()
def stop():
    """Stop the OpenMate daemon."""
    daemon = Daemon()
    daemon.stop()


@cli.command()
def restart():
    """Restart the OpenMate daemon."""
    daemon = Daemon()
    daemon.restart()


@cli.command()
def status():
    """Show daemon status."""
    daemon = Daemon()
    daemon.status()


if __name__ == "__main__":
    cli()
