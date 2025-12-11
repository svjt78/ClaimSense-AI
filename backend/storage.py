import json
from pathlib import Path
from context import ClaimContext
from typing import Optional
from datetime import datetime


class JSONStorage:
    """
    Flat-file JSON storage for claim runs.
    No database, no indexing - just save/load JSON files.
    """

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.runs_dir = self.data_dir / "runs"
        self.samples_dir = self.data_dir / "samples"

        # Create directories if they don't exist
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.samples_dir.mkdir(parents=True, exist_ok=True)

    def save_run(self, ctx: ClaimContext) -> str:
        """
        Save a claim run to JSON file.

        Args:
            ctx: ClaimContext to save

        Returns:
            File path where run was saved
        """
        run_id = ctx.run_id or "unknown"
        filename = f"{run_id}.json"
        filepath = self.runs_dir / filename

        # Convert context to dict (Pydantic model_dump)
        data = ctx.model_dump(mode='json')

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)

        return str(filepath)

    def load_run(self, run_id: str) -> Optional[ClaimContext]:
        """
        Load a saved claim run.

        Args:
            run_id: Run ID to load

        Returns:
            ClaimContext or None if not found
        """
        filepath = self.runs_dir / f"{run_id}.json"

        if not filepath.exists():
            return None

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return ClaimContext(**data)

    def list_runs(self, limit: int = 100) -> list[dict]:
        """
        List recent runs (metadata only).

        Args:
            limit: Max number of runs to return

        Returns:
            List of run metadata dicts
        """
        runs = []
        for filepath in sorted(self.runs_dir.glob("*.json"), reverse=True)[:limit]:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                runs.append({
                    "run_id": data.get("run_id"),
                    "created_at": data.get("created_at"),
                    "complexity": data.get("triage", {}).get("complexity") if data.get("triage") else None,
                })
        return runs


class RuleStorage:
    """
    Storage for rule configurations.
    Follows the same pattern as JSONStorage for consistency.
    """

    def __init__(self, config_dir: str = "config"):
        """
        Initialize rule storage.

        Args:
            config_dir: Directory where configuration files are stored
        """
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.config_dir / "metric_rules.json"
        self.backup_dir = self.config_dir / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def load_rules(self) -> Optional[dict]:
        """
        Load rule configuration from JSON.

        Returns:
            Dictionary with rule configuration, or None if file doesn't exist
        """
        if not self.config_path.exists():
            return None

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        except Exception as e:
            print(f"Error loading rules from {self.config_path}: {e}")
            return None

    def save_rules(self, config: dict) -> str:
        """
        Save rule configuration to JSON.

        Args:
            config: Rule configuration dictionary (or Pydantic model dump)

        Returns:
            File path where configuration was saved
        """
        # If it's a Pydantic model, convert to dict
        if hasattr(config, 'model_dump'):
            data = config.model_dump(mode='json')
        else:
            data = config

        # Update last_updated timestamp
        data['last_updated'] = datetime.utcnow().isoformat() + "Z"

        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        return str(self.config_path)

    def backup_rules(self) -> Optional[str]:
        """
        Create a timestamped backup of the current configuration.

        Returns:
            Path to backup file, or None if no config exists
        """
        if not self.config_path.exists():
            return None

        try:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"metric_rules_backup_{timestamp}.json"
            backup_path = self.backup_dir / backup_filename

            # Copy current config to backup
            import shutil
            shutil.copy(self.config_path, backup_path)

            return str(backup_path)
        except Exception as e:
            print(f"Error creating backup: {e}")
            return None

    def list_backups(self, limit: int = 10) -> list[dict]:
        """
        List available backup files.

        Args:
            limit: Maximum number of backups to return

        Returns:
            List of backup metadata dictionaries
        """
        backups = []
        for filepath in sorted(self.backup_dir.glob("metric_rules_backup_*.json"), reverse=True)[:limit]:
            try:
                stat = filepath.stat()
                backups.append({
                    "filename": filepath.name,
                    "path": str(filepath),
                    "size_bytes": stat.st_size,
                    "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
            except Exception:
                continue
        return backups

    def restore_backup(self, backup_filename: str) -> bool:
        """
        Restore a configuration from a backup file.

        Args:
            backup_filename: Name of the backup file to restore

        Returns:
            True if restore successful, False otherwise
        """
        backup_path = self.backup_dir / backup_filename

        if not backup_path.exists():
            print(f"Backup file not found: {backup_filename}")
            return False

        try:
            # Create backup of current config before restoring
            self.backup_rules()

            # Restore from backup
            import shutil
            shutil.copy(backup_path, self.config_path)

            return True
        except Exception as e:
            print(f"Error restoring backup: {e}")
            return False
