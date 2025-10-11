import json

class BatteryDataStore:

    def __init__(self):
        self.data = {}

    
    def set_battery_data(self, source_address: int, path: str, data):

        if source_address not in self.data.keys():
            self.data[source_address] = {}

        self.data[source_address][path] = data

    def get_data(self):
        return self.data

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)

