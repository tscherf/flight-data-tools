# Quick Start Guide - Flight Data Processor

## 🎯 One Command to Rule Them All

Process all your flight data from multiple sources (Jetlovers, FlightRadar24, TripIt) into one clean, duplicate-free CSV file (using the Jetlovers format) that can be imported into Flighty. 

```bash
cd ~/flights
python3 -m venv venv
source venv/bin/activate
python3 -m pip install pandas
python3 process_all_flights.py --verify
```

**Done!** Your clean flight data is ready in `cleaned_flights.csv` ✨

---

## 📊 What Just Happened?

```
Input Sources:
├─ jetlovers.csv
├─ flightradar24.csv
└─ tripit_flights.csv (optional - see TripIt Parser below)

Processing Pipeline:
├─ Step 1: Merge all sources
├─ Step 2: Remove same-day dupes
└─ Step 3: Remove consecutive dupes

✓ Final Output: cleaned_flights.csv
```

---

## ✈️ TripIt ICS Parser (Optional)

If you have flight data from TripIt, you can extract it first:

```bash
# Place your TripIt ICS exports in the tripit/ directory
mkdir -p tripit
# Copy your .ics files to tripit/

# Extract flights from TripIt ICS files
python3 parse_tripit_ics.py

# Result: tripit_flights.csv (in jetlovers format)
```

**Output:** Creates `tripit_flights.csv` that you can use with other sources.

**See:** `README_tripit_parser.md` for full documentation.

---

## 📁 Output Format

**File:** `cleaned_flights.csv`  
**Format:** Standard jetlovers CSV

```csv
id,date,from,to,miles,airline,flightnum,aircraft,aircraft_reg,class,reason,seat_type,seat
1,2011-06-15,DUS,MUC,306,Lufthansa,LH118,Airbus A321,D-AISQ,Business,Business,,
...
```

---

## 🎛️ Command Options

### Basic Usage
```bash
# Process with default files (jetlovers.csv, flightradar24.csv)
python3 process_all_flights.py
```

### With Verification
```bash
# Add --verify to check for remaining duplicates
python3 process_all_flights.py --verify
```

### Verbose Mode
```bash
# Show detailed processing information
python3 process_all_flights.py --verbose --verify
```

### Get Help
```bash
python3 process_all_flights.py --help
```

**Note:** The script always uses these fixed filenames:
- Input: `jetlovers.csv`, `flightradar24.csv`
- Output: `cleaned_flights.csv`

---

## 🔄 Future Updates

When you get new flight data:

1. **Add to source files:**
   ```bash
   # Add new flights to jetlovers.csv or flightradar24.csv
   # OR extract from new TripIt ICS files:
   python3 parse_tripit_ics.py
   ```

2. **Run the processor:**
   ```bash
   python3 process_all_flights.py --verify
   ```

3. **Get updated results:**
   - Fresh `cleaned_flights.csv` with all flights
   - Automatically deduplicated
   - Ready to use!


---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `QUICKSTART.md` | This file - quick reference |
| `README_process_all_flights.md` | Flight processor documentation |
| `README_tripit_parser.md` | TripIt ICS parser documentation |
| `README_flighty_converter.md` | Flighty converter documentation |
| `parse_tripit_ics.py` | TripIt ICS parser script |
| `process_all_flights.py` | Main flight processor script |

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'pandas'"
```bash
# Make sure virtual environment is activated
source path/to/venv/bin/activate
```

### "Error: Input file not found"
```bash
# Check that your source files exist
ls -la jetlovers.csv flightradar24.csv
```

### "Warning: Could not read file"
```bash
# Verify CSV files are valid
head -5 jetlovers.csv
head -5 flightradar24.csv
```

### Script Works But Verification Fails
If verification shows remaining duplicates, these might be legitimate:
- Same route flown multiple times per day
- Codeshare flights (same flight, different numbers)
- Legitimate consecutive-day travel

### TripIt Parser Issues

**"No ICS files found":**
```bash
# Check files are in correct location with .ics extension
ls -la tripit/*.ics
```

**"Could not extract airport codes":**
- TripIt events must follow format: `XX#### AAA to BBB`
- Example: `LX1017 DUS to ZRH`
- Non-matching events will be skipped

---

## 💡 Pro Tips

### Tip 1: Always Use --verify
```bash
python3 process_all_flights.py --verify
```
This ensures your output is clean and catches any edge cases.

### Tip 2: Backup Your Data
```bash
# Before processing, backup originals
cp jetlovers.csv jetlovers_backup.csv
cp flightradar24.csv flightradar24_backup.csv
```

### Tip 3: Check Output Quality
```bash
# Quick stats on your cleaned data
wc -l cleaned_flights.csv
head -10 cleaned_flights.csv
tail -10 cleaned_flights.csv
```

### Tip 4: Organize Your Data
```bash
# Keep your source files organized
# The script always looks for:
#   - jetlovers.csv
#   - flightradar24.csv
# And outputs to:
#   - cleaned_flights.csv
```

### Tip 5: Using TripIt Data
```bash
# TripIt workflow:
# 1. Export ICS from TripIt, save to tripit/
# 2. Parse ICS files
python3 parse_tripit_ics.py

# 3. Add tripit_flights.csv to your sources
# 4. Process everything together
python3 process_all_flights.py --verify
```

---

## ✅ Success Indicators

When the script completes successfully, you'll see:

```
✓ SUCCESS: No consecutive day duplicates found!
✓ SUCCESS: No same-day duplicates found!
✓ Data is clean and ready to use!

======================================================================
ALL DONE! 🎉
======================================================================
Your clean flight data is ready: cleaned_flights.csv
======================================================================
```

---

## 🚀 Next Steps

1. ✅ **Your data is ready** - Use `cleaned_flights.csv` for analysis, reports, or apps
2. 📊 **Analyze your flights** - Import into Excel, Google Sheets, or data analysis tools
3. 🗑️ **Clean up** - Optionally remove old intermediate files:
   ```bash
   rm merged_flights.csv deduplicated_flights.csv
   ```
4. 📖 **Learn more** - Read `README_process_all_flights.md` for advanced usage

---

## 📞 Quick Reference

| Command | Purpose |
|---------|---------|
| `python3 parse_tripit_ics.py` | Extract flights from TripIt ICS |
| `python3 parse_tripit_ics.py --help` | TripIt parser options |
| `python3 process_all_flights.py` | Basic processing |
| `python3 process_all_flights.py --verify` | Process + verify |
| `python3 process_all_flights.py --verbose` | Detailed progress |
| `python3 process_all_flights.py --help` | Show all options |

---

## VERSION

**Version:** 1.0  
**Author:** Thorsten Scherf <tscherf@gmail.com>

---

## License

This project is licensed under the terms of the GNU General Public License v3.0 (GPL-3.0).  
See the [LICENSE](./LICENSE) file for the full license text.

---

**Need help?** 
- Main processor: `README_process_all_flights.md`
- TripIt parser: `README_tripit_parser.md`
- Flighty converter: `README_flighty_converter.md`

