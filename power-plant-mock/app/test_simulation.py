import requests
import json
import matplotlib.pyplot as plt

def test_simulation():
    """Test the simulation API"""
    
    # Run simulation
    print("Running simulation...")
    response = requests.post("http://localhost:8000/api/v1/simulate", json={
        "initial_load": 0.5,
        "final_load": 1.0,
        "duration": 300,  # 5 minutes
        "time_step": 1.0,
        "scenario_type": "ramp",
        "initial_temperature": 500.0,
        "save_results": True
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"Simulation completed! ID: {data['simulation_id']}")
        
        # Plot results
        plt.figure(figsize=(12, 10))
        
        plt.subplot(3, 1, 1)
        plt.plot(data['time'], data['load_profile'])
        plt.ylabel('Load (pu)')
        plt.title('Power Plant Dynamics Simulation')
        plt.grid(True)
        
        plt.subplot(3, 1, 2)
        plt.plot(data['time'], data['pressure'])
        plt.ylabel('Pressure Variation (pu)')
        plt.grid(True)
        
        plt.subplot(3, 1, 3)
        plt.plot(data['time'], data['temperature'], label='Throttle Temp')
        plt.plot(data['time'], data['primary_temperature'], label='Primary SH Temp')
        plt.ylabel('Temperature (°C)')
        plt.xlabel('Time (s)')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig('simulation_results.png')
        print("Plot saved as 'simulation_results.png'")
        
        # Print metrics
        print("\nSimulation Metrics:")
        for key, value in data['metrics'].items():
            print(f"  {key}: {value:.4f}")
            
    else:
        print(f"Error: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_simulation()