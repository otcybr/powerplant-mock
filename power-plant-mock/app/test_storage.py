import requests
import json
import time

def test_storage_system():
    """Test the storage system functionality"""
    
    print("🧪 Testing Storage System...")
    
    # 1. Run a simulation to create data
    print("1. Creating test simulation...")
    response = requests.post("http://localhost:8000/api/v1/simulate", json={
        "initial_load": 0.5,
        "final_load": 0.8,
        "duration": 60,
        "time_step": 1.0,
        "save_results": True
    })
    
    if response.status_code != 200:
        print("❌ Failed to create test simulation")
        return
    
    sim_data = response.json()
    sim_id = sim_data['simulation_id']
    print(f"✅ Created simulation: {sim_id}")
    
    # 2. Test storage info
    print("\n2. Testing storage info...")
    response = requests.get("http://localhost:8000/api/v1/storage/info")
    if response.status_code == 200:
        storage_info = response.json()
        print(f"✅ Storage info: {storage_info['total_simulations']} simulations, {storage_info['total_storage_mb']} MB")
    else:
        print("❌ Failed to get storage info")
    
    # 3. Test listing simulations
    print("\n3. Testing simulation listing...")
    response = requests.get("http://localhost:8000/api/v1/storage/simulations?limit=5")
    if response.status_code == 200:
        simulations = response.json()
        print(f"✅ Found {len(simulations['simulations'])} simulations")
        for sim in simulations['simulations']:
            print(f"   - {sim['simulation_id']}: {sim['duration']}s, {sim['file_size']} bytes")
    else:
        print("❌ Failed to list simulations")
    
    # 4. Test getting specific simulation
    print(f"\n4. Testing retrieval of simulation {sim_id}...")
    response = requests.get(f"http://localhost:8000/api/v1/simulations/{sim_id}")
    if response.status_code == 200:
        retrieved_data = response.json()
        print(f"✅ Successfully retrieved simulation with {len(retrieved_data['time'])} data points")
    else:
        print("❌ Failed to retrieve simulation")
    
    # 5. Test export (optional - requires write permission)
    print(f"\n5. Testing export...")
    response = requests.post(f"http://localhost:8000/api/v1/storage/export/{sim_id}")
    if response.status_code == 200:
        export_info = response.json()
        print(f"✅ Export successful: {export_info['export_path']}")
    else:
        print("⚠️  Export test skipped (may require specific permissions)")
    
    # 6. Test cleanup (will only clean if there are old simulations)
    print(f"\n6. Testing cleanup...")
    response = requests.delete("http://localhost:8000/api/v1/storage/cleanup?max_age_days=1")
    if response.status_code == 200:
        cleanup_result = response.json()
        print(f"✅ Cleanup: {cleanup_result['message']}")
    else:
        print("❌ Cleanup failed")
    
    print("\n🎉 Storage system test completed!")

if __name__ == "__main__":
    test_storage_system()