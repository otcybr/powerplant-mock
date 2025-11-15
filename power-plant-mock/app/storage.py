import json
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List

class JSONStorage:
    """
    Simple JSON-based storage system for simulation data
    Provides persistent storage without external databases
    """
    
    def __init__(self, base_path: str = "/data/simulations"):
        self.base_path = base_path
        self._ensure_storage_directory()
    
    def _ensure_storage_directory(self):
        """Create storage directory if it doesn't exist"""
        os.makedirs(self.base_path, exist_ok=True)
    
    def _get_file_path(self, simulation_id: str) -> str:
        """Get full file path for a simulation ID"""
        return os.path.join(self.base_path, f"{simulation_id}.json")
    
    def _get_metadata_path(self) -> str:
        """Get path for storage metadata file"""
        return os.path.join(self.base_path, "_metadata.json")
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load storage metadata"""
        metadata_path = self._get_metadata_path()
        if os.path.exists(metadata_path):
            try:
                with open(metadata_path, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {
            "total_simulations": 0,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }
    
    def _save_metadata(self, metadata: Dict[str, Any]):
        """Save storage metadata"""
        metadata_path = self._get_metadata_path()
        try:
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
        except IOError:
            pass
    
    def save_simulation(self, simulation_data: Dict[str, Any]) -> str:
        """
        Save simulation data and return simulation ID
        """
        # Generate unique simulation ID
        simulation_id = f"sim_{uuid.uuid4().hex[:8]}"
        simulation_data['simulation_id'] = simulation_id
        simulation_data['created_at'] = datetime.now().isoformat()
        simulation_data['file_size'] = 0  # Will be updated after saving
        
        file_path = self._get_file_path(simulation_id)
        
        try:
            # Save simulation data
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(simulation_data, f, indent=2, ensure_ascii=False)
            
            # Update file size
            file_size = os.path.getsize(file_path)
            simulation_data['file_size'] = file_size
            
            # Update metadata
            metadata = self._load_metadata()
            metadata['total_simulations'] += 1
            metadata['last_updated'] = datetime.now().isoformat()
            self._save_metadata(metadata)
            
            print(f"✅ Simulation saved: {simulation_id} ({file_size} bytes)")
            return simulation_id
            
        except Exception as e:
            print(f"❌ Error saving simulation: {e}")
            raise
    
    def load_simulation(self, simulation_id: str) -> Optional[Dict[str, Any]]:
        """
        Load simulation data by ID
        """
        file_path = self._get_file_path(simulation_id)
        
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
            
        except (json.JSONDecodeError, IOError) as e:
            print(f"❌ Error loading simulation {simulation_id}: {e}")
            return None
    
    def list_simulations(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """
        List all saved simulations with pagination
        """
        simulations = []
        
        try:
            # Get all JSON files in storage directory
            json_files = [f for f in os.listdir(self.base_path) 
                         if f.endswith('.json') and not f.startswith('_')]
            
            # Sort by creation time (newest first)
            json_files.sort(key=lambda x: os.path.getctime(os.path.join(self.base_path, x)), 
                          reverse=True)
            
            # Apply pagination
            paginated_files = json_files[offset:offset + limit]
            
            for filename in paginated_files:
                sim_id = filename[:-5]  # Remove .json extension
                file_path = self._get_file_path(sim_id)
                
                try:
                    # Load basic info without loading entire file
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    simulations.append({
                        'simulation_id': sim_id,
                        'created_at': data.get('created_at', 'Unknown'),
                        'duration': len(data.get('time', [])),
                        'initial_load': data.get('load_profile', [0])[0] if data.get('load_profile') else 0,
                        'final_load': data.get('load_profile', [0])[-1] if data.get('load_profile') else 0,
                        'file_size': data.get('file_size', 0),
                        'metrics': data.get('metrics', {})
                    })
                    
                except (json.JSONDecodeError, IOError, KeyError):
                    # Skip corrupted files
                    continue
                    
        except OSError as e:
            print(f"❌ Error listing simulations: {e}")
        
        return simulations
    
    def delete_simulation(self, simulation_id: str) -> bool:
        """
        Delete simulation data
        """
        file_path = self._get_file_path(simulation_id)
        
        if not os.path.exists(file_path):
            return False
        
        try:
            os.remove(file_path)
            
            # Update metadata
            metadata = self._load_metadata()
            metadata['total_simulations'] = max(0, metadata.get('total_simulations', 1) - 1)
            metadata['last_updated'] = datetime.now().isoformat()
            self._save_metadata(metadata)
            
            print(f"✅ Simulation deleted: {simulation_id}")
            return True
            
        except OSError as e:
            print(f"❌ Error deleting simulation {simulation_id}: {e}")
            return False
    
    def get_storage_info(self) -> Dict[str, Any]:
        """
        Get storage system information
        """
        metadata = self._load_metadata()
        
        try:
            # Calculate total storage usage
            total_size = 0
            simulation_count = 0
            
            for filename in os.listdir(self.base_path):
                if filename.endswith('.json') and not filename.startswith('_'):
                    file_path = os.path.join(self.base_path, filename)
                    total_size += os.path.getsize(file_path)
                    simulation_count += 1
            
            return {
                "total_simulations": simulation_count,
                "total_storage_bytes": total_size,
                "total_storage_mb": round(total_size / (1024 * 1024), 2),
                "storage_path": self.base_path,
                "created_at": metadata.get('created_at'),
                "last_updated": metadata.get('last_updated')
            }
            
        except OSError:
            return {
                "total_simulations": 0,
                "total_storage_bytes": 0,
                "total_storage_mb": 0,
                "storage_path": self.base_path,
                "created_at": metadata.get('created_at'),
                "last_updated": metadata.get('last_updated'),
                "error": "Could not calculate storage usage"
            }

# Global storage instance
storage = JSONStorage()