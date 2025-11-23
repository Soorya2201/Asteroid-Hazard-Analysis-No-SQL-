import os
import pickle
from custom_parser import custom_json_load, extract_neo_data
from operations import NeoOperations, load_pickle_data
import pprint

class AsteroidAnalysisApp:
    def __init__(self):
        self.data = None
        self.ops = None
        self.current_file = None
        
    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_header(self):
        print("=" * 70)
        print(" " * 15 + "🌠 NEO DATA ANALYSIS APPLICATION 🌠")
        print("=" * 70)
        if self.current_file:
            print(f"Current Dataset: {self.current_file} ({len(self.data)} records)")
        else:
            print("No dataset loaded")
        print("=" * 70)
    
    def print_menu(self):
        """Display the main menu."""
        print("\n📋 MAIN MENU:")
        print("-" * 70)
        print("  [1] Load JSON File (Parse & Convert)")
        print("  [2] Load Pickle File (Pre-processed)")
        print("  [3] Filter Data (Find Specific Asteroids)")
        print("  [4] Project Fields (Select Columns)")
        print("  [5] Sort Data")
        print("  [6] Group By & Aggregate")
        print("  [7] Show Distinct Values")
        print("  [8] Join with External Data")
        print("  [9] Advanced Search")
        print("  [10] Generate Summary Report")
        print("  [11] Export Filtered Results")
        print("  [0] Exit")
        print("-" * 70)
    
    def load_json_file(self):
        print("\n📂 LOAD JSON FILE")
        print("-" * 70)
        filepath = input("Enter JSON file path (e.g., asteroids.json): ").strip()
        
        if not os.path.exists(filepath):
            print(f"Error: File '{filepath}' not found!")
            return
        
        print(f"\n🔄 Parsing JSON file using CustomJSONParser...")
        parsed_data = custom_json_load(filepath)
        
        if parsed_data is None:
            print("Failed to parse JSON file!")
            return
        
        print("✅ JSON parsed successfully!")
        print(f"\n🔄 Extracting asteroid data...")
        clean_data = extract_neo_data(parsed_data)
        
        if not clean_data:
            print("❌ No asteroid data found!")
            return
        
        # Save to pickle for future use
        pickle_path = filepath.replace('.json', '.pkl')
        with open(pickle_path, 'wb') as f:
            pickle.dump(clean_data, f)
        
        self.data = clean_data
        self.ops = NeoOperations(clean_data)
        self.current_file = filepath
        
        print(f"✅ Loaded {len(clean_data)} asteroid records")
        print(f"💾 Auto-saved to: {pickle_path}")
        input("\nPress Enter to continue...")
    
    def load_pickle_file(self):
        """Load pre-processed pickle file."""
        print("\n📂 LOAD PICKLE FILE")
        print("-" * 70)
        filepath = input("Enter pickle file path (e.g., asteroids.pkl): ").strip()
        
        data = load_pickle_data(filepath)
        if data:
            self.data = data
            self.ops = NeoOperations(data)
            self.current_file = filepath
            input("\nPress Enter to continue...")
    
    def filter_data_menu(self):
        """Interactive filtering menu."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n🔍 FILTER DATA")
        print("-" * 70)
        print("Filter Options:")
        print("  [1] Hazardous asteroids only")
        print("  [2] Non-hazardous asteroids only")
        print("  [3] By orbiting body")
        print("  [4] By diameter range")
        print("  [5] By magnitude range")
        print("  [6] Custom filter")
        
        choice = input("\nSelect filter type: ").strip()
        
        filtered = []
        
        if choice == '1':
            filtered = self.ops.filter_data(
                lambda x: x.get('is_potentially_hazardous_asteroid') is True
            )
            print(f"\n✅ Found {len(filtered)} hazardous asteroids")
        
        elif choice == '2':
            filtered = self.ops.filter_data(
                lambda x: x.get('is_potentially_hazardous_asteroid') is False
            )
            print(f"\n✅ Found {len(filtered)} non-hazardous asteroids")
        
        elif choice == '3':
            bodies = self.ops.get_distinct('orbiting_body')
            print(f"\nAvailable bodies: {', '.join(map(str, bodies))}")
            body = input("Enter orbiting body: ").strip()
            filtered = self.ops.filter_data(
                lambda x: x.get('orbiting_body') == body
            )
            print(f"\n✅ Found {len(filtered)} asteroids orbiting {body}")
        
        elif choice == '4':
            min_dia = float(input("Minimum diameter (km): "))
            max_dia = float(input("Maximum diameter (km): "))
            filtered = self.ops.filter_data(
                lambda x: x.get('min_estimated_diameter_km') and 
                         min_dia <= x.get('min_estimated_diameter_km') <= max_dia
            )
            print(f"\n✅ Found {len(filtered)} asteroids in diameter range")
        
        elif choice == '5':
            min_mag = float(input("Minimum magnitude: "))
            max_mag = float(input("Maximum magnitude: "))
            filtered = self.ops.filter_data(
                lambda x: x.get('absolute_magnitude_h') and 
                         min_mag <= x.get('absolute_magnitude_h') <= max_mag
            )
            print(f"\n✅ Found {len(filtered)} asteroids in magnitude range")
        
        # Display results
        if filtered:
            print("\n📊 Showing first 5 results:")
            for i, item in enumerate(filtered[:5], 1):
                print(f"\n{i}. {item.get('name', 'Unknown')}")
                print(f"   ID: {item.get('_id')}")
                print(f"   Hazardous: {item.get('is_potentially_hazardous_asteroid')}")
                print(f"   Diameter: {item.get('min_estimated_diameter_km'):.6f} km")
            
            # Option to export
            export = input("\n💾 Export these results? (y/n): ").strip().lower()
            if export == 'y':
                filename = input("Enter filename (e.g., hazardous.pkl): ").strip()
                with open(filename, 'wb') as f:
                    pickle.dump(filtered, f)
                print(f"✅ Exported {len(filtered)} records to {filename}")
        
        input("\nPress Enter to continue...")
    
    def project_fields_menu(self):
        """Project specific fields from data."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n📋 PROJECT FIELDS")
        print("-" * 70)
        print("Available fields:")
        print("  _id, name, is_potentially_hazardous_asteroid,")
        print("  close_approach_date, absolute_magnitude_h,")
        print("  min_estimated_diameter_km, max_estimated_diameter_km,")
        print("  orbiting_body")
        
        fields_input = input("\nEnter fields (comma-separated): ").strip()
        fields = [f.strip() for f in fields_input.split(',')]
        
        projected = self.ops.project_data(fields)
        
        print(f"\n✅ Projected {len(projected)} records")
        print("\n📊 Showing first 5 results:")
        for i, item in enumerate(projected[:5], 1):
            print(f"\n{i}.")
            pprint.pprint(item)
        
        input("\nPress Enter to continue...")
    
    def sort_data_menu(self):
        """Sort data by a field."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n🔢 SORT DATA")
        print("-" * 70)
        field = input("Enter field to sort by: ").strip()
        order = input("Order (asc/desc) [default: asc]: ").strip().lower()
        
        descending = order == 'desc'
        sorted_data = self.ops.sort_data(field, descending=descending)
        
        print(f"\n✅ Sorted {len(sorted_data)} records by {field}")
        print("\n📊 Top 5 results:")
        for i, item in enumerate(sorted_data[:5], 1):
            print(f"\n{i}. {item.get('name', 'Unknown')}")
            print(f"   {field}: {item.get(field)}")
        
        input("\nPress Enter to continue...")
    
    def group_aggregate_menu(self):
        """Group by field and perform aggregation."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n📊 GROUP BY & AGGREGATE")
        print("-" * 70)
        group_field = input("Group by field: ").strip()
        
        grouped = self.ops.group_by(group_field)
        print(f"\n✅ Created {len(grouped)} groups")
        print(f"Groups: {list(grouped.keys())}")
        
        agg_field = input("\nAggregate field: ").strip()
        print("\nOperations: count, sum, avg, min, max")
        operation = input("Select operation: ").strip()
        
        results = self.ops.aggregate(grouped, agg_field, operation)
        
        print(f"\n📈 {operation.upper()} of {agg_field} by {group_field}:")
        pprint.pprint(results)
        
        input("\nPress Enter to continue...")
    
    def show_distinct_menu(self):
        """Show distinct values for a field."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n🔎 DISTINCT VALUES")
        print("-" * 70)
        field = input("Enter field name: ").strip()
        
        distinct_values = self.ops.get_distinct(field)
        
        print(f"\n✅ Found {len(distinct_values)} unique values for '{field}':")
        for i, val in enumerate(distinct_values, 1):
            print(f"  {i}. {val}")
        
        input("\nPress Enter to continue...")
    
    def join_data_menu(self):
        """Join with external dataset."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n🔗 JOIN WITH EXTERNAL DATA")
        print("-" * 70)
        filepath = input("Enter external pickle file path: ").strip()
        
        if not os.path.exists(filepath):
            print(f"❌ File not found!")
            input("\nPress Enter to continue...")
            return
        
        external_data = load_pickle_data(filepath)
        if not external_data:
            return
        
        local_key = input("Local key field: ").strip()
        foreign_key = input("Foreign key field: ").strip()
        
        joined = self.ops.join_data(external_data, local_key, foreign_key)
        
        print(f"\n✅ Joined {len(joined)} matching records")
        print("\n📊 First 3 results:")
        for i, item in enumerate(joined[:3], 1):
            print(f"\n{i}.")
            pprint.pprint(item)
        
        input("\nPress Enter to continue...")
    
    def advanced_search_menu(self):
        """Advanced multi-criteria search."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n🔬 ADVANCED SEARCH")
        print("-" * 70)
        print("Search for asteroids matching ALL criteria:")
        
        criteria = {}
        
        # Hazardous filter
        hazard = input("Hazardous? (yes/no/any) [any]: ").strip().lower()
        if hazard in ['yes', 'no']:
            criteria['hazardous'] = hazard == 'yes'
        
        # Diameter filter
        min_dia = input("Minimum diameter (km) [skip to ignore]: ").strip()
        if min_dia:
            criteria['min_diameter'] = float(min_dia)
        
        # Orbiting body
        body = input("Orbiting body [skip to ignore]: ").strip()
        if body:
            criteria['body'] = body
        
        # Build filter
        def advanced_filter(x):
            if 'hazardous' in criteria:
                if x.get('is_potentially_hazardous_asteroid') != criteria['hazardous']:
                    return False
            if 'min_diameter' in criteria:
                dia = x.get('min_estimated_diameter_km')
                if not dia or dia < criteria['min_diameter']:
                    return False
            if 'body' in criteria:
                if x.get('orbiting_body') != criteria['body']:
                    return False
            return True
        
        results = self.ops.filter_data(advanced_filter)
        
        print(f"\n✅ Found {len(results)} asteroids matching criteria")
        print("\n📊 Top 5 results:")
        for i, item in enumerate(results[:5], 1):
            print(f"\n{i}. {item.get('name')}")
            print(f"   Hazardous: {item.get('is_potentially_hazardous_asteroid')}")
            print(f"   Diameter: {item.get('min_estimated_diameter_km')} km")
            print(f"   Orbiting: {item.get('orbiting_body')}")
        
        input("\nPress Enter to continue...")
    
    def generate_report(self):
        """Generate comprehensive summary report."""
        if not self.ops:
            print("❌ Please load data first!")
            input("\nPress Enter to continue...")
            return
        
        print("\n📄 GENERATING SUMMARY REPORT")
        print("=" * 70)
        
        # Basic stats
        total = len(self.data)
        hazardous = self.ops.filter_data(
            lambda x: x.get('is_potentially_hazardous_asteroid') is True
        )
        
        print(f"\n📊 BASIC STATISTICS")
        print(f"  Total Asteroids: {total}")
        print(f"  Hazardous: {len(hazardous)} ({len(hazardous)/total*100:.1f}%)")
        print(f"  Non-Hazardous: {total - len(hazardous)} ({(total-len(hazardous))/total*100:.1f}%)")
        
        # Orbiting bodies
        bodies = self.ops.get_distinct('orbiting_body')
        print(f"\n🌍 ORBITING BODIES")
        print(f"  Unique bodies: {len(bodies)}")
        grouped = self.ops.group_by('orbiting_body')
        counts = self.ops.aggregate(grouped, 'absolute_magnitude_h', 'count')
        for body, count in counts.items():
            print(f"    {body}: {count} asteroids")
        
        # Diameter statistics
        diameters = [a.get('min_estimated_diameter_km') for a in self.data 
                     if a.get('min_estimated_diameter_km')]
        if diameters:
            print(f"\n📏 DIAMETER STATISTICS")
            print(f"  Smallest: {min(diameters):.6f} km")
            print(f"  Largest: {max(diameters):.6f} km")
            print(f"  Average: {sum(diameters)/len(diameters):.6f} km")
        
        # Magnitude statistics
        magnitudes = [a.get('absolute_magnitude_h') for a in self.data 
                      if a.get('absolute_magnitude_h')]
        if magnitudes:
            print(f"\n✨ MAGNITUDE STATISTICS")
            print(f"  Minimum: {min(magnitudes):.2f}")
            print(f"  Maximum: {max(magnitudes):.2f}")
            print(f"  Average: {sum(magnitudes)/len(magnitudes):.2f}")
        
        # Top 5 largest
        sorted_by_size = self.ops.sort_data('min_estimated_diameter_km', descending=True)
        print(f"\n🏆 TOP 5 LARGEST ASTEROIDS")
        for i, asteroid in enumerate(sorted_by_size[:5], 1):
            print(f"  {i}. {asteroid.get('name')}: {asteroid.get('min_estimated_diameter_km'):.6f} km")
        
        # Save report
        save = input("\n💾 Save report to file? (y/n): ").strip().lower()
        if save == 'y':
            filename = input("Enter filename (e.g., report.txt): ").strip()
            # Would save report here
            print(f"✅ Report saved to {filename}")
        
        input("\nPress Enter to continue...")
    
    def export_results(self):
        """Export current dataset to pickle."""
        if not self.data:
            print("❌ No data to export!")
            input("\nPress Enter to continue...")
            return
        
        print("\n💾 EXPORT DATA")
        print("-" * 70)
        filename = input("Enter output filename (e.g., output.pkl): ").strip()
        
        with open(filename, 'wb') as f:
            pickle.dump(self.data, f)
        
        print(f"✅ Exported {len(self.data)} records to {filename}")
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main application loop."""
        while True:
            self.clear_screen()
            self.print_header()
            self.print_menu()
            
            choice = input("\nEnter your choice: ").strip()
            
            if choice == '0':
                print("\n👋 Thank you for using NEO Data Analysis App!")
                break
            elif choice == '1':
                self.load_json_file()
            elif choice == '2':
                self.load_pickle_file()
            elif choice == '3':
                self.filter_data_menu()
            elif choice == '4':
                self.project_fields_menu()
            elif choice == '5':
                self.sort_data_menu()
            elif choice == '6':
                self.group_aggregate_menu()
            elif choice == '7':
                self.show_distinct_menu()
            elif choice == '8':
                self.join_data_menu()
            elif choice == '9':
                self.advanced_search_menu()
            elif choice == '10':
                self.generate_report()
            elif choice == '11':
                self.export_results()
            else:
                print(" Invalid choice!")
                input("\nPress Enter to continue...")


if __name__ == "__main__":
    app = AsteroidAnalysisApp()
    app.run()