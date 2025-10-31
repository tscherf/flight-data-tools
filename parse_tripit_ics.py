#!/usr/bin/env python3
"""
TripIt ICS Flight Parser

This script parses ICS calendar files from TripIt and extracts flight information
to create a CSV file in the jetlovers format.

The script identifies flight events by looking for SUMMARY lines that contain
flight numbers and airport codes in the format: "XX#### AAA to BBB"
"""

import re
import os
import csv
from datetime import datetime
import argparse
import sys
from pathlib import Path


class ICSFlightParser:
    def __init__(self):
        self.flights = []
        self.current_event = {}
        self.in_event = False
        
    def parse_datetime(self, dt_string):
        """
        Parse various datetime formats from ICS files.
        Returns date in YYYY-MM-DD format.
        """
        if not dt_string:
            return ""
            
        # Remove timezone info and parse
        dt_clean = re.sub(r'[TZ].*$', '', dt_string)
        
        try:
            if len(dt_clean) == 8:  # YYYYMMDD format
                dt = datetime.strptime(dt_clean, '%Y%m%d')
            elif len(dt_clean) == 15:  # YYYYMMDDTHHMMSS format
                dt = datetime.strptime(dt_clean, '%Y%m%dT%H%M%S')
            else:
                return ""
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            return ""
    
    def extract_airport_code(self, location_or_summary):
        """
        Extract 3-letter airport code from location or summary.
        Examples:
        - "Dusseldorf (DUS)" -> "DUS"
        - "LX1017 DUS to ZRH" -> extract from context
        """
        if not location_or_summary:
            return ""
            
        # Look for airport code in parentheses
        match = re.search(r'\(([A-Z]{3})\)', location_or_summary)
        if match:
            return match.group(1)
            
        # Look for 3-letter codes in the text
        match = re.search(r'\b([A-Z]{3})\b', location_or_summary)
        if match:
            return match.group(1)
            
        return ""
    
    def extract_flight_info(self, summary):
        """
        Extract flight information from SUMMARY line.
        Expected format: "LX1017 DUS to ZRH" or similar
        Returns: (airline_code, flight_number, from_airport, to_airport)
        """
        if not summary:
            return "", "", "", ""
            
        # Pattern to match flight format: AIRLINE_CODE + NUMBER + FROM + to + TO
        pattern = r'([A-Z]{1,3})(\d+)\s+([A-Z]{3})\s+to\s+([A-Z]{3})'
        match = re.search(pattern, summary)
        
        if match:
            airline_code = match.group(1)
            flight_number = match.group(2)
            from_airport = match.group(3)
            to_airport = match.group(4)
            return airline_code, f"{airline_code}{flight_number}", from_airport, to_airport
        
        return "", "", "", ""
    
    def extract_airline_name(self, description):
        """
        Extract airline name from description text.
        Look for airline names in the description.
        """
        if not description:
            return ""
            
        # Common airline patterns in descriptions
        airline_patterns = [
            r'SWISS\s+\d+',
            r'Lufthansa?\s+\d+',
            r'Egyptair\s+\d+',
            r'ITA Airways?\s+\d+',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+\d+'
        ]
        
        for pattern in airline_patterns:
            match = re.search(pattern, description)
            if match:
                if 'SWISS' in match.group(0):
                    return 'SWISS'
                elif 'Lufthansa' in match.group(0):
                    return 'Lufthansa'
                elif 'Egyptair' in match.group(0):
                    return 'Egyptair'
                elif 'ITA Airways' in match.group(0):
                    return 'ITA Airways'
                else:
                    # Extract airline name from the match
                    airline = re.sub(r'\s+\d+.*$', '', match.group(0))
                    return airline.strip()
        
        return ""
    
    def extract_aircraft_info(self, description):
        """
        Extract aircraft information from description if available.
        """
        if not description:
            return ""
            
        # Look for aircraft types in description
        aircraft_patterns = [
            r'(Airbus\s+A\d+(?:-\d+)?)',
            r'(Boeing\s+\d+(?:-\d+)?)',
            r'(Embraer\s+\d+)',
            r'(ATR\s+\d+)'
        ]
        
        for pattern in aircraft_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return ""
    
    def is_flight_event(self, summary):
        """
        Determine if an event is a flight based on the summary.
        Flight events have format like "LX1017 DUS to ZRH"
        """
        if not summary:
            return False
            
        # Check for flight pattern: airline code + number + airport codes
        pattern = r'[A-Z]{1,3}\d+\s+[A-Z]{3}\s+to\s+[A-Z]{3}'
        return bool(re.search(pattern, summary))
    
    def parse_ics_file(self, file_path):
        """
        Parse a single ICS file and extract flight events.
        """
        print(f"Parsing ICS file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return
        
        current_event = {}
        in_event = False
        
        for line in lines:
            line = line.strip()
            
            if line == 'BEGIN:VEVENT':
                in_event = True
                current_event = {}
                continue
            elif line == 'END:VEVENT':
                if in_event and self.is_flight_event(current_event.get('SUMMARY', '')):
                    self.process_flight_event(current_event)
                in_event = False
                current_event = {}
                continue
            
            if not in_event:
                continue
            
            # Parse event properties
            if ':' in line:
                key, value = line.split(':', 1)
                # Handle multi-line values (continuation lines start with space)
                if key.startswith(' ') and current_event:
                    # This is a continuation of the previous line
                    last_key = list(current_event.keys())[-1]
                    current_event[last_key] += line
                else:
                    # Remove parameters from key (e.g., DTSTART;VALUE=DATE -> DTSTART)
                    key_clean = key.split(';')[0]
                    current_event[key_clean] = value
    
    def process_flight_event(self, event):
        """
        Process a flight event and add it to the flights list.
        """
        summary = event.get('SUMMARY', '')
        description = event.get('DESCRIPTION', '')
        dtstart = event.get('DTSTART', '')
        location = event.get('LOCATION', '')
        
        # Extract flight information
        airline_code, flight_number, from_airport, to_airport = self.extract_flight_info(summary)
        
        if not from_airport or not to_airport:
            print(f"Warning: Could not extract airport codes from: {summary}")
            return
        
        # Extract additional information
        flight_date = self.parse_datetime(dtstart)
        airline_name = self.extract_airline_name(description)
        aircraft = self.extract_aircraft_info(description)
        
        # Create flight record in jetlovers format
        flight = {
            'id': len(self.flights) + 1,  # Will be reassigned later
            'date': flight_date,
            'from': from_airport,
            'to': to_airport,
            'miles': '',  # Not available in ICS data
            'airline': airline_name,
            'flightnum': flight_number,
            'aircraft': aircraft,
            'aircraft_reg': '',  # Not available in ICS data
            'class': '',  # Not available in ICS data
            'reason': '',  # Not available in ICS data
            'seat_type': '',  # Not available in ICS data
            'seat': ''  # Not available in ICS data
        }
        
        self.flights.append(flight)
        print(f"  Found flight: {flight_number} {from_airport} -> {to_airport} on {flight_date}")
    
    def parse_directory(self, directory_path):
        """
        Parse all ICS files in a directory.
        """
        directory = Path(directory_path)
        if not directory.exists():
            print(f"Error: Directory not found: {directory_path}")
            return False
        
        ics_files = list(directory.glob('*.ics'))
        if not ics_files:
            print(f"No ICS files found in: {directory_path}")
            return False
        
        print(f"Found {len(ics_files)} ICS files")
        
        for ics_file in ics_files:
            self.parse_ics_file(ics_file)
        
        return True
    
    def remove_duplicates(self):
        """
        Remove duplicate flights based on date, from, to, and flight number.
        """
        seen = set()
        unique_flights = []
        
        for flight in self.flights:
            key = (
                flight['date'],
                flight['from'],
                flight['to'],
                flight['flightnum']
            )
            
            if key not in seen:
                seen.add(key)
                unique_flights.append(flight)
            else:
                print(f"  Removed duplicate: {flight['flightnum']} {flight['from']} -> {flight['to']} on {flight['date']}")
        
        duplicates_removed = len(self.flights) - len(unique_flights)
        self.flights = unique_flights
        
        return duplicates_removed
    
    def save_to_csv(self, output_file):
        """
        Save flights to CSV file in jetlovers format.
        """
        if not self.flights:
            print("No flights to save")
            return False
        
        # Reassign sequential IDs
        for i, flight in enumerate(self.flights, 1):
            flight['id'] = i
        
        # Define jetlovers CSV columns
        fieldnames = ['id', 'date', 'from', 'to', 'miles', 'airline', 'flightnum', 
                     'aircraft', 'aircraft_reg', 'class', 'reason', 'seat_type', 'seat']
        
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.flights)
            
            print(f"Successfully saved {len(self.flights)} flights to: {output_file}")
            return True
        
        except Exception as e:
            print(f"Error saving CSV file: {e}")
            return False


def main():
    """
    Main entry point for the script.
    """
    parser = argparse.ArgumentParser(description='Parse TripIt ICS files and extract flight data to jetlovers CSV format')
    parser.add_argument('--input-dir', default='tripit', 
                       help='Directory containing ICS files (default: tripit)')
    parser.add_argument('--output', default='tripit_flights.csv',
                       help='Output CSV file path (default: tripit_flights.csv)')
    
    args = parser.parse_args()
    
    # Check if input directory exists
    if not os.path.exists(args.input_dir):
        print(f"Error: Input directory not found: {args.input_dir}")
        sys.exit(1)
    
    # Create parser and process files
    parser_obj = ICSFlightParser()
    
    print("Starting TripIt ICS flight extraction...")
    success = parser_obj.parse_directory(args.input_dir)
    
    if not success:
        print("Failed to parse ICS files")
        sys.exit(1)
    
    print(f"\nExtracted {len(parser_obj.flights)} flights from ICS files")
    
    # Remove duplicates
    if parser_obj.flights:
        print("Removing duplicates...")
        duplicates_removed = parser_obj.remove_duplicates()
        print(f"Removed {duplicates_removed} duplicate flights")
        print(f"Final count: {len(parser_obj.flights)} unique flights")
    
    # Save to CSV
    success = parser_obj.save_to_csv(args.output)
    
    if success:
        print(f"\nExtraction completed successfully!")
        print(f"Flight data saved to: {args.output}")
        print(f"Format: jetlovers CSV (id,date,from,to,miles,airline,flightnum,aircraft,aircraft_reg,class,reason,seat_type,seat)")
    else:
        print("\nExtraction failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
