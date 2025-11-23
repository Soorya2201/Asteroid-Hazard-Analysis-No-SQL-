import pprint
import pickle

class NeoOperations:
    """
    A query engine to perform database-like operations on a list of dictionaries.
    (Filtering, Projection, Group By, Aggregation, Join, Sort, Distinct)
    """
    
    def __init__(self, data):
        """
        Initialize with a list of dictionaries.
        """
        if not isinstance(data, list):
            raise ValueError("Data must be a list of dictionaries.")
        self.data = data

    # --- 1. Filter ---
    def filter_data(self, condition_func):
        """
        Filters the dataset based on a lambda function.
        Example: filter_data(lambda x: x['is_potentially_hazardous_asteroid'] is True)
        """
        return [row for row in self.data if condition_func(row)]

    # --- 2. Projection ---
    def project_data(self, fields):
        """
        Selects specific keys (columns) from the dataset.
        """
        projected = []
        for row in self.data:
            new_row = {k: row.get(k) for k in fields if k in row}
            projected.append(new_row)
        return projected

    # --- 3. Group By ---
    def group_by(self, key):
        """
        Groups data by a specific key. 
        Returns: {group_value: [list_of_rows]}
        """
        grouped_results = {}
        for row in self.data:
            group_value = row.get(key, 'Unknown')
            if group_value not in grouped_results:
                grouped_results[group_value] = []
            grouped_results[group_value].append(row)
        return grouped_results

    # --- 4. Aggregation ---
    def aggregate(self, grouped_data, field, operation='count'):
        """
        Performs calculations on grouped data.
        Operations: 'count', 'sum', 'avg', 'min', 'max'
        """
        results = {}
        for group, rows in grouped_data.items():
            # Extract values, ignoring None
            values = [r.get(field) for r in rows if r.get(field) is not None]
            
            if operation == 'count':
                results[group] = len(rows)
            elif not values:
                results[group] = None
            elif operation == 'sum':
                results[group] = sum(values)
            elif operation == 'avg':
                results[group] = sum(values) / len(values)
            elif operation == 'min':
                results[group] = min(values)
            elif operation == 'max':
                results[group] = max(values)
            else:
                raise ValueError(f"Unknown operation: {operation}")
        return results

    # --- 5. Join ---
    def join_data(self, other_dataset, local_key, foreign_key):
        """
        Performs an Inner Join with another list of dictionaries.
        """
        results = []
        # Convert other dataset to a map for O(1) lookup
        foreign_map = {item.get(foreign_key): item for item in other_dataset}
        
        for item in self.data:
            key_value = item.get(local_key)
            if key_value in foreign_map:
                merged = {**item, **foreign_map[key_value]}
                results.append(merged)
        return results

    # --- EXTRA 1: Sorting ---
    def sort_data(self, key, descending=False):
        # Helper to handle sorting when values might be None
        def sort_key(row):
            val = row.get(key)
            # Tuple ensures None values are handled safely (usually placed first/last)
            return (val is None, val)
        
        return sorted(self.data, key=sort_key, reverse=descending)

    # --- EXTRA 2: Distinct ---
    def get_distinct(self, key):
        """
        Returns a list of unique values for a specific key.
        """
        seen = set()
        unique_list = []
        for row in self.data:
            val = row.get(key)
            if val not in seen:
                seen.add(val)
                unique_list.append(val)
        return unique_list


# ==========================================
# HELPER FUNCTION TO LOAD PICKLE DATA
# ==========================================
def load_pickle_data(filepath):
    """
    Loads data from a pickle file.
    """
    try:
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        print(f"✓ Loaded {len(data)} records from {filepath}")
        return data
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found.")
        return None
    except Exception as e:
        print(f"Error loading pickle file: {e}")
        return None


# ==========================================
# TEST EXECUTION
# ==========================================
if __name__ == "__main__":
    # Load the pickle file first
    pickle_file = "asteroids.pkl"
    print(f"--- Loading Data from {pickle_file} ---")
    sample_data = load_pickle_data(pickle_file)
    
    if sample_data is None or len(sample_data) == 0:
        print("No data loaded. Exiting.")
        exit(1)

    print("\n--- Initializing Operations Engine ---")
    ops = NeoOperations(sample_data)
    print(f"Total asteroids loaded: {len(sample_data)}")

    print("\n" + "="*60)
    print("--- 1. Filter (Show Hazardous Asteroids) ---")
    print("="*60)
    hazardous = ops.filter_data(lambda x: x.get('is_potentially_hazardous_asteroid') is True)
    print(f"Found {len(hazardous)} hazardous asteroids:")
    for h in hazardous[:3]:  # Show first 3
        pprint.pprint(h)
        print()

    print("\n" + "="*60)
    print("--- 2. Project (Show Name & Diameter) ---")
    print("="*60)
    projection = ops.project_data(['name', 'min_estimated_diameter_km', 'max_estimated_diameter_km'])
    print(f"Showing first 5 projections:")
    for p in projection[:5]:
        pprint.pprint(p)

    print("\n" + "="*60)
    print("--- 3. Sorting (Largest Diameter First) ---")
    print("="*60)
    sorted_asteroids = ops.sort_data('min_estimated_diameter_km', descending=True)
    print("Top 3 largest asteroids:")
    for i, asteroid in enumerate(sorted_asteroids[:3], 1):
        print(f"\n{i}. {asteroid.get('name')}")
        print(f"   Min Diameter: {asteroid.get('min_estimated_diameter_km')} km")
        print(f"   Max Diameter: {asteroid.get('max_estimated_diameter_km')} km")

    print("\n" + "="*60)
    print("--- 4. Group By & Aggregate (Avg Magnitude by Orbiting Body) ---")
    print("="*60)
    grouped = ops.group_by('orbiting_body')
    print(f"Groups found: {list(grouped.keys())}")
    
    # Count per group
    counts = ops.aggregate(grouped, 'absolute_magnitude_h', 'count')
    print("\nCount by orbiting body:")
    pprint.pprint(counts)
    
    # Average magnitude per group
    avg_mag = ops.aggregate(grouped, 'absolute_magnitude_h', 'avg')
    print("\nAverage magnitude by orbiting body:")
    pprint.pprint(avg_mag)

    print("\n" + "="*60)
    print("--- 5. Distinct Values (Unique Orbiting Bodies) ---")
    print("="*60)
    unique_bodies = ops.get_distinct('orbiting_body')
    print(f"Unique orbiting bodies: {unique_bodies}")

    print("\n" + "="*60)
    print("--- 6. Join (Mission Status) ---")
    print("="*60)
    # Mock dataset to join with (use actual IDs from your data)
    # Get some actual IDs from the loaded data
    sample_ids = [asteroid.get('_id') for asteroid in sample_data[:3] if asteroid.get('_id')]
    
    missions = [
        {"asteroid_ref": sample_ids[0] if len(sample_ids) > 0 else "unknown", "status": "Tracked by NASA", "priority": "High"},
        {"asteroid_ref": sample_ids[1] if len(sample_ids) > 1 else "unknown", "status": "Potential Mission Target", "priority": "Medium"},
        {"asteroid_ref": sample_ids[2] if len(sample_ids) > 2 else "unknown", "status": "Under Observation", "priority": "Low"}
    ]
    
    print("Mission data to join:")
    pprint.pprint(missions)
    
    joined = ops.join_data(missions, local_key='_id', foreign_key='asteroid_ref')
    print(f"\n{len(joined)} asteroids matched with missions:")
    for j in joined:
        pprint.pprint(j)
        print()

    print("\n" + "="*60)
    print("--- Summary Statistics ---")
    print("="*60)
    print(f"Total asteroids: {len(sample_data)}")
    print(f"Hazardous asteroids: {len(hazardous)}")
    print(f"Unique orbiting bodies: {len(unique_bodies)}")
    
    # Find min/max diameters overall
    all_diameters = [a.get('min_estimated_diameter_km') for a in sample_data if a.get('min_estimated_diameter_km') is not None]
    if all_diameters:
        print(f"Smallest asteroid: {min(all_diameters):.6f} km")
        print(f"Largest asteroid: {max(all_diameters):.6f} km")
        print(f"Average diameter: {sum(all_diameters)/len(all_diameters):.6f} km")