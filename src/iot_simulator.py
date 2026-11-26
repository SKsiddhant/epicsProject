"""
IoT Sensor Stream and Hardware Node Simulator
Simulates precision agricultural sensor hardware:
- Optical NPK Soil Sensor (RS485 Modbus RTU protocol)
- DHT22 / SHT31 Ambient Temperature & Relative Humidity Sensor
- Soil Moisture Capacitive Sensor v1.2
- Soil pH Glass Electrode Probe
"""

import random
import time

PRESET_SCENARIOS = {
    "punjab_wheat": {
        "name": "Punjab Gangetic Plain - Wheat Field",
        "description": "Post-harvest intensive cropping, severe Nitrogen depletion due to prior cereal cultivation.",
        "soil_type": "Loamy",
        "crop_type": "Wheat",
        "N": (8, 16),
        "P": (28, 42),
        "K": (25, 38),
        "temperature": (21, 26),
        "humidity": (55, 68),
        "moisture": (35, 48),
        "ph": (6.8, 7.4),
        "rainfall": (40, 70)
    },
    "cauvery_paddy": {
        "name": "Cauvery Delta - Waterlogged Paddy Field",
        "description": "Clayey waterlogged condition; anaerobic conditions cause Phosphorus fixation and deficit.",
        "soil_type": "Clayey",
        "crop_type": "Paddy",
        "N": (30, 45),
        "P": (6, 14),
        "K": (28, 40),
        "temperature": (26, 32),
        "humidity": (78, 88),
        "moisture": (65, 80),
        "ph": (6.2, 6.8),
        "rainfall": (180, 240)
    },
    "deccan_cotton": {
        "name": "Deccan Trap - Black Soil Cotton",
        "description": "Deep black regur soil; high calcium carbonate leading to low Potassium availability.",
        "soil_type": "Black",
        "crop_type": "Cotton",
        "N": (30, 45),
        "P": (18, 28),
        "K": (6, 14),
        "temperature": (27, 35),
        "humidity": (50, 65),
        "moisture": (28, 42),
        "ph": (7.5, 8.2),
        "rainfall": (65, 95)
    },
    "semi_arid_millets": {
        "name": "Semi-Arid Zone - Millets / Sorghum",
        "description": "Sandy red soil under dryland farming with multi-nutrient stress.",
        "soil_type": "Sandy",
        "crop_type": "Millets",
        "N": (10, 18),
        "P": (10, 18),
        "K": (10, 18),
        "temperature": (29, 38),
        "humidity": (35, 50),
        "moisture": (20, 32),
        "ph": (6.0, 7.0),
        "rainfall": (30, 50)
    }
}

class IoTSensorNode:
    """Simulates an ESP32 / Arduino connected precision agri-node."""
    def __init__(self, node_id="AGRI-NODE-01"):
        self.node_id = node_id
        
    def read_scenario(self, scenario_key="punjab_wheat"):
        scenario = PRESET_SCENARIOS.get(scenario_key, PRESET_SCENARIOS["punjab_wheat"])
        
        n = round(random.uniform(*scenario["N"]), 1)
        p = round(random.uniform(*scenario["P"]), 1)
        k = round(random.uniform(*scenario["K"]), 1)
        temp = round(random.uniform(*scenario["temperature"]), 1)
        hum = round(random.uniform(*scenario["humidity"]), 1)
        moist = round(random.uniform(*scenario["moisture"]), 1)
        ph = round(random.uniform(*scenario["ph"]), 2)
        rain = round(random.uniform(*scenario["rainfall"]), 1)
        
        # Emulate RS485 Modbus RTU telemetry frame
        # Function code 0x03 (Read Holding Registers)
        # N, P, K registers at 0x001E, 0x001F, 0x0020
        raw_modbus_hex = f"01 03 06 {int(n):04X} {int(p):04X} {int(k):04X} [CRC16]"
        
        return {
            "node_id": self.node_id,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "scenario_name": scenario["name"],
            "description": scenario["description"],
            "soil_type": scenario["soil_type"],
            "crop_type": scenario["crop_type"],
            "telemetry": {
                "Nitrogen": n,
                "Phosphorous": p,
                "Potassium": k,
                "Temperature": temp,
                "Humidity": hum,
                "Moisture": moist,
                "pH": ph,
                "Rainfall": rain
            },
            "hardware_info": {
                "bus_protocol": "RS-485 Modbus RTU",
                "baud_rate": 9600,
                "packet_hex": raw_modbus_hex,
                "battery_level_pct": random.randint(88, 99),
                "rssi_dbm": random.randint(-68, -52)
            }
        }

if __name__ == "__main__":
    node = IoTSensorNode()
    data = node.read_scenario("punjab_wheat")
    print("Telemetry Sample:", data)
