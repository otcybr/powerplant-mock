import requests
import json
import time
import matplotlib.pyplot as plt
import numpy as np

# API configuration
BASE_URL = "http://localhost:8000"

def test_health():
    """Test basic API health"""
    print("🧪 Testing API Health...")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✅ API is healthy")
        return True
    else:
        print("❌ API health check failed")
        return False

def test_models():
    """Test model endpoints"""
    print("\n🧪 Testing Models...")
    
    # List all models
    response = requests.get(f"{BASE_URL}/api/v1/models")
    if response.status_code == 200:
        models = response.json()
        print(f"✅ Found {len(models)} models:")
        for name, info in models.items():
            print(f"   - {name}: {info['description']}")
        return models
    else:
        print("❌ Failed to get models")
        return None

def test_parameter_changes():
    """Test parameter modification"""
    print("\n🧪 Testing Parameter Changes...")
    
    # Get current pressure parameters
    response = requests.get(f"{BASE_URL}/api/v1/models/pressure")
    if response.status_code == 200:
        original_params = response.json()['parameters']
        print(f"📊 Original C1: {original_params.get('C1', 'N/A')}")
    
    # Change pressure model parameter
    new_params = {"C1": 300.0, "beta": 1.2}
    response = requests.put(
        f"{BASE_URL}/api/v1/models/pressure/parameters",
        json={"parameters": new_params}
    )
    
    if response.status_code == 200:
        print("✅ Pressure parameters updated")
        updated = response.json()['model_info']['parameters']
        print(f"📊 Updated C1: {updated.get('C1', 'N/A')}")
        return True
    else:
        print("❌ Failed to update parameters")
        return False

def test_backup_system():
    """Test backup and restore functionality"""
    print("\n🧪 Testing Backup System...")
    
    # Create backup
    response = requests.post(
        f"{BASE_URL}/api/v1/backup/create",
        json={"description": "Test backup from Python script"}
    )
    
    if response.status_code == 200:
        backup_info = response.json()
        print(f"✅ Backup created: {backup_info['backup_file']}")
        
        # List backups
        response = requests.get(f"{BASE_URL}/api/v1/backup/list")
        if response.status_code == 200:
            backups = response.json()
            print(f"📁 Total backups: {backups['total_backups']}")
            for backup in backups['backups']:
                print(f"   - {backup['filename']} ({backup['size_kb']} KB)")
            
            return backup_info['backup_file']
    
    print("❌ Backup test failed")
    return None

def test_simulation():
    """Run a simulation test"""
    print("\n🧪 Testing Simulation...")
    
    simulation_data = {
        "initial_load": 0.5,
        "final_load": 0.9,
        "duration": 300,
        "time_step": 1.0,
        "scenario_type": "ramp",
        "initial_temperature": 500.0,
        "include_power_model": True,
        "include_stress_model": True,
        "save_results": True
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/simulate",
        json=simulation_data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Simulation completed: {result['simulation_id']}")
        print(f"📈 Metrics:")
        for key, value in result['metrics'].items():
            print(f"   - {key}: {value}")
        return result
    else:
        print(f"❌ Simulation failed: {response.text}")
        return None

def test_open_loop():
    """Test open-loop response"""
    print("\n🧪 Testing Open-Loop Response...")
    
    simulation_data = {
        "initial_load": 0.7,
        "final_load": 0.7,  # Same load for steady state
        "duration": 200,
        "time_step": 0.5,
        "scenario_type": "step",  # Creates disturbances
        "control_mode": "none",   # Open-loop
        "use_temperature_control": False,
        "include_power_model": True,
        "save_results": True
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/simulate", json=simulation_data)
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Open-loop test completed")
        return result
    else:
        print("❌ Open-loop test failed")
        return None

def plot_simulation_results(results):
    """Plot simulation results"""
    if not results:
        return
    
    print("\n📊 Generating plots...")
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    
    # Plot 1: Load and Power
    ax1.plot(results['time'], results['load_profile'], label='Load', linewidth=2)
    if results.get('power_output'):
        ax1.plot(results['time'], results['power_output'], label='Power', linewidth=2)
    ax1.set_title('Load and Power Profile')
    ax1.set_ylabel('Per Unit')
    ax1.legend()
    ax1.grid(True)
    
    # Plot 2: Pressure and Temperature
    ax2.plot(results['time'], results['pressure'], label='Pressure', linewidth=2)
    ax2_twin = ax2.twinx()
    ax2_twin.plot(results['time'], results['temperature'], 'r-', label='Temperature', linewidth=2)
    ax2.set_title('Pressure and Temperature Dynamics')
    ax2.set_ylabel('Pressure (pu)')
    ax2_twin.set_ylabel('Temperature (°C)')
    ax2.legend(loc='upper left')
    ax2_twin.legend(loc='upper right')
    ax2.grid(True)
    
    # Plot 3: Thermal Stresses
    if results.get('surface_stress'):
        ax3.plot(results['time'], results['surface_stress'], label='Surface Stress', linewidth=2)
        ax3.plot(results['time'], results['bore_stress'], label='Bore Stress', linewidth=2)
        ax3.axhline(y=231, color='r', linestyle='--', label='Stress Limit (231 MPa)')
        ax3.axhline(y=-231, color='r', linestyle='--')
        ax3.set_title('Thermal Stresses')
        ax3.set_ylabel('Stress (MPa)')
        ax3.set_xlabel('Time (s)')
        ax3.legend()
        ax3.grid(True)
    
    # Plot 4: All variables normalized
    ax4.plot(results['time'], results['load_profile'], label='Load', linewidth=2)
    ax4.plot(results['time'], results['pressure'], label='Pressure', linewidth=2)
    ax4.plot(results['time'], np.array(results['temperature'])/500, label='Temperature (norm)', linewidth=2)
    if results.get('power_output'):
        ax4.plot(results['time'], results['power_output'], label='Power', linewidth=2)
    ax4.set_title('All Variables (Normalized)')
    ax4.set_ylabel('Normalized Values')
    ax4.set_xlabel('Time (s)')
    ax4.legend()
    ax4.grid(True)
    
    plt.tight_layout()
    plt.savefig('simulation_results.png', dpi=300, bbox_inches='tight')
    print("✅ Plot saved as 'simulation_results.png'")
    plt.show()

def test_storage():
    """Test storage system"""
    print("\n🧪 Testing Storage System...")
    
    response = requests.get(f"{BASE_URL}/api/v1/storage/info")
    if response.status_code == 200:
        storage_info = response.json()
        print(f"💾 Storage Info:")
        print(f"   - Total simulations: {storage_info['total_simulations']}")
        print(f"   - Storage used: {storage_info['total_storage_mb']} MB")
    
    response = requests.get(f"{BASE_URL}/api/v1/simulations")
    if response.status_code == 200:
        simulations = response.json()
        print(f"   - Recent simulations: {len(simulations)}")

def main():
    """Run all tests"""
    print("🚀 Starting Power Plant API Tests...")
    
    # Test sequence
    if not test_health():
        return
    
    models = test_models()
    if not models:
        return
    
    test_parameter_changes()
    
    backup_file = test_backup_system()
    
    # Run different simulation types
    sim_result = test_simulation()
    open_loop_result = test_open_loop()
    
    test_storage()
    
    # Plot results
    if sim_result:
        plot_simulation_results(sim_result)
    
    print("\n🎉 All tests completed!")
    print("\n📋 Quick Commands to Try:")
    print("   GET /api/v1/models/pressure")
    print("   GET /api/v1/backup/list") 
    print("   GET /api/v1/simulations")
    print("   PUT /api/v1/models/temperature/parameters with: {\"parameters\": {\"a1\": 1.8}}")

if __name__ == "__main__":
    main()