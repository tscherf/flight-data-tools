# Flighty to FlightRadar24 Converter

This script converts flight data from Flighty export format to FlightRadar24 CSV format.

## Overview

The `convert_flighty_to_fr24.py` script reads a Flighty export CSV file and converts it to match the format used by FlightRadar24, making it easier to import flight data or work with tools that expect the FR24 format.

## Installation

Make sure you have the required dependencies installed. See `QUICKSTART.md` for details.


## Usage

### Basic Usage

Convert with default files:

```bash
python convert_flighty_to_fr24.py
```

This will:
- Read from `FlightyExport-2025-10-31.csv` (default input)
- Write to `flighty_converted_to_fr24.csv` (default output)

### Custom Input/Output Files

Specify custom input and output files:

```bash
python convert_flighty_to_fr24.py input.csv output.csv
```

### Command-Line Options

```bash
python convert_flighty_to_fr24.py --help
```

**Options:**
- `input_file` - Path to Flighty export CSV (default: `FlightyExport-2025-10-31.csv`)
- `output_file` - Path to output FR24 CSV (default: `flighty_converted_to_fr24.csv`)
- `--include-canceled` - Include canceled flights in output (by default they are excluded)

### Examples

1. **Convert with default settings:**
   ```bash
   python convert_flighty_to_fr24.py
   ```

2. **Convert specific file:**
   ```bash
   python convert_flighty_to_fr24.py MyFlightyExport.csv converted_output.csv
   ```

3. **Include canceled flights:**
   ```bash
   python convert_flighty_to_fr24.py --include-canceled
   ```

## Data Mapping

The script maps data from Flighty format to FlightRadar24 format as follows:

| Flighty Field | FR24 Field | Notes |
|---------------|------------|-------|
| Date | Date | Direct mapping |
| Airline + Flight | Flight number | Combined (e.g., "DLH" + "846" → "DLH846") |
| From | From | Airport code |
| To | To | Airport code |
| Gate Departure (Scheduled) | Dep time | Extracts time only (HH:MM:SS) |
| Gate Arrival (Scheduled) | Arr time | Extracts time only (HH:MM:SS) |
| Calculated | Duration | Calculated from dep/arr times |
| Airline | Airline | Converted to full name format |
| Aircraft Type Name | Aircraft | Formatted for FR24 |
| Tail Number | Registration | Direct mapping |
| Seat | Seat number | Direct mapping |
| Cabin Class | Seat type | Numeric code |
| - | Flight class | Default: 0 |
| Flight Reason | Flight reason | Numeric code (default: 2 for business) |
| Notes | Note | Direct mapping |
| - | Dep_id, Arr_id, Airline_id, Aircraft_id | Set to 0 (requires lookup table) |

## Airline Code Mappings

The script includes mappings for common airlines:

- DLH → Lufthansa (LH/DLH)
- BAW → British Airways (BA/BAW)
- UAL → United Airlines (UA/UAL)
- DAL → Delta Air Lines (DL/DAL)
- SWR → Swiss (LX/SWR)
- AUA → Austrian Airlines (OS/AUA)
- BER → Air Berlin (AB/BER)
- RYR → Ryanair (FR/RYR)
- SIA → Singapore Airlines (SQ/SIA)
- LOT → LOT (LO/LOT)
- And more...

## Output Format

The output CSV follows the FlightRadar24 format with these columns:

1. Date
2. Flight number
3. From
4. To
5. Dep time
6. Arr time
7. Duration
8. Airline
9. Aircraft
10. Registration
11. Seat number
12. Seat type
13. Flight class
14. Flight reason
15. Note
16. Dep_id
17. Arr_id
18. Airline_id
19. Aircraft_id

## Features

- **Automatic time extraction** - Parses ISO format timestamps and extracts time components
- **Duration calculation** - Automatically calculates flight duration from departure and arrival times
- **Handles overnight flights** - Correctly calculates duration for flights crossing midnight
- **Airline name formatting** - Converts airline codes to full names with IATA/ICAO codes
- **Canceled flight filtering** - By default excludes canceled flights (can be overridden)
- **Error handling** - Gracefully handles missing or malformed data

## Limitations

- Airport IDs (Dep_id, Arr_id) are set to 0 and require a separate lookup table
- Airline IDs and Aircraft IDs are set to 0 and require a separate lookup table
- Not all airline codes are pre-mapped (unmapped airlines will use generic format)
- Aircraft details are simplified compared to full FR24 format

## Example Output

```csv
Date,Flight number,From,To,Dep time,Arr time,Duration,Airline,Aircraft,Registration,Seat number,Seat type,Flight class,Flight reason,Note,Dep_id,Arr_id,Airline_id,Aircraft_id
2011-10-07,DLH2025,DUS,MUC,07:30:00,08:40:00,01:10:00,Lufthansa (LH/DLH), (),,,0,0,2,,0,0,0,0
2011-10-07,DLH2022,MUC,DUS,19:45:00,20:55:00,01:10:00,Lufthansa (LH/DLH), (),,,0,0,2,,0,0,0,0
```

## Troubleshooting

### File Not Found Error
Make sure the input file exists and the path is correct.

### Time Parsing Warnings
If you see warnings about parsing times, the script will default to `00:00:00` for those entries.

### Duration Calculation Issues
Overnight flights are handled automatically. If you see incorrect durations, check that both departure and arrival times are present in the source data.

## Related Files

- `FlightyExport.csv` - Sample Flighty export (input)
- `flightradar24.csv` - Sample FlightRadar24 format (reference)
- `flighty_converted_to_fr24.csv` - Conversion output

## Version

**Version:** 1.0  
**Author:** Thorsten Scherf <tscherf@gmail.com>

Created for flight data management and conversion tasks.

## License

This project is licensed under the terms of the GNU General Public License v3.0 (GPL-3.0).  
See the [LICENSE](./LICENSE) file for the full license text.

