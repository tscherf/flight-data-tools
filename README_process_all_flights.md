# Comprehensive Flight Data Processor

## Overview

`process_all_flights.py` is an all-in-one script that combines the functionality of three separate scripts into a single, streamlined workflow:

1. **Merging** - Combines flight data from multiple sources (jetlovers.csv, flightradar24.csv)
2. **Deduplication** - Removes duplicate flights on the same day with the same route
3. **Final Cleanup** - Eliminates consecutive day duplicates and other anomalies

The result is a single, clean CSV file containing all your flight data without any duplicates or errors.

## Features

✅ **Automatic Format Conversion** - Converts FlightRadar24 format to standard format  
✅ **Intelligent Merging** - Combines partial flight records to create complete entries  
✅ **Duplicate Detection** - Removes same-day and consecutive-day duplicates  
✅ **Data Quality** - Fills missing fields from multiple sources  
✅ **Progress Reporting** - Shows detailed statistics at each step  
✅ **Verification** - Optional verification of output data quality  

## Requirements

Make sure you have the required dependencies installed. See `QUICKSTART.md` for details.


## Usage

### Basic Usage

```bash
python process_all_flights.py
```

This will:
- Read from `jetlovers.csv` and `flightradar24.csv`
- Output to `cleaned_flights.csv`

### With Verification

```bash
python process_all_flights.py --verify
```

This adds an additional verification step to check for any remaining duplicates.

### Verbose Mode

```bash
python process_all_flights.py --verbose --verify
```

Show detailed processing information at each step.

### Full Command-Line Options

```bash
python process_all_flights.py --help
```

#### Available Options:

- `--verify` - Verify output for remaining duplicates
- `--verbose` - Show detailed processing information

#### Fixed Filenames:

The script always uses these filenames:
- **Input:** `jetlovers.csv`, `flightradar24.csv`
- **Output:** `cleaned_flights.csv`

## Processing Steps

### Step 1: Merging Flight Data

The script reads flight data from multiple sources and converts them to a standardized format:

**jetlovers.csv format:**
```
id,date,from,to,miles,airline,flightnum,aircraft,aircraft_reg,class,reason,seat_type,seat
```

**flightradar24.csv format:**
```
Date,Flight number,From,To,Dep time,Arr time,Duration,Airline,Aircraft,Registration,Seat number,Seat type,Flight class,Flight reason,Note,Dep_id,Arr_id,Airline_id,Aircraft_id
```

The script automatically:
- Extracts airport codes from FlightRadar24's verbose format (e.g., "Philadelphia (PHL/KPHL)" → "PHL")
- Extracts airline names (e.g., "Lufthansa (LH/DLH)" → "Lufthansa")
- Standardizes aircraft names
- Combines all data into a single format

### Step 2: Same-Day Deduplication

Identifies and merges duplicate flights that have:
- Same date
- Same departure airport
- Same destination airport

When duplicates are found, the script:
- Merges information from all duplicate records
- Keeps the most complete data (fills in missing fields)
- Preserves all non-empty values

**Example:**
```
Before:
ID 1: 2024-01-15, JFK→LAX, United, (missing flight number)
ID 2: 2024-01-15, JFK→LAX, United, UA123

After:
ID 1: 2024-01-15, JFK→LAX, United, UA123
```

### Step 3: Consecutive Day Cleanup

Removes duplicate entries where the same flight appears on consecutive days, which can happen due to:
- Data entry errors
- Timezone issues
- Multiple data sources

The script:
- Identifies flights with same route, airline, and flight number on consecutive days
- Keeps the more complete record
- Merges any unique information from both records

**Example:**
```
Before:
2024-01-15, JFK→LAX, UA123 (missing seat)
2024-01-16, JFK→LAX, UA123, seat 12A

After:
2024-01-16, JFK→LAX, UA123, seat 12A  (kept the more complete record)
```

## Output Format

The output CSV file (`cleaned_flights.csv` by default) uses the jetlovers format:

```csv
id,date,from,to,miles,airline,flightnum,aircraft,aircraft_reg,class,reason,seat_type,seat
1,2024-01-15,JFK,LAX,2469,United,UA123,Boeing 737-800,N12345,Economy,Business,Window,12A
2,2024-01-20,LAX,SFO,337,United,UA456,Airbus A320,N67890,Economy,Personal,Aisle,15C
...
```

### Column Descriptions:

- `id` - Sequential identifier (reassigned after deduplication)
- `date` - Flight date (YYYY-MM-DD format)
- `from` - Departure airport (3-letter IATA code)
- `to` - Arrival airport (3-letter IATA code)
- `miles` - Distance in miles (may be empty)
- `airline` - Airline name
- `flightnum` - Flight number (e.g., UA123)
- `aircraft` - Aircraft type (e.g., Boeing 737-800)
- `aircraft_reg` - Aircraft registration (e.g., N12345)
- `class` - Travel class (Economy, Business, First)
- `reason` - Flight reason (Business, Personal, etc.)
- `seat_type` - Seat type (Window, Aisle, Middle)
- `seat` - Seat number (e.g., 12A)

## Statistics and Reporting

The script provides detailed statistics at each step:

```
=== STEP 1: MERGING FLIGHT DATA ===
✓ Loaded 250 flights from jetlovers.csv
✓ Loaded 175 flights from flightradar24.csv
✓ Combined dataset: 425 total flights

=== STEP 2: DEDUPLICATING SAME-DAY FLIGHTS ===
✓ Found 15 groups with duplicates
✓ Removed: 15 duplicate records

=== STEP 3: CLEANING UP CONSECUTIVE DAY DUPLICATES ===
✓ Removed: 8 consecutive duplicates

=== PROCESSING COMPLETE ===
✓ Initial records: 425
✓ Final cleaned records: 402
✓ Total duplicates removed: 23
✓ Data quality: 94.6% unique flights
```

## Verification

When run with `--verify`, the script performs additional checks:

```bash
python process_all_flights.py --verify
```

This will:
- Check for any remaining consecutive day duplicates
- Check for any remaining same-day duplicates
- Report data quality metrics
- Confirm the output is clean

## Comparison with Individual Scripts

This unified script replaces the need to run three separate scripts:

### Old Workflow:
```bash
python merge_flights.py --output merged_flights.csv
python deduplicate_flights.py --input merged_flights.csv --output deduplicated_flights.csv
python final_cleanup_duplicates.py --input deduplicated_flights.csv --output final_cleaned_flights.csv
```
Creates: `merged_flights.csv`, `deduplicated_flights.csv`, `final_cleaned_flights.csv`

### New Workflow:
```bash
python process_all_flights.py --verify
```
Creates: `cleaned_flights.csv` (ready to use!)

**Benefits:**
- ✅ Single command instead of three
- ✅ No intermediate files to manage
- ✅ Automatic error detection at each step
- ✅ Comprehensive statistics
- ✅ Built-in verification

## Troubleshooting

### "Error: Input file not found"

Make sure your input files exist:
```bash
ls -la jetlovers.csv flightradar24.csv
```

### "Warning: Could not read file"

Check that your CSV files are properly formatted and not corrupted. You can inspect them:
```bash
head -5 jetlovers.csv
```

### "No flight data to process"

Ensure at least one input file exists and contains valid data.

### Remaining Duplicates After Processing

If verification shows remaining duplicates, these may be legitimate flights. For example:
- Same route flown multiple times per day
- Codeshare flights with different flight numbers
- Legitimate consecutive-day travel on the same route

## Advanced Usage

### Processing Only Specific Sources

If you only have one data source, the script will work fine. Simply ensure that at least one of these files exists:
- `jetlovers.csv`
- `flightradar24.csv`

The script will automatically handle missing source files gracefully.

## Data Quality Metrics

The script reports completeness for key fields:
- **airline**: Percentage of flights with airline information
- **flightnum**: Percentage of flights with flight numbers
- **miles**: Percentage of flights with distance data
- **aircraft**: Percentage of flights with aircraft type

Typical results:
```
Data Completeness:
  airline     : 395/402 (98.3%)
  flightnum   : 378/402 (94.0%)
  miles       : 245/402 (60.9%)
  aircraft    : 312/402 (77.6%)
```

## License

This project is licensed under the terms of the GNU General Public License v3.0 (GPL-3.0).  
See the [LICENSE](./LICENSE) file for the full license text.

## Support

For issues or questions:
1. Check that input files are in the correct format
2. Run with `--verify` to check output quality
3. Review the statistics output for clues about data issues

## Version

**Version:** 1.0  
**Author:** Thorsten Scherf <tscherf@gmail.com>

