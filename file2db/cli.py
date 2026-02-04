"""Command-line interface for file2db."""

import sys
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich import box
from rich.panel import Panel

from file2db.core import File2DBEngine
from file2db.utils.config import ConfigManager, ConfigError


console = Console()


def print_error(message: str):
    """Print an error message in red."""
    console.print(f"[bold red]Error:[/bold red] {message}", style="red")


def print_success(message: str):
    """Print a success message in green."""
    console.print(f"[bold green]✓[/bold green] {message}", style="green")


def print_info(message: str):
    """Print an info message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}", style="blue")


def print_warning(message: str):
    """Print a warning message in yellow."""
    console.print(f"[bold yellow]⚠[/bold yellow] {message}", style="yellow")


@click.command()
@click.argument("files", nargs=-1, required=True, type=click.Path(exists=True, path_type=Path))
@click.option(
    "--db",
    "-d",
    required=True,
    help="Name of the database configuration from file2db.ini",
)
@click.option(
    "--table",
    "-t",
    help="Name for the database table (defaults to file name stem)",
)
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True, path_type=Path),
    help="Path to config file (defaults to file2db.ini in current dir or ~/.file2db.ini)",
)
@click.option(
    "--no-normalize",
    is_flag=True,
    default=False,
    help="Don't normalize column names",
)
@click.option(
    "--no-dedup",
    is_flag=True,
    default=False,
    help="Don't drop duplicate rows",
)
@click.option(
    "--chunk-size",
    default=1000,
    type=int,
    help="Number of rows per insert chunk (default: 1000)",
)
@click.option(
    "--if-exists",
    type=click.Choice(["fail", "replace", "append"], case_sensitive=False),
    default="append",
    help="What to do if table exists (default: append)",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Verbose output",
)
def main(
    files: tuple[Path, ...],
    db: str,
    table: Optional[str],
    config: Optional[Path],
    no_normalize: bool,
    no_dedup: bool,
    chunk_size: int,
    if_exists: str,
    verbose: bool,
):
    """
    File2DB - Push CSV files into MySQL databases.

    FILES: One or more CSV files to process
    """
    try:
        # Load configuration
        config_manager = ConfigManager(config_path=config)
        
        if verbose:
            if config_manager.config_path:
                print_info(f"Using config file: {config_manager.config_path}")
            else:
                print_warning("No config file found. Using defaults.")

        # Get database configuration
        try:
            db_config = config_manager.get_database_config(db)
        except ConfigError as e:
            print_error(str(e))
            if config_manager.config_path:
                available = config_manager.list_database_names()
                if available:
                    console.print(f"\nAvailable database configurations: {', '.join(available)}")
            sys.exit(1)

        if verbose:
            print_info(f"Connecting to database: {db_config.name} ({db_config.host}:{db_config.port})")

        # Process files
        results = []
        total_files = len(files)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(f"Processing {total_files} file(s)...", total=total_files)

            for file_path in files:
                if verbose:
                    console.print(f"\n[bold cyan]Processing:[/bold cyan] {file_path.name}")

                try:
                    # Create engine
                    engine = File2DBEngine(
                        db_config=db_config,
                        normalize_columns=not no_normalize,
                        drop_duplicates=not no_dedup,
                        chunk_size=chunk_size,
                        if_exists=if_exists,
                    )

                    # Process file
                    result = engine.process_file(file_path, table_name=table)

                    results.append(result)
                    progress.update(task, advance=1)

                    if verbose:
                        print_success(
                            f"Inserted {result['rows_inserted']} rows into table '{result['table']}'"
                        )

                except Exception as e:
                    print_error(f"Failed to process {file_path.name}: {str(e)}")
                    if verbose:
                        import traceback
                        console.print(traceback.format_exc(), style="red")
                    progress.update(task, advance=1)
                    continue

        # Print summary
        console.print("\n")
        summary_table = Table(title="Processing Summary", box=box.ROUNDED, show_header=True)
        summary_table.add_column("File", style="cyan")
        summary_table.add_column("Table", style="magenta")
        summary_table.add_column("Rows", justify="right", style="green")
        summary_table.add_column("Columns", justify="right", style="blue")
        summary_table.add_column("Duplicates Dropped", justify="right", style="yellow")

        total_rows = 0
        for result in results:
            summary_table.add_row(
                Path(result["file"]).name,
                result["table"],
                str(result["rows_inserted"]),
                str(result["columns"]),
                str(result["duplicates_dropped"]),
            )
            total_rows += result["rows_inserted"]

        console.print(summary_table)

        # Print totals
        console.print(f"\n[bold green]Total:[/bold green] {total_rows} rows inserted from {len(results)} file(s)")

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        if verbose:
            import traceback
            console.print(traceback.format_exc(), style="red")
        sys.exit(1)


if __name__ == "__main__":
    main()
