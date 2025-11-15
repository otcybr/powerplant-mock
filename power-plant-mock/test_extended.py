import requests
import matplotlib.pyplot as plt
import numpy as np

def test_extended_simulation():
    """Test the extended simulation with all models"""
    
    print("Running extended simulation with all models...")
    response = requests.post("http://localhost:8000/api/v1/simulate", json={
        "initial_load": 0.4,
        "final_load": 1.0,
        "duration": 400,
        "time_step": 1.0,
        "scenario_type": "ramp",
        "initial_temperature": 500.0,
        "include_power_model": True,
        "include_stress_model": True,
        "save_results": True
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Extended simulation successful! ID: {data['simulation_id']}")
        
        # Create comprehensive plot
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Plot 1: Load and Power
        ax1.plot(data['time'], data['load_profile'], label='Load', linewidth=2)
        if data['power_output']:
            ax1.plot(data['time'], data['power_output'], label='Power Output', linewidth=2)
        ax1.set_title('Load and Power Profile')
        ax1.set_ylabel('Per Unit')
        ax1.legend()
        ax1.grid(True)
        
        # Plot 2: Pressure and Temperature
        ax2.plot(data['time'], data['pressure'], label='Pressure', linewidth=2)
        ax2_twin = ax2.twinx()
        ax2_twin.plot(data['time'], data['temperature'], 'r-', label='Temperature', linewidth=2)
        ax2.set_title('Pressure and Temperature Dynamics')
        ax2.set_ylabel('Pressure (pu)')
        ax2_twin.set_ylabel('Temperature (°C)')
        ax2.legend(loc='upper left')
        ax2_twin.legend(loc='upper right')
        ax2.grid(True)
        
        # Plot 3: Thermal Stresses
        if data['surface_stress']:
            ax3.plot(data['time'], data['surface_stress'], label='Surface Stress', linewidth=2)
            ax3.plot(data['time'], data['bore_stress'], label='Bore Stress', linewidth=2)
            ax3.axhline(y=231, color='r', linestyle='--', label='Stress Limit (231 MPa)')
            ax3.axhline(y=-231, color='r', linestyle='--')
            ax3.set_title('Thermal Stresses')
            ax3.set_ylabel('Stress (MPa)')
            ax3.set_xlabel('Time (s)')
            ax3.legend()
            ax3.grid(True)
        
        # Plot 4: All variables normalized
        ax4.plot(data['time'], data['load_profile'], label='Load', linewidth=2)
        ax4.plot(data['time'], data['pressure'], label='Pressure', linewidth=2)
        ax4.plot(data['time'], np.array(data['temperature'])/500, label='Temperature (norm)', linewidth=2)
        if data['power_output']:
            ax4.plot(data['time'], data['power_output'], label='Power', linewidth=2)
        ax4.set_title('All Variables (Normalized)')
        ax4.set_ylabel('Normalized Values')
        ax4.set_xlabel('Time (s)')
        ax4.legend()
        ax4.grid(True)
        
        plt.tight_layout()
        plt.savefig('extended_simulation_results.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Print comprehensive metrics
        print("\n📈 Extended Simulation Metrics:")
        metrics = data['metrics']
        for key, value in metrics.items():
            if 'stress' in key:
                print(f"  • {key}: {value:.1f} MPa")
            elif 'temperature' in key:
                print(f"  • {key}: {value:.1f} °C")
            elif 'power' in key:
                print(f"  • {key}: {value:.4f} pu")
            else:
                print(f"  • {key}: {value:.4f}")
                
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_extended_simulation()