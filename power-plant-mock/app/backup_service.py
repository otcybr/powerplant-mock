import json
import os
from datetime import datetime
from typing import Dict, Any

class BackupService:
    def __init__(self, backup_path: str = "/app/config/backups"):
        self.backup_path = backup_path
        os.makedirs(backup_path, exist_ok=True)
    
    def create_backup(self, models: Dict[str, Any]) -> str:
        """Create a backup of all model parameters"""
        backup_data = {
            "backup_timestamp": datetime.now().isoformat(),
            "models": {},
            "metadata": {
                "total_models": len(models),
                "api_version": "4.0.0"
            }
        }
        
        for model_name, model in models.items():
            backup_data["models"][model_name] = {
                "parameters": model.get_parameters(),
                "model_info": model.get_model_info()
            }
        
        # Save with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"model_backup_{timestamp}.json"
        filepath = os.path.join(self.backup_path, filename)
        
        with open(filepath, 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        print(f"✅ Backup created: {filename}")
        return filename
    
    def restore_backup(self, backup_file: str, models: Dict[str, Any]):
        """Restore models from backup file"""
        filepath = os.path.join(self.backup_path, backup_file)
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Backup file {backup_file} not found")
        
        with open(filepath, 'r') as f:
            backup_data = json.load(f)
        
        restored_count = 0
        for model_name, model_data in backup_data["models"].items():
            if model_name in models:
                models[model_name].set_parameters(**model_data["parameters"])
                restored_count += 1
                print(f"✅ Restored {model_name}")
        
        print(f"🎯 Restored {restored_count} models from backup")
        return restored_count
    
    def list_backups(self) -> list:
        """List all available backups"""
        backups = []
        for filename in os.listdir(self.backup_path):
            if filename.startswith("model_backup_") and filename.endswith(".json"):
                filepath = os.path.join(self.backup_path, filename)
                created_time = datetime.fromtimestamp(os.path.getctime(filepath))
                backups.append({
                    "filename": filename,
                    "created": created_time.isoformat(),
                    "size_kb": round(os.path.getsize(filepath) / 1024, 2)
                })
        
        return sorted(backups, key=lambda x: x["created"], reverse=True)

# Global backup service
backup_service = BackupService()