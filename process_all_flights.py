#!/usr/bin/env python3
"""
Comprehensive Flight Data Processor

This script combines three essential data processing steps:
1. Merges flight data from jetlovers.csv and flightradar24.csv formats
2. Deduplicates flights by merging records with the same date/route
3. Performs final cleanup of consecutive day duplicates

The result is a single, clean CSV file with all flight data and no duplicates.
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime, timedelta
import argparse
import sys
import os


# ============================================================================
# STEP 1: MERGE FUNCTIONS (from merge_flights.py)
# ============================================================================

def extract_airport_code(airport_string):
    """
    Extract 3-letter airport code from flightradar24 format.
    Example: "Philadelphia / Philadelphia (PHL/KPHL)" -> "PHL"
    """
    if not airport_string or pd.isna(airport_string):
        return ""
    
    # Look for pattern like (ABC/DEFG) and extract the first 3-letter code
    match = re.search(r'\(([A-Z]{3})/[A-Z]{4}\)', str(airport_string))
    if match:
        return match.group(1)
    
    # If no match, try to find any 3-letter code in parentheses
    match = re.search(r'\(([A-Z]{3})\)', str(airport_string))
    if match:
        return match.group(1)
    
    # If still no match, return the original string (might already be a code)
    return str(airport_string).strip()


def extract_airline_name(airline_string):
    """
    Extract airline name from flightradar24 format.
    Example: "Lufthansa (LH/DLH)" -> "Lufthansa"
    """
    if not airline_string or pd.isna(airline_string):
        return ""
    
    # Extract text before the first parenthesis
    match = re.search(r'^([^(]+)', str(airline_string))
    if match:
        return match.group(1).strip()
    
    return str(airline_string).strip()


def extract_flight_number(flight_string):
    """
    Extract flight number from various formats.
    """
    if not flight_string or pd.isna(flight_string):
        return ""
    
    return str(flight_string).strip()


def extract_aircraft_info(aircraft_string):
    """
    Extract aircraft type from flightradar24 format.
    Example: "Boeing 737-800 (D-ABKA)" -> "Boeing 737-800"
    """
    if not aircraft_string or pd.isna(aircraft_string):
        return ""
    
    # Remove registration in parentheses
    aircraft = re.sub(r'\s*\([^)]*\)\s*', '', str(aircraft_string))
    return aircraft.strip()


def convert_flightradar_to_jetlovers(df_flightradar, start_id=1):
    """
    Convert flightradar24 format to jetlovers format.
    """
    converted_flights = []
    
    for idx, row in df_flightradar.iterrows():
        # Skip empty rows
        if pd.isna(row.get('Date')) or row.get('Date') == '':
            continue
            
        # Extract and convert data
        flight_id = start_id + idx
        date = row.get('Date', '')
        from_airport = extract_airport_code(row.get('From', ''))
        to_airport = extract_airport_code(row.get('To', ''))
        miles = ''  # Empty for flightradar data
        airline = extract_airline_name(row.get('Airline', ''))
        flightnum = extract_flight_number(row.get('Flight number', ''))
        aircraft = extract_aircraft_info(row.get('Aircraft', ''))
        aircraft_reg = row.get('Registration', '') if not pd.isna(row.get('Registration', '')) else ''
        flight_class = row.get('Flight class', '') if not pd.isna(row.get('Flight class', '')) else ''
        reason = row.get('Flight reason', '') if not pd.isna(row.get('Flight reason', '')) else ''
        seat_type = row.get('Seat type', '') if not pd.isna(row.get('Seat type', '')) else ''
        seat = row.get('Seat number', '') if not pd.isna(row.get('Seat number', '')) else ''
        
        converted_flight = {
            'id': flight_id,
            'date': date,
            'from': from_airport,
            'to': to_airport,
            'miles': miles,
            'airline': airline,
            'flightnum': flightnum,
            'aircraft': aircraft,
            'aircraft_reg': aircraft_reg,
            'class': flight_class,
            'reason': reason,
            'seat_type': seat_type,
            'seat': seat
        }
        
        converted_flights.append(converted_flight)
    
    return pd.DataFrame(converted_flights)


def merge_flight_sources(jetlovers_file, flightradar_file):
    """
    Merge flight data from both source files.
    """
    print("\n" + "="*70)
    print("STEP 1: MERGING FLIGHT DATA FROM SOURCES")
    print("="*70)
    
    # Read jetlovers CSV
    df_jetlovers = pd.DataFrame()
    if os.path.exists(jetlovers_file):
        try:
            df_jetlovers = pd.read_csv(jetlovers_file)
            print(f"✓ Loaded {len(df_jetlovers)} flights from jetlovers.csv")
        except Exception as e:
            print(f"⚠ Warning: Could not read jetlovers file: {e}")
    else:
        print(f"⚠ Warning: jetlovers file not found: {jetlovers_file}")
    
    # Read flightradar24 CSV
    df_flightradar = pd.DataFrame()
    if os.path.exists(flightradar_file):
        try:
            df_flightradar = pd.read_csv(flightradar_file)
            df_flightradar = df_flightradar.dropna(how='all')
            print(f"✓ Loaded {len(df_flightradar)} flights from flightradar24.csv")
        except Exception as e:
            print(f"⚠ Warning: Could not read flightradar24 file: {e}")
    else:
        print(f"⚠ Warning: flightradar24 file not found: {flightradar_file}")
    
    # Convert flightradar24 data to jetlovers format
    if len(df_flightradar) > 0:
        print("  Converting flightradar24 data to standard format...")
        max_jetlovers_id = df_jetlovers['id'].max() if len(df_jetlovers) > 0 else 0
        df_flightradar_converted = convert_flightradar_to_jetlovers(df_flightradar, max_jetlovers_id + 1)
        print(f"✓ Converted {len(df_flightradar_converted)} flights")
    else:
        df_flightradar_converted = pd.DataFrame()
    
    # Combine datasets
    if len(df_jetlovers) > 0 and len(df_flightradar_converted) > 0:
        df_combined = pd.concat([df_jetlovers, df_flightradar_converted], ignore_index=True)
    elif len(df_jetlovers) > 0:
        df_combined = df_jetlovers
    elif len(df_flightradar_converted) > 0:
        df_combined = df_flightradar_converted
    else:
        print("✗ Error: No flight data found!")
        return None
    
    print(f"✓ Combined dataset: {len(df_combined)} total flights")
    
    return df_combined


# ============================================================================
# STEP 2: DEDUPLICATION FUNCTIONS (from deduplicate_flights.py)
# ============================================================================

def is_empty_or_nan(value):
    """
    Check if a value is empty, NaN, or effectively empty.
    """
    if pd.isna(value):
        return True
    if isinstance(value, str) and value.strip() == '':
        return True
    if isinstance(value, (int, float)) and pd.isna(value):
        return True
    return False


def merge_flight_records(group):
    """
    Merge multiple flight records for the same flight into a single record.
    Prioritizes non-empty values and handles conflicts intelligently.
    """
    if len(group) == 1:
        return group.iloc[0]
    
    # Start with the first record as base
    merged = group.iloc[0].copy()
    
    # Fields to merge (excluding id which will be reassigned)
    merge_fields = ['miles', 'airline', 'flightnum', 'aircraft', 'aircraft_reg', 
                   'class', 'reason', 'seat_type', 'seat']
    
    # For each field, find the best non-empty value
    for field in merge_fields:
        values = []
        for _, row in group.iterrows():
            value = row[field]
            if not is_empty_or_nan(value):
                values.append(value)
        
        if values:
            # Use the first non-empty value
            # For numeric fields, prefer the first valid number
            if field == 'miles':
                numeric_values = [v for v in values if isinstance(v, (int, float)) and not pd.isna(v)]
                if numeric_values:
                    merged[field] = numeric_values[0]
                else:
                    merged[field] = values[0] if values else ''
            else:
                merged[field] = values[0]
        else:
            merged[field] = ''
    
    return merged


def deduplicate_same_day_flights(df):
    """
    Remove duplicates for flights on the same day with same route.
    """
    print("\n" + "="*70)
    print("STEP 2: DEDUPLICATING SAME-DAY FLIGHTS")
    print("="*70)
    
    # Identify duplicates based on date, from, to
    print("  Identifying duplicate groups by date and route...")
    duplicate_groups = df.groupby(['date', 'from', 'to'])
    
    # Count duplicates
    group_sizes = duplicate_groups.size()
    duplicate_count = len(group_sizes[group_sizes > 1])
    total_duplicates = (group_sizes - 1).sum()
    
    print(f"✓ Found {duplicate_count} groups with duplicates")
    print(f"✓ Total duplicate records to merge: {total_duplicates}")
    
    # Process each group
    merged_records = []
    processed_groups = 0
    
    for (date, from_airport, to_airport), group in duplicate_groups:
        if len(group) > 1:
            processed_groups += 1
            if processed_groups <= 3:  # Show first 3 examples
                print(f"  → Merging {len(group)} records: {date} {from_airport}→{to_airport}")
            
            # Merge the duplicate records
            merged_record = merge_flight_records(group)
            merged_records.append(merged_record)
        else:
            # Single record, keep as is
            merged_records.append(group.iloc[0])
    
    # Create new DataFrame with merged records
    df_deduplicated = pd.DataFrame(merged_records)
    
    # Sort by date for better organization
    df_deduplicated = df_deduplicated.sort_values(['date', 'from', 'to']).reset_index(drop=True)
    
    print(f"✓ Deduplication complete:")
    print(f"  Before: {len(df)} records")
    print(f"  After:  {len(df_deduplicated)} records")
    print(f"  Removed: {len(df) - len(df_deduplicated)} duplicate records")
    
    return df_deduplicated


# ============================================================================
# STEP 3: CONSECUTIVE DAY CLEANUP (from final_cleanup_duplicates.py)
# ============================================================================

def merge_consecutive_duplicates(group):
    """
    Merge consecutive day duplicates of the same flight.
    Keeps the record with more complete information.
    """
    if len(group) <= 1:
        return group
    
    # Sort by date
    group = group.sort_values('date').reset_index(drop=True)
    
    merged_records = []
    i = 0
    
    while i < len(group):
        current = group.iloc[i]
        
        # Look for consecutive day duplicates
        j = i + 1
        while j < len(group):
            next_record = group.iloc[j]
            
            # Check if it's the next day and same flight details
            current_date = pd.to_datetime(current['date'])
            next_date = pd.to_datetime(next_record['date'])
            days_diff = (next_date - current_date).days
            
            # Check if it's a consecutive day duplicate
            is_consecutive_duplicate = (
                days_diff <= 1 and  # Same day or next day
                current['from'] == next_record['from'] and
                current['to'] == next_record['to'] and
                (current['flightnum'] == next_record['flightnum'] or 
                 (is_empty_or_nan(current['flightnum']) and is_empty_or_nan(next_record['flightnum']))) and
                (current['airline'] == next_record['airline'] or
                 (is_empty_or_nan(current['airline']) and is_empty_or_nan(next_record['airline'])))
            )
            
            if is_consecutive_duplicate:
                # Merge the two records, keeping the one with more complete data
                current_completeness = sum([
                    not is_empty_or_nan(current[field]) 
                    for field in ['airline', 'flightnum', 'miles', 'seat', 'aircraft', 'aircraft_reg']
                ])
                next_completeness = sum([
                    not is_empty_or_nan(next_record[field]) 
                    for field in ['airline', 'flightnum', 'miles', 'seat', 'aircraft', 'aircraft_reg']
                ])
                
                # Choose the more complete record
                if next_completeness > current_completeness:
                    merged = next_record.copy()
                    for field in ['miles', 'airline', 'flightnum', 'aircraft', 'aircraft_reg', 'class', 'reason', 'seat_type', 'seat']:
                        if is_empty_or_nan(merged[field]) and not is_empty_or_nan(current[field]):
                            merged[field] = current[field]
                    current = merged
                else:
                    merged = current.copy()
                    for field in ['miles', 'airline', 'flightnum', 'aircraft', 'aircraft_reg', 'class', 'reason', 'seat_type', 'seat']:
                        if is_empty_or_nan(merged[field]) and not is_empty_or_nan(next_record[field]):
                            merged[field] = next_record[field]
                    current = merged
                
                # Remove the merged record
                group = group.drop(group.index[j]).reset_index(drop=True)
                continue
            else:
                j += 1
        
        merged_records.append(current)
        i += 1
    
    return pd.DataFrame(merged_records)


def cleanup_consecutive_duplicates(df):
    """
    Perform final cleanup of consecutive day duplicates.
    """
    print("\n" + "="*70)
    print("STEP 3: CLEANING UP CONSECUTIVE DAY DUPLICATES")
    print("="*70)
    
    # Parse dates for comparison
    df['date_parsed'] = pd.to_datetime(df['date'])
    
    # Find and merge consecutive duplicates
    potential_duplicates = []
    consecutive_removed = 0
    
    print("  Scanning for consecutive day duplicates...")
    
    # Group by flight number and airline
    processed_flights = set()
    
    for flightnum in df['flightnum'].dropna().unique():
        flight_records = df[df['flightnum'] == flightnum].sort_values('date_parsed')
        
        for airline in flight_records['airline'].dropna().unique():
            flight_key = (flightnum, airline)
            if flight_key in processed_flights:
                continue
            processed_flights.add(flight_key)
            
            airline_flights = flight_records[flight_records['airline'] == airline]
            
            if len(airline_flights) > 1:
                cleaned_group = merge_consecutive_duplicates(airline_flights)
                if len(cleaned_group) < len(airline_flights):
                    removed = len(airline_flights) - len(cleaned_group)
                    consecutive_removed += removed
                    print(f"  → Merged {removed} consecutive duplicate(s): {flightnum} ({airline})")
                potential_duplicates.extend(cleaned_group.to_dict('records'))
            else:
                potential_duplicates.extend(airline_flights.to_dict('records'))
    
    # Add records without flight numbers
    no_flight_records = df[df['flightnum'].isna()]
    potential_duplicates.extend(no_flight_records.to_dict('records'))
    
    # Create cleaned DataFrame
    df_cleaned = pd.DataFrame(potential_duplicates)
    
    # Remove any remaining duplicates
    df_cleaned = df_cleaned.drop_duplicates().reset_index(drop=True)
    
    # Drop temporary column
    if 'date_parsed' in df_cleaned.columns:
        df_cleaned = df_cleaned.drop('date_parsed', axis=1)
    
    # Sort by date
    df_cleaned = df_cleaned.sort_values(['date', 'from', 'to']).reset_index(drop=True)
    
    print(f"✓ Consecutive day cleanup complete:")
    print(f"  Before: {len(df)} records")
    print(f"  After:  {len(df_cleaned)} records")
    print(f"  Removed: {len(df) - len(df_cleaned)} consecutive duplicates")
    
    return df_cleaned


# ============================================================================
# MAIN PROCESSING FUNCTION
# ============================================================================

def process_all_flights(jetlovers_file, flightradar_file, tripit_file, output_file, verbose=False):
    """
    Complete flight data processing pipeline.
    """
    print("\n" + "="*70)
    print("COMPREHENSIVE FLIGHT DATA PROCESSOR")
    print("="*70)
    print(f"Output file: {output_file}")
    
    # Step 1: Merge sources
    df = merge_flight_sources(jetlovers_file, flightradar_file)
    if df is None or len(df) == 0:
        print("\n✗ Error: No flight data to process!")
        return False
    
    initial_count = len(df)
    
    # Step 2: Deduplicate same-day flights
    df = deduplicate_same_day_flights(df)
    
    # Step 3: Clean up consecutive day duplicates
    df = cleanup_consecutive_duplicates(df)
    
    # Reassign sequential IDs
    df['id'] = range(1, len(df) + 1)
    
    # Final summary
    print("\n" + "="*70)
    print("PROCESSING COMPLETE - SUMMARY")
    print("="*70)
    print(f"✓ Initial records (merged sources): {initial_count}")
    print(f"✓ Final cleaned records:            {len(df)}")
    print(f"✓ Total duplicates removed:         {initial_count - len(df)}")
    print(f"✓ Data quality: {len(df) / initial_count * 100:.1f}% unique flights")
    
    # Check data completeness
    completeness_fields = ['airline', 'flightnum', 'miles', 'aircraft']
    print(f"\nData Completeness:")
    for field in completeness_fields:
        filled = df[field].notna().sum()
        pct = filled / len(df) * 100
        print(f"  {field:12s}: {filled:4d}/{len(df):4d} ({pct:5.1f}%)")
    
    # Save final data
    try:
        df.to_csv(output_file, index=False)
        print(f"\n✓ Final cleaned data saved to: {output_file}")
        print(f"  Total flights in output: {len(df)}")
        return True
    except Exception as e:
        print(f"\n✗ Error saving output file: {e}")
        return False


def verify_output(output_file):
    """
    Verify the output file for any remaining issues.
    """
    print("\n" + "="*70)
    print("VERIFICATION")
    print("="*70)
    
    try:
        df = pd.read_csv(output_file)
        
        # Check for consecutive day duplicates
        df['date_parsed'] = pd.to_datetime(df['date'])
        
        remaining_issues = 0
        for flightnum in df['flightnum'].dropna().unique():
            flight_records = df[df['flightnum'] == flightnum].sort_values('date_parsed')
            
            for i in range(len(flight_records) - 1):
                current = flight_records.iloc[i]
                next_record = flight_records.iloc[i + 1]
                
                days_diff = (next_record['date_parsed'] - current['date_parsed']).days
                same_route = (current['from'] == next_record['from'] and 
                             current['to'] == next_record['to'])
                same_airline = current['airline'] == next_record['airline']
                
                if days_diff <= 1 and same_route and same_airline:
                    remaining_issues += 1
        
        if remaining_issues == 0:
            print("✓ SUCCESS: No consecutive day duplicates found!")
            print("✓ SUCCESS: No same-day duplicates found!")
            print("✓ Data is clean and ready to use!")
        else:
            print(f"⚠ WARNING: {remaining_issues} potential consecutive duplicates found")
            print("  (These may be legitimate flights)")
        
        return True
        
    except Exception as e:
        print(f"✗ Error during verification: {e}")
        return False


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """
    Main entry point for the comprehensive flight processor.
    """
    parser = argparse.ArgumentParser(
        description='Comprehensive flight data processor - merges, deduplicates, and cleans flight data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process with default files
  python process_all_flights.py
  
  # Run with verification
  python process_all_flights.py --verify
        """
    )
    
    parser.add_argument('--verify', action='store_true',
                       help='Verify the output for remaining duplicates')
    parser.add_argument('--verbose', action='store_true',
                       help='Show detailed processing information')
    
    args = parser.parse_args()
    
    # Fixed file names
    jetlovers_file = 'jetlovers.csv'
    flightradar_file = 'flightradar24.csv'
    tripit_file = 'tripit_flights.csv'
    output_file = 'cleaned_flights.csv'
    
    # Process all flights
    success = process_all_flights(
        jetlovers_file, 
        flightradar_file,
        tripit_file,
        output_file,
        args.verbose
    )
    
    if not success:
        print("\n✗ Processing failed!")
        sys.exit(1)
    
    # Verify if requested
    if args.verify:
        verify_output(output_file)
    
    print("\n" + "="*70)
    print("ALL DONE! 🎉")
    print("="*70)
    print(f"Your clean flight data is ready: {output_file}")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()

