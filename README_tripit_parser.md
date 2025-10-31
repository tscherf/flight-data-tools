# TripIt ICS Flight Parser - Documentation

## Overview

The **TripIt ICS Flight Parser** extracts flight information from TripIt calendar exports (ICS files) and converts them into the standard jetlovers CSV format. This allows you to easily import your TripIt flight history into other flight tracking applications (like Flighty) or merge it with other flight data sources.

---

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Input Format](#input-format)
- [Output Format](#output-format)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)
- [Integration with Other Scripts](#integration-with-other-scripts)
- [Limitations](#limitations)

---

## Features

✅ **ICS File Parsing** - Extracts flight events from TripIt calendar exports  
✅ **Flight Detection** - Automatically identifies flight events by pattern matching  
✅ **Airport Code Extraction** - Parses departure and arrival airport codes  
✅ **Flight Number Parsing** - Extracts airline codes and flight numbers  
✅ **Airline Name Detection** - Identifies airline names from descriptions  
✅ **Aircraft Type Extraction** - Captures aircraft information when available  
✅ **Date Parsing** - Handles various ICS datetime formats  
✅ **Duplicate Removal** - Automatically removes duplicate flight entries  
✅ **Jetlovers Format** - Outputs in standard jetlovers CSV format for compatibility  
✅ **Batch Processing** - Processes all ICS files in a directory  

---

## Requirements

### Python Version
- Python 3.6 or higher

### Dependencies
- **Standard Library Only** - No external packages required!
  - `re` - Regular expression operations
  - `csv` - CSV file handling
  - `datetime` - Date and time parsing
  - `argparse` - Command-line argument parsing
  - `pathlib` - File path operations

---

## Quick Start

### 1. Prepare Your ICS Files

Export your flight data from TripIt and place the ICS files in the `tripit` directory:

```bash
mkdir -p tripit
# Copy your TripIt ICS exports to tripit/
```

### 2. Run the Parser

```bash
python3 parse_tripit_ics.py
```

### 3. Output

Your flight data will be saved to `tripit_flights.csv` in jetlovers format, ready to use!

---

## Usage

### Basic Usage

```bash
# Use defaults (input: tripit/, output: tripit_flights.csv)
python3 parse_tripit_ics.py
```

### Custom Input Directory

```bash
# Specify a different directory containing ICS files
python3 parse_tripit_ics.py --input-dir /path/to/ics/files
```

### Custom Output File

```bash
# Specify a different output file name
python3 parse_tripit_ics.py --output my_flights.csv
```

### Combined Options

```bash
# Custom input directory and output file
python3 parse_tripit_ics.py --input-dir ~/Documents/tripit --output tripit_2024.csv
```

### Get Help

```bash
python3 parse_tripit_ics.py --help
```

---

## Input Format

### TripIt ICS File Structure

The parser expects ICS calendar files exported from TripIt. Flight events should have the following characteristics:

#### Required Format in SUMMARY Line
```
AIRLINE_CODE + FLIGHT_NUMBER + SPACE + FROM_CODE + " to " + TO_CODE
```

**Examples:**
- `LX1017 DUS to ZRH` (SWISS flight)
- `LH118 MUC to DUS` (Lufthansa flight)
- `MS778 CAI to DUS` (Egyptair flight)

#### ICS Event Structure
```
BEGIN:VEVENT
DTSTART:20240315T120000Z
SUMMARY:LX1017 DUS to ZRH
DESCRIPTION:SWISS 1017\nAirbus A320\n...
LOCATION:Dusseldorf (DUS)
...
END:VEVENT
```

### Supported Information

The parser extracts the following information when available:

| Field | Source | Notes |
|-------|--------|-------|
| Flight Date | `DTSTART` | Converted to YYYY-MM-DD format |
| From Airport | `SUMMARY` | 3-letter IATA code |
| To Airport | `SUMMARY` | 3-letter IATA code |
| Airline Code | `SUMMARY` | 1-3 letter code (e.g., LX, LH) |
| Flight Number | `SUMMARY` | Full flight number with airline code |
| Airline Name | `DESCRIPTION` | Full airline name if present |
| Aircraft Type | `DESCRIPTION` | Aircraft model if mentioned |

### Not Available from ICS

The following fields will be empty (ICS files don't contain this data):
- Miles/Distance
- Aircraft Registration
- Cabin Class
- Reason for Travel
- Seat Type
- Seat Number

---

## Output Format

### Jetlovers CSV Format

The output file uses the standard jetlovers CSV format:

```csv
id,date,from,to,miles,airline,flightnum,aircraft,aircraft_reg,class,reason,seat_type,seat
1,2024-03-15,DUS,ZRH,,SWISS,LX1017,Airbus A320,,,,
2,2024-03-20,ZRH,CAI,,SWISS,LX2830,Airbus A321,,,,
3,2024-03-27,CAI,DUS,,Egyptair,MS778,Boeing 737,,,,
```

### Field Descriptions

| Field | Description | Example |
|-------|-------------|---------|
| `id` | Sequential flight ID | `1`, `2`, `3` |
| `date` | Flight date (YYYY-MM-DD) | `2024-03-15` |
| `from` | Departure airport code | `DUS` |
| `to` | Arrival airport code | `ZRH` |
| `miles` | Distance in miles | _(empty)_ |
| `airline` | Airline name | `SWISS` |
| `flightnum` | Flight number with code | `LX1017` |
| `aircraft` | Aircraft type | `Airbus A320` |
| `aircraft_reg` | Aircraft registration | _(empty)_ |
| `class` | Cabin class | _(empty)_ |
| `reason` | Travel reason | _(empty)_ |
| `seat_type` | Seat type | _(empty)_ |
| `seat` | Seat number | _(empty)_ |

---

## Examples

### Example 1: Basic Usage

```bash
$ python3 parse_tripit_ics.py

Starting TripIt ICS flight extraction...
Parsing ICS file: tripit/tripit_Jan16_to_Jan25.ics
  Found flight: LX1017 DUS -> ZRH on 2024-01-15
  Found flight: LX2830 ZRH -> CAI on 2024-01-20
  Found flight: MS778 CAI -> DUS on 2024-01-27

Extracted 3 flights from ICS files

Removing duplicates...
Removed 0 duplicate flights
Final count: 3 unique flights
Successfully saved 3 flights to: tripit_flights.csv

Extraction completed successfully!
Flight data saved to: tripit_flights.csv
```

### Example 2: Custom Directories

```bash
$ python3 parse_tripit_ics.py --input-dir ~/Downloads/tripit_exports --output flights_2024.csv

Starting TripIt ICS flight extraction...
Found 5 ICS files
Parsing ICS file: ~/Downloads/tripit_exports/trip_march_2024.ics
  Found flight: LH118 MUC -> DUS on 2024-03-15
  ...
Successfully saved 12 flights to: flights_2024.csv
```

### Example 3: Multiple ICS Files

```bash
$ ls tripit/
tripit_2023.ics
tripit_2024_q1.ics
tripit_2024_q2.ics

$ python3 parse_tripit_ics.py

Starting TripIt ICS flight extraction...
Found 3 ICS files
Parsing ICS file: tripit/tripit_2023.ics
  Found flight: LX1017 DUS -> ZRH on 2023-12-20
  ...
Parsing ICS file: tripit/tripit_2024_q1.ics
  Found flight: LH118 MUC -> DUS on 2024-02-10
  ...
Parsing ICS file: tripit/tripit_2024_q2.ics
  Found flight: AZ401 FCO -> CAI on 2024-04-15
  ...

Extracted 45 flights from ICS files
Removed 2 duplicate flights
Final count: 43 unique flights
```

---

## Troubleshooting

### Problem: "No ICS files found"

**Symptom:**
```
No ICS files found in: tripit
```

**Solution:**
- Verify ICS files are in the correct directory
- Check file extensions are `.ics` (lowercase)
- Use `--input-dir` to specify correct path

```bash
ls -la tripit/*.ics
python3 parse_tripit_ics.py --input-dir /correct/path
```

### Problem: "Could not extract airport codes"

**Symptom:**
```
Warning: Could not extract airport codes from: Flight to Paris
```

**Cause:**
The event summary doesn't match the expected flight format.

**Solution:**
TripIt events must follow the format: `AIRLINE_CODE + NUMBER + FROM + to + TO`

Example of correct format: `AF1234 CDG to ORY`

### Problem: Missing Airline Names

**Symptom:**
Airline field is empty in output CSV

**Cause:**
Airline name not found in the ICS `DESCRIPTION` field

**Solution:**
The parser looks for airline names in the description. If missing, you can:
1. Manually add airline names after export
2. Use the flight number to lookup airline information
3. Merge with other data sources that have airline names

### Problem: Missing Aircraft Types

**Symptom:**
Aircraft field is empty in output CSV

**Cause:**
Aircraft type not mentioned in ICS description

**Solution:**
TripIt ICS files may not always include aircraft information. You can:
1. Manually add aircraft types after export
2. Use flight tracking APIs to enrich the data
3. Merge with FlightRadar24 or other sources

### Problem: Duplicate Flights Not Removed

**Symptom:**
Same flight appears multiple times in output

**Cause:**
Flights might have slightly different data (different times, descriptions)

**Solution:**
The parser only removes exact duplicates (same date, airports, and flight number). If you need more aggressive deduplication, use the `process_all_flights.py` script.

### Problem: Incorrect Date Format

**Symptom:**
Dates appear empty or incorrect in output

**Cause:**
Unusual ICS datetime format not recognized

**Solution:**
Check your ICS file format. The parser supports:
- `YYYYMMDD`
- `YYYYMMDDTHHMMSS`
- With timezone suffixes (Z, +0100, etc.)

If you have a different format, please report it for support.

---

## Integration with Other Scripts

### Workflow: TripIt → Process All Flights

The TripIt parser integrates seamlessly with the flight processing pipeline:

```bash
# Step 1: Export from TripIt to CSV
python3 parse_tripit_ics.py

# Step 2: Process all sources together
python3 process_all_flights.py --verify
```

### Using TripIt Data with Other Sources

After running the TripIt parser, you can combine the data with other sources:

```python
import pandas as pd

# Load all sources
tripit = pd.read_csv('tripit_flights.csv')
jetlovers = pd.read_csv('jetlovers.csv')
fr24 = pd.read_csv('flightradar24.csv')

# Combine them
all_flights = pd.concat([tripit, jetlovers, fr24], ignore_index=True)
all_flights.to_csv('combined_flights.csv', index=False)
```

### Adding TripIt to process_all_flights.py

You can modify `process_all_flights.py` to automatically include TripIt data:

1. First run the TripIt parser to create `tripit_flights.csv`
2. Edit `process_all_flights.py` to add tripit_flights.csv as a source
3. Process all sources together

---

## Limitations

### Data Availability

⚠️ **Limited Information**: ICS files from TripIt contain basic flight information only. The following fields will be empty:
- Miles/Distance
- Aircraft Registration
- Cabin Class
- Travel Reason
- Seat Type
- Seat Number

### Format Requirements

⚠️ **Strict Pattern Matching**: The parser requires flight summaries to follow the exact pattern:
```
AIRLINE_CODE + NUMBER + FROM + to + TO
```

Events that don't match this pattern will be skipped.

### Date Handling

⚠️ **Date Only**: The parser extracts only the date component, not the time. All flights are recorded as occurring on their departure date.

### Airline Detection

⚠️ **Limited Airline Database**: The parser recognizes common airline patterns but may not identify all airlines correctly. Airline names depend on how they're mentioned in the ICS description.

### Aircraft Information

⚠️ **Optional Field**: Aircraft types are extracted when mentioned in descriptions using common patterns (Airbus A320, Boeing 737, etc.). Less common aircraft types might not be recognized.

---

## Advanced Usage

### Programmatic Use

You can import and use the parser in your own Python scripts:

```python
from parse_tripit_ics import ICSFlightParser

# Create parser instance
parser = ICSFlightParser()

# Parse ICS files
parser.parse_directory('tripit')

# Access flight data
for flight in parser.flights:
    print(f"{flight['flightnum']}: {flight['from']} -> {flight['to']}")

# Remove duplicates
parser.remove_duplicates()

# Save to CSV
parser.save_to_csv('output.csv')
```

### Custom Processing

You can extend the parser for custom needs:

```python
from parse_tripit_ics import ICSFlightParser

class CustomParser(ICSFlightParser):
    def extract_airline_name(self, description):
        # Add custom airline detection logic
        custom_airlines = {
            'LX': 'Swiss International Air Lines',
            'LH': 'Deutsche Lufthansa AG',
        }
        # Your custom logic here
        return super().extract_airline_name(description)
```

---

## File Structure

```
flights/
├── tripit/                      # Input directory for ICS files
│   ├── tripit_2023.ics
│   ├── tripit_2024_q1.ics
│   └── tripit_2024_q2.ics
├── parse_tripit_ics.py         # This script
├── tripit_flights.csv          # Output file (created by script)
└── README_tripit_parser.md     # This documentation
```

---

## Script Details

### Class: ICSFlightParser

**Methods:**

| Method | Description |
|--------|-------------|
| `parse_datetime(dt_string)` | Parse ICS datetime to YYYY-MM-DD |
| `extract_airport_code(location)` | Extract 3-letter airport code |
| `extract_flight_info(summary)` | Parse airline code, number, airports |
| `extract_airline_name(description)` | Find airline name in description |
| `extract_aircraft_info(description)` | Find aircraft type in description |
| `is_flight_event(summary)` | Check if event is a flight |
| `parse_ics_file(file_path)` | Parse single ICS file |
| `parse_directory(directory_path)` | Parse all ICS in directory |
| `remove_duplicates()` | Remove duplicate flights |
| `save_to_csv(output_file)` | Save flights to CSV |

---

## Performance

### Processing Speed

- **Small datasets** (< 50 flights): < 1 second
- **Medium datasets** (50-500 flights): 1-2 seconds
- **Large datasets** (> 500 flights): 2-5 seconds

### Memory Usage

- Minimal memory footprint
- Processes files line-by-line
- Suitable for large ICS files

---

## Related Documentation

| File | Description |
|------|-------------|
| `README_tripit_parser.md` | This document |
| `README_process_all_flights.md` | Flight data processor docs |
| `README_flighty_converter.md` | Flighty converter docs |
| `QUICKSTART.md` | Quick reference guide |

---

## License

This project is licensed under the terms of the GNU General Public License v3.0 (GPL-3.0).  
See the [LICENSE](./LICENSE) file for the full license text.

---

## VERSION

**Version:** 1.0  
**Author:** Thorsten Scherf <tscherf@gmail.com>

