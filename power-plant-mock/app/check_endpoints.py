import requests

BASE_URL = "http://localhost:8000"

def check_all_endpoints():
    """Check what endpoints are actually available"""
    print("🔍 Checking available endpoints...")
    
    # Test basic connectivity
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ API is running")
            print(f"📋 Root endpoint response: {response.json()}")
        else:
            print(f"❌ API root failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return
    
    # Test endpoints from your code
    endpoints_to_check = [
        "/health",
        "/api/v1/system/status",
        "/api/v1/models",
        "/api/v1/simulations", 
        "/api/v1/storage/info",
        "/api/v1/backup/list",
        "/api/v1/models/registry",  # New - might not exist
        "/api/v1/models/register",  # New - might not exist
    ]
    
    available_endpoints = []
    unavailable_endpoints = []
    
    for endpoint in endpoints_to_check:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            if response.status_code == 200:
                available_endpoints.append(endpoint)
                print(f"✅ {endpoint} - AVAILABLE")
            else:
                unavailable_endpoints.append(f"{endpoint} (Status: {response.status_code})")
                print(f"❌ {endpoint} - NOT AVAILABLE (Status: {response.status_code})")
        except Exception as e:
            unavailable_endpoints.append(f"{endpoint} (Error: {e})")
            print(f"❌ {endpoint} - ERROR: {e}")
    
    print(f"\n📊 Summary:")
    print(f"✅ Available: {len(available_endpoints)} endpoints")
    print(f"❌ Unavailable: {len(unavailable_endpoints)} endpoints")
    
    if unavailable_endpoints:
        print(f"\nMissing endpoints:")
        for endpoint in unavailable_endpoints:
            print(f"  - {endpoint}")
    
    return available_endpoints

def test_core_functionality():
    """Test the core endpoints that should definitely work"""
    print("\n🧪 Testing Core Functionality...")
    
    # Test models endpoint
    response = requests.get(f"{BASE_URL}/api/v1/models")
    if response.status_code == 200:
        models = response.json()
        print(f"✅ Models endpoint working - {len(models)} models found:")
        for name, info in models.items():
            print(f"   - {name}: {info.get('description', 'No description')}")
    else:
        print(f"❌ Models endpoint failed: {response.status_code}")
    
    # Test simulation
    print("\n🧪 Testing simulation...")
    response = requests.post(f"{BASE_URL}/api/v1/simulate", json={
        "initial_load": 0.5,
        "final_load": 0.7,
        "duration": 10,  # Short test
        "include_power_model": False,
        "include_stress_model": False
    })
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Simulation working - ID: {result['simulation_id']}")
        print(f"   Data points: {len(result['time'])}")
    else:
        print(f"❌ Simulation failed: {response.status_code} - {response.text}")

if __name__ == "__main__":
    available = check_all_endpoints()
    test_core_functionality()