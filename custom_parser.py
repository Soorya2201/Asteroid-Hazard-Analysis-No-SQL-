import re
import pprint
import pickle

class CustomJSONParser:
    """
    A simple, recursive-descent parser for a subset of JSON.
    (Self-contained, identical to the previous version, but with critical bug fixes)
    """
    
    def __init__(self, json_string):
        """Initializes the parser with the raw JSON string, stripped of leading/trailing whitespace."""
        self.text = json_string.strip()
        self.index = 0
        
    def _consume_whitespace(self):
        """Moves the internal index past any whitespace."""
        while self.index < len(self.text) and self.text[self.index].isspace():
            self.index += 1

    def _consume_token(self, expected_token):
        """Consumes an expected token and advances the index."""
        self._consume_whitespace()
        if self.text.startswith(expected_token, self.index):
            self.index += len(expected_token)
            self._consume_whitespace()
            return True
        raise ValueError(f"Expected '{expected_token}' but found '{self.text[self.index:self.index+10]}...' at index {self.index}")

    def _peek_next_char(self):
        """Returns the next non-whitespace character without moving the index."""
        i = self.index
        while i < len(self.text) and self.text[i].isspace():
            i += 1
        return self.text[i] if i < len(self.text) else None

    def _parse_string(self):
        """Parses a JSON string (must start and end with double quotes)."""
        if self.text[self.index] != '"':
            raise ValueError(f"Expected start of string (double quote) at index {self.index}")
        
        self.index += 1 # Consume the opening quote
        start = self.index
        
        while self.index < len(self.text):
            char = self.text[self.index]
            # Simple check for closing quote (ignoring complex escaping)
            if char == '"' and self.text[self.index - 1] != '\\':
                result = self.text[start:self.index]
                self.index += 1 # Consume the closing quote
                self._consume_whitespace()
                return result
            self.index += 1
            
        raise ValueError("Unterminated string reached end of input.")

    def _parse_number(self):
        """Parses a JSON number (integer or float)."""
        start = self.index
        # Using regex to capture the full number token
        match = re.match(r'^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?', self.text[self.index:])
        
        if match:
            number_str = match.group(0)
            self.index += len(number_str)
            self._consume_whitespace()
            
            # Convert to Python type (float if decimal/exponent, otherwise integer)
            if '.' in number_str or 'e' in number_str or 'E' in number_str:
                return float(number_str)
            else:
                return int(number_str)
        
        raise ValueError(f"Could not parse valid number starting at index {start}")

    def _parse_value(self):
        """Determines the type of the next value and calls the appropriate parser function."""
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
        """
        Parses a JSON array (list) and handles nested values (RECURSIVE).
        FIXED: Logic now checks for ']' before expecting a comma.
        """
        result = []
        self._consume_token('[') # Consume '['
        
        # Check for empty array
        if self._peek_next_char() == ']':
            self.index += 1
            self._consume_whitespace()
            return result
        
        while True:
            value = self._parse_value() 
            result.append(value)
            
            # Check for termination (']')
            if self._peek_next_char() == ']':
                self.index += 1
                self._consume_whitespace()
                break
            
            # If not terminated, must be followed by a comma
            self._consume_token(',')

        return result

    def _parse_object(self):
        """
        Parses a JSON object (dictionary) and handles nested values (RECURSIVE).
        FIXED: Logic now checks for '}' before expecting a comma.
        """
        result = {}
        self._consume_token('{') # Consume '{'
        
        # Check for empty object
        if self._peek_next_char() == '}':
            self.index += 1
            self._consume_whitespace()
            return result
            
        while True:
            # 1. Parse Key (must be a string)
            key = self._parse_string()
            
            # 2. Consume ':'
            self._consume_token(':')
            
            # 3. Parse Value (recursive call handles nesting)
            value = self._parse_value()
            
            result[key] = value
            
            # Check for termination ('}')
            if self._peek_next_char() == '}':
                self.index += 1
                self._consume_whitespace()
                break
            
            # If not terminated, must be followed by a comma
            self._consume_token(',')
        
        return result

    def parse_root(self):
        """The entry point for parsing the entire JSON structure."""
        self._consume_whitespace()
        
        if self.text[self.index] == '{':
            data = self._parse_object()
        elif self.text[self.index] == '[':
            data = self._parse_array()
        else:
            raise ValueError("Root element must be an object or an array.")
            
        # Optional: Check if we successfully parsed to the end of the text
        self._consume_whitespace()
        if self.index < len(self.text):
            raise ValueError(f"Garbage data found after root element at index {self.index}")
            
        return data

def custom_json_load(file_path):
    """
    Mirrors json.load(file_path) by reading the file and using the custom parser.
    """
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
        # Print the error for debugging purposes
        print(f"Error parsing JSON: {e}") 
        return None

def extract_neo_data(json_data):
    """
    Extracts asteroid data - handles both list and dict formats.
    If it's a list, assumes it's already a list of asteroid dictionaries.
    If it's a dict, extracts from 'near_earth_objects' structure.
    """
    all_asteroids = []
    
    # Handle case where JSON root is a list
    if isinstance(json_data, list):
        print("Detected list format - processing asteroid list directly...")
        for neo in json_data:
            if isinstance(neo, dict):
                # Extract relevant fields, handling different possible structures
                flattened_neo = {
                    '_id': neo.get('neo_reference_id') or neo.get('_id') or neo.get('id'),
                    'name': neo.get('name'),
                    'is_potentially_hazardous_asteroid': neo.get('is_potentially_hazardous_asteroid') or neo.get('hazardous'),
                    'close_approach_date': neo.get('close_approach_date') or neo.get('date'),
                    'absolute_magnitude_h': neo.get('absolute_magnitude_h') or neo.get('magnitude'),
                    'min_estimated_diameter_km': neo.get('min_estimated_diameter_km') or neo.get('estimated_diameter', {}).get('kilometers', {}).get('estimated_diameter_min'),
                    'max_estimated_diameter_km': neo.get('max_estimated_diameter_km') or neo.get('estimated_diameter', {}).get('kilometers', {}).get('estimated_diameter_max'),
                    'orbiting_body': neo.get('orbiting_body') or (neo.get('close_approach_data', [{}])[0].get('orbiting_body', 'N/A') if neo.get('close_approach_data') else 'N/A')
                }
                all_asteroids.append(flattened_neo)
    
    # Handle case where JSON root is a dict with 'near_earth_objects'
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

if __name__ == '__main__':
    FILE_PATH = "asteroids.json"
    OUTPUT_PATH = "asteroids.pkl"
    
    try:
        print(f"Reading JSON from {FILE_PATH}...")
        parsed_data = custom_json_load(FILE_PATH)
        
        if parsed_data:
            print("JSON parsed successfully!")
            print(f"Root type: {type(parsed_data).__name__}")
            
            if isinstance(parsed_data, list):
                print(f"Root is a list with {len(parsed_data)} items")
            elif isinstance(parsed_data, dict):
                print(f"Root is a dict with keys: {list(parsed_data.keys())}")
            
            print(f"\nExtracting asteroid data...")
            clean_data = extract_neo_data(parsed_data)
            
            print(f"Extracted {len(clean_data)} asteroid records.")
            print(f"\nSaving data to {OUTPUT_PATH}...")
            
            # Save the list of dictionaries to pickle file
            with open(OUTPUT_PATH, 'wb') as f: 
                pickle.dump(clean_data, f)
            
            print(f"✓ Data saved successfully to {OUTPUT_PATH}")
            
            # Verify the data was saved correctly
            print("\n--- Verification ---")
            with open(OUTPUT_PATH, 'rb') as f:
                loaded_data = pickle.load(f)
            
            print(f"Loaded {len(loaded_data)} records from pickle file")
            print(f"\nFirst asteroid record:")
            pprint.pprint(loaded_data[0])
            
            if len(loaded_data) > 1:
                print(f"\nSecond asteroid record:")
                pprint.pprint(loaded_data[1])
            
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()