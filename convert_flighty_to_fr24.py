#!/usr/bin/env python3
"""
Convert Flighty export CSV to FlightRadar24 CSV format.

This script reads the FlightyExport CSV file and converts it to match
the format used by flightradar24.csv.
"""

import pandas as pd
from datetime import datetime
import sys


def parse_time(time_str):
    """Extract time in HH:MM:SS format from datetime string."""
    if pd.isna(time_str) or time_str == '':
        return '00:00:00'
    
    try:
        # Parse ISO format datetime: 2010-04-16T18:55
        if 'T' in str(time_str):
            dt = datetime.fromisoformat(str(time_str).replace('Z', '+00:00'))
            return dt.strftime('%H:%M:%S')
        return '00:00:00'
    except Exception as e:
        print(f"Warning: Could not parse time '{time_str}': {e}", file=sys.stderr)
        return '00:00:00'


def calculate_duration(dep_time, arr_time):
    """Calculate duration between departure and arrival times."""
    if pd.isna(dep_time) or pd.isna(arr_time) or dep_time == '' or arr_time == '':
        return '00:00:00'
    
    try:
        if 'T' in str(dep_time) and 'T' in str(arr_time):
            dep_dt = datetime.fromisoformat(str(dep_time).replace('Z', '+00:00'))
            arr_dt = datetime.fromisoformat(str(arr_time).replace('Z', '+00:00'))
            
            duration = arr_dt - dep_dt
            # Handle negative durations (overnight flights)
            if duration.total_seconds() < 0:
                duration = arr_dt.replace(day=arr_dt.day + 1) - dep_dt
            
            hours, remainder = divmod(int(duration.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            return f'{hours:02d}:{minutes:02d}:{seconds:02d}'
        return '00:00:00'
    except Exception as e:
        print(f"Warning: Could not calculate duration: {e}", file=sys.stderr)
        return '00:00:00'


def format_airline(airline_code):
    """Format airline code to full name format used in FR24."""
    # Common airline mappings
    airline_map = {
        'DLH': 'Lufthansa (LH/DLH)',
        'BAW': 'British Airways (BA/BAW)',
        'UAL': 'United Airlines (UA/UAL)',
        'DAL': 'Delta Air Lines (DL/DAL)',
        'AAL': 'American Airlines (AA/AAL)',
        'SWR': 'Swiss (LX/SWR)',
        'AUA': 'Austrian Airlines (OS/AUA)',
        'BER': 'Air Berlin (AB/BER)',
        'RYR': 'Ryanair (FR/RYR)',
        'SIA': 'Singapore Airlines (SQ/SIA)',
        'LOT': 'LOT (LO/LOT)',
        'AFR': 'Air France (AF/AFR)',
        'KLM': 'KLM (KL/KLM)',
        'IBE': 'Iberia (IB/IBE)',
        'TAP': 'TAP Portugal (TP/TAP)',
        'AWE': 'US Airways (US/AWE)',
    }
    
    if pd.isna(airline_code) or airline_code == '':
        return ' (/)'
    
    airline_code = str(airline_code).strip()
    return airline_map.get(airline_code, f' (/{airline_code})')


def format_aircraft(aircraft_type):
    """Format aircraft type name."""
    if pd.isna(aircraft_type) or aircraft_type == '':
        return ' ()'
    
    return f' ()'  # FR24 format typically shows empty parentheses unless detailed


def convert_flighty_to_fr24(input_file, output_file):
    """Convert Flighty export CSV to FlightRadar24 format."""
    
    print(f"Reading Flighty export from: {input_file}")
    df = pd.read_csv(input_file)
    
    print(f"Found {len(df)} flights to convert")
    
    # Create output dataframe with FR24 columns
    fr24_data = []
    
    for idx, row in df.iterrows():
        # Skip canceled flights unless you want to keep them
        if row.get('Canceled') == 'true':
            print(f"Skipping canceled flight on {row.get('Date')}: {row.get('Airline')}{row.get('Flight')}")
            continue
        
        # Extract times
        dep_time_scheduled = row.get('Gate Departure (Scheduled)', '')
        arr_time_scheduled = row.get('Gate Arrival (Scheduled)', '')
        
        # Build flight number
        airline_code = str(row.get('Airline', '')).strip()
        flight_num = str(row.get('Flight', '')).strip()
        flight_number = f"{airline_code}{flight_num}" if airline_code and flight_num else ''
        
        # Calculate duration
        duration = calculate_duration(dep_time_scheduled, arr_time_scheduled)
        
        # Map seat type (assuming numeric codes in Flighty map to FR24 codes)
        seat_type = 0  # Default
        cabin_class = row.get('Cabin Class', '')
        if cabin_class and cabin_class != '':
            try:
                seat_type = int(cabin_class)
            except:
                seat_type = 0
        
        # Map flight class (similar to seat type)
        flight_class = 0  # Default
        
        # Map flight reason
        flight_reason = row.get('Flight Reason', '')
        if flight_reason and flight_reason != '':
            try:
                flight_reason = int(flight_reason)
            except:
                flight_reason = 2  # Default to business/work
        else:
            flight_reason = 2
        
        # Build FR24 row
        fr24_row = {
            'Date': row.get('Date', ''),
            'Flight number': flight_number,
            'From': row.get('From', ''),
            'To': row.get('To', ''),
            'Dep time': parse_time(dep_time_scheduled),
            'Arr time': parse_time(arr_time_scheduled),
            'Duration': duration,
            'Airline': format_airline(airline_code),
            'Aircraft': format_aircraft(row.get('Aircraft Type Name', '')),
            'Registration': row.get('Tail Number', ''),
            'Seat number': row.get('Seat', ''),
            'Seat type': seat_type,
            'Flight class': flight_class,
            'Flight reason': flight_reason,
            'Note': row.get('Notes', ''),
            'Dep_id': 0,  # Would need airport mapping
            'Arr_id': 0,  # Would need airport mapping
            'Airline_id': 0,  # Would need airline mapping
            'Aircraft_id': 0,  # Would need aircraft mapping
        }
        
        fr24_data.append(fr24_row)
    
    # Create output dataframe
    output_df = pd.DataFrame(fr24_data)
    
    print(f"\nConverted {len(output_df)} flights (excluded {len(df) - len(output_df)} canceled flights)")
    
    # Save to CSV
    output_df.to_csv(output_file, index=False)
    print(f"\nSaved converted data to: {output_file}")
    
    # Show sample
    print("\nFirst 5 rows of converted data:")
    print(output_df.head())


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Convert Flighty export CSV to FlightRadar24 format'
    )
    parser.add_argument(
        'input_file',
        nargs='?',
        default='FlightyExport-2025-10-31.csv',
        help='Input Flighty export CSV file (default: FlightyExport-2025-10-31.csv)'
    )
    parser.add_argument(
        'output_file',
        nargs='?',
        default='flighty_converted_to_fr24.csv',
        help='Output FlightRadar24 format CSV file (default: flighty_converted_to_fr24.csv)'
    )
    parser.add_argument(
        '--include-canceled',
        action='store_true',
        help='Include canceled flights in the output'
    )
    
    args = parser.parse_args()
    
    try:
        convert_flighty_to_fr24(args.input_file, args.output_file)
        print("\n✓ Conversion completed successfully!")
    except FileNotFoundError as e:
        print(f"Error: Could not find file: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error during conversion: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

