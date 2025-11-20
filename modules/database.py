from supabase import create_client, Client

class Database:
    def __init__(self, url, key):
        self.client = None
        self.configured = False
        
        if url and key:
            try:
                self.client: Client = create_client(url, key)
                self.configured = True
                print('✓ Supabase connected')
            except Exception as e:
                print(f'⚠ Supabase error: {e}')
        else:
            print('⚠ Supabase not configured - data will not persist')
    
    def insert_reading(self, reading):
        """Insert sensor reading"""
        if not self.configured:
            return
        
        try:
            data = {
                'device_id': reading.get('deviceId', 'node-1'),
                'temperature_c': reading['temperatureC'],
                'humidity_pct': reading['humidityPct'],
                'moisture_pct': reading['moisturePct'],
                'gas_ppm': reading['gasPpm']
            }
            self.client.table('sensor_readings').insert(data).execute()
        except Exception as e:
            print(f'DB insert error: {e}')
    
    def update_pump_state(self, device_id, state):
        """Update pump state"""
        if not self.configured:
            return
        
        try:
            data = {'pump_state': state}
            self.client.table('device_state').upsert({
                'device_id': device_id,
                **data
            }).execute()
        except Exception as e:
            print(f'DB update error: {e}')
    
    def update_automation(self, device_id, automation):
        """Update automation settings"""
        if not self.configured:
            return
        
        try:
            data = {
                'automation_enabled': automation['enabled'],
                'automation_low': automation['low'],
                'automation_high': automation['high']
            }
            self.client.table('device_state').upsert({
                'device_id': device_id,
                **data
            }).execute()
        except Exception as e:
            print(f'DB update error: {e}')
