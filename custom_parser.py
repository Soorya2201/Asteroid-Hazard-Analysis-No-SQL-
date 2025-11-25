import re
import pprint
import pickle

class CustomJSONParser:
    
    def __init__(self, json_string):
        self.text = json_string.strip()
        self.index = 0
        
    def _consume_whitespace(self):
        while self.index < len(self.text) and self.text[self.index].isspace():
            self.index += 1

    def _consume_token(self, expected_token):
        self._consume_whitespace()
        if self.text.startswith(expected_token, self.index):
            self.index += len(expected_token)
            self._consume_whitespace()
            return True
        raise ValueError(f"Expected '{expected_token}' but found '{self.text[self.index:self.index+10]}...' at index {self.index}")

    def _peek_next_char(self):
        i = self.index
        while i < len(self.text) and self.text[i].isspace():
            i += 1
        return self.text[i] if i < len(self.text) else None

    def _parse_string(self):
        if self.text[self.index] != '"':
            raise ValueError(f"Expected start of string (double quote) at index {self.index}")
        self.index += 1 
        start = self.index

        while self.index < len(self.text):
            char = self.text[self.index]
            if char == '"' and self.text[self.index - 1] != '\\':
                result = self.text[start:self.index]
                self.index += 1 
                self._consume_whitespace()
                return result
            self.index += 1
            
        raise ValueError("Unterminated string reached end of input.")

    def _parse_number(self):
        start = self.index
        match = re.match(r'^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?', self.text[self.index:])
        
        if match:
            number_str = match.group(0)
            self.index += len(number_str)
            self._consume_whitespace()
            if '.' in number_str or 'e' in number_str or 'E' in number_str:
                return float(number_str)
            else:
                return int(number_str)
        
        raise ValueError(f"Could not parse valid number starting at index {start}")

    def _parse_value(self):
        self._consume_whitespace()
        current_char = self.text[self.index]

        if current_char == '{':
            return self._parse_object()
        elif current_char == '[':
            return self._parse_array()
        elif current_char == '"':
            return self._parse_string()
        elif current_char.isdigit() or current_char == '-':
            return self._parse_number()
        elif self.text.startswith('true', self.index):
            self.index += 4
            self._consume_whitespace()
            return True
        elif self.text.startswith('false', self.index):
            self.index += 5
            self._consume_whitespace()
            return False
        elif self.text.startswith('null', self.index):
            self.index += 4
            self._consume_whitespace()
            return None
        
        raise ValueError(f"Unknown value type starting with '{self.text[self.index:self.index+10]}...' at index {self.index}")

    def _parse_array(self):
        result = []
        self._consume_token('[')
        
        if self._peek_next_char() == ']':
            self.index += 1
            self._consume_whitespace()
            return result
        
        while True:
            value = self._parse_value() 
            result.append(value)
            
            if self._peek_next_char() == ']':
                self.index += 1
                self._consume_whitespace()
                break
            
            self._consume_token(',')

        return result

    def _parse_object(self):
        result = {}
        self._consume_token('{')
        
        if self._peek_next_char() == '}':
            self.index += 1
            self._consume_whitespace()
            return result
            
        while True:
            key = self._parse_string()
            self._consume_token(':')
            value = self._parse_value()
            result[key] = value
            
            if self._peek_next_char() == '}':
                self.index += 1
                self._consume_whitespace()
                break
            
            self._consume_token(',')
        
        return result

    def parse_root(self):
        self._consume_whitespace()
        
        if self.text[self.index] == '{':
            data = self._parse_object()
        elif self.text[self.index] == '[':
            data = self._parse_array()
        else:
            raise ValueError("Root element must be an object or an array.")
            
        self._consume_whitespace()
        if self.index < len(self.text):
            raise ValueError(f"Garbage data found after root element at index {self.index}")
            
        return data


def custom_json_load(file_path):
    """Load and parse JSON from file path"""
    try:
        with open(file_path, 'r') as f:
            json_text = f.read()
            
        parser = CustomJSONParser(json_text)
        data = parser.parse_root()
        return data
        
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return None
    except ValueError as e:
        print(f"Error parsing JSON: {e}") 
        return None


def extract_neo_data(json_data):
    """Extract primary asteroid data from various JSON formats"""
    all_asteroids = []
    
    # Handle case where JSON root is a list
    if isinstance(json_data, list):
        print("Detected list format - processing asteroid list directly...")
        for neo in json_data:
            if isinstance(neo, dict):
                # Extract relevant fields, handling different possible structures
                flattened_neo = {
                    '_id': neo.get('neo_reference_id') or neo.get('_id') or neo.get('id') or neo.get('asteroid_id'),
                    'name': neo.get('name'),
                    'is_potentially_hazardous_asteroid': neo.get('is_potentially_hazardous_asteroid') or neo.get('hazardous'),
                    'close_approach_date': neo.get('close_approach_date') or neo.get('date'),
                    'absolute_magnitude_h': neo.get('absolute_magnitude_h') or neo.get('magnitude'),
                    'min_estimated_diameter_km': neo.get('min_estimated_diameter_km') or neo.get('estimated_diameter', {}).get('kilometers', {}).get('estimated_diameter_min'),
                    'max_estimated_diameter_km': neo.get('max_estimated_diameter_km') or neo.get('estimated_diameter', {}).get('kilometers', {}).get('estimated_diameter_max'),
                    'orbiting_body': neo.get('orbiting_body') or (neo.get('close_approach_data', [{}])[0].get('orbiting_body', 'N/A') if neo.get('close_approach_data') else 'N/A')
                }
                all_asteroids.append(flattened_neo)
    
    elif isinstance(json_data, dict):
        print("Detected dict format - extracting from 'near_earth_objects' structure...")
        near_earth_objects = json_data.get('near_earth_objects', {})
        
        for date, neos_on_date in near_earth_objects.items():
            for neo in neos_on_date:
                flattened_neo = {
                    '_id': neo.get('neo_reference_id'),
                    'name': neo.get('name'),
                    'is_potentially_hazardous_asteroid': neo.get('is_potentially_hazardous_asteroid'),
                    'close_approach_date': date,
                    'absolute_magnitude_h': neo.get('absolute_magnitude_h'),
                    'min_estimated_diameter_km': neo.get('estimated_diameter', {}).get('kilometers', {}).get('estimated_diameter_min'),
                    'max_estimated_diameter_km': neo.get('estimated_diameter', {}).get('kilometers', {}).get('estimated_diameter_max'),
                    'orbiting_body': neo.get('close_approach_data', [{}])[0].get('orbiting_body', 'N/A') if neo.get('close_approach_data') else 'N/A'
                }
                all_asteroids.append(flattened_neo)
    
    return all_asteroids


def extract_secondary_data(json_data):
    """
    Extract secondary data (like asteroids_synthetic.json) for JOIN operations.
    This function handles flat JSON structures with asteroid metadata.
    """
    secondary_records = []
    
    if isinstance(json_data, list):
        print(f"Processing {len(json_data)} secondary records...")
        for record in json_data:
            if isinstance(record, dict):
                # Keep all fields as-is, just ensure consistency
                cleaned_record = {
                    'asteroid_id': record.get('asteroid_id') or record.get('_id') or record.get('id'),
                    'name': record.get('name'),
                    'close_approach_date': record.get('close_approach_date') or record.get('date'),
                    'absolute_magnitude_h': record.get('absolute_magnitude_h') or record.get('magnitude'),
                    'min_estimated_diameter_km': record.get('min_estimated_diameter_km') or record.get('min_diameter'),
                    'max_estimated_diameter_km': record.get('max_estimated_diameter_km') or record.get('max_diameter'),
                    'is_potentially_hazardous_asteroid': record.get('is_potentially_hazardous_asteroid') or record.get('hazardous'),
                    'orbiting_body': record.get('orbiting_body')
                }
                
                # Add any extra fields that might be unique to secondary dataset
                for key, value in record.items():
                    if key not in cleaned_record:
                        cleaned_record[key] = value
                
                secondary_records.append(cleaned_record)
    
    elif isinstance(json_data, dict):
        print("Secondary data is a dict - extracting records...")
        # Handle case where secondary data might be nested
        if 'data' in json_data:
            return extract_secondary_data(json_data['data'])
        elif 'records' in json_data:
            return extract_secondary_data(json_data['records'])
        else:
            # Treat the dict itself as a single record
            secondary_records.append(json_data)
    
    print(f"✓ Extracted {len(secondary_records)} secondary records")
    return secondary_records


if __name__ == '__main__':
    # Test with primary data
    PRIMARY_FILE = "asteroids.json"
    PRIMARY_OUTPUT = "asteroids.pkl"
    
    # Test with secondary data
    SECONDARY_FILE = "asteroids_synthetic.json"
    SECONDARY_OUTPUT = "asteroids_secondary.pkl"
    
    print("="*60)
    print("TESTING PRIMARY DATA EXTRACTION")
    print("="*60)
    
    try:
        print(f"Reading JSON from {PRIMARY_FILE}...")
        parsed_data = custom_json_load(PRIMARY_FILE)
        
        if parsed_data:
            clean_data = extract_neo_data(parsed_data)
            print(f"Extracted {len(clean_data)} primary asteroid records.")
            
            with open(PRIMARY_OUTPUT, 'wb') as f: 
                pickle.dump(clean_data, f)
            print(f"✓ Primary data saved to {PRIMARY_OUTPUT}")
            
    except Exception as e:
        print(f"Error with primary data: {e}")
    
    print("\n" + "="*60)
    print("TESTING SECONDARY DATA EXTRACTION")
    print("="*60)
    
    try:
        print(f"Reading JSON from {SECONDARY_FILE}...")
        parsed_data = custom_json_load(SECONDARY_FILE)
        
        if parsed_data:
            clean_data = extract_secondary_data(parsed_data)
            print(f"Extracted {len(clean_data)} secondary records.")
            
            # Show sample
            if clean_data:
                print("\nSample secondary record:")
                pprint.pprint(clean_data[0])
            
            with open(SECONDARY_OUTPUT, 'wb') as f: 
                pickle.dump(clean_data, f)
            print(f"✓ Secondary data saved to {SECONDARY_OUTPUT}")
            
    except Exception as e:
        print(f"Error with secondary data: {e}")