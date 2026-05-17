#!/usr/bin/env python3
"""
CSV to TXT Chunk Converter
Extracts id and english_text columns, splits into chunks of 1000 rows,
and saves as formatted TXT files.
"""

import csv
import os
import sys
from pathlib import Path


def get_user_inputs():
    """Prompt user for input file and output directory."""
    print("=" * 60)
    print("CSV to TXT Chunk Converter")
    print("=" * 60)
    
    # Get input file path
    while True:
        input_file = input("\nEnter the full path to the input CSV file: ").strip()
        # Remove quotes if user pasted with quotes
        input_file = input_file.strip('"').strip("'")
        
        if not input_file:
            print("❌ Error: File path cannot be empty. Please try again.")
            continue
            
        if not os.path.exists(input_file):
            print(f"❌ Error: File not found: {input_file}")
            print("   Please check the path and try again.")
            continue
            
        if not input_file.lower().endswith('.csv'):
            print("⚠️  Warning: File doesn't have .csv extension")
            confirm = input("   Continue anyway? (y/n): ").lower()
            if confirm != 'y':
                continue
        
        break
    
    # Get output directory
    while True:
        output_dir = input("\nEnter the directory to save output files: ").strip()
        output_dir = output_dir.strip('"').strip("'")
        
        if not output_dir:
            print("❌ Error: Output directory cannot be empty. Please try again.")
            continue
        
        # Create directory if it doesn't exist
        try:
            os.makedirs(output_dir, exist_ok=True)
            print(f"✅ Output directory: {output_dir}")
            break
        except Exception as e:
            print(f"❌ Error creating directory: {e}")
            print("   Please try a different path.")
            continue
    
    return input_file, output_dir


def detect_columns(fieldnames):
    """Detect the correct column names from the CSV header."""
    if not fieldnames:
        return None, None
    
    # Clean fieldnames (remove BOM, whitespace, quotes)
    cleaned_fields = [f.strip().strip('"').strip("'") for f in fieldnames]
    
    # Look for ID column
    id_col = None
    for field in cleaned_fields:
        if field.lower() in ['id', 'index', 'num', 'number']:
            id_col = field
            break
    
    # Look for English text column
    text_col = None
    for field in cleaned_fields:
        if field.lower() in ['eng', 'english_text', 'english', 'text', 'content']:
            text_col = field
            break
    
    return id_col, text_col


def process_csv(input_file, output_dir, chunk_size=1000):
    """
    Process CSV file and split into chunked TXT files.
    
    Args:
        input_file: Path to input CSV file
        output_dir: Directory to save output files
        chunk_size: Number of rows per output file (default: 1000)
    """
    print(f"\n📖 Reading: {input_file}")
    print(f"📦 Chunk size: {chunk_size} rows per file")
    print("-" * 60)
    
    try:
        with open(input_file, 'r', encoding='utf-8', newline='', errors='replace') as infile:
            reader = csv.DictReader(infile)
            
            # Detect actual column names
            id_col, text_col = detect_columns(reader.fieldnames)
            
            if not id_col or not text_col:
                print(f"❌ Error: Could not find required columns")
                print(f"   Available columns: {reader.fieldnames}")
                print(f"   Looking for: 'id' and 'eng' or 'english_text'")
                sys.exit(1)
            
            print(f"✅ Found columns: '{id_col}' and '{text_col}'")
            
            # Process rows in chunks
            chunk_number = 0
            current_chunk = []
            rows_processed = 0
            files_created = 0
            
            for row in reader:
                # Extract and clean values
                id_value = row.get(id_col, '').strip()
                text_value = row.get(text_col, '').strip()
                
                # Skip rows with empty id
                if not id_value:
                    continue
                
                current_chunk.append((id_value, text_value))
                rows_processed += 1
                
                # Write chunk when it reaches the size limit
                if len(current_chunk) >= chunk_size:
                    chunk_number += 1
                    output_file = write_chunk(current_chunk, output_dir, chunk_number)
                    files_created += 1
                    print(f"✓ Created: {output_file} ({len(current_chunk)} rows)")
                    current_chunk = []
            
            # Write remaining rows (last chunk)
            if current_chunk:
                chunk_number += 1
                output_file = write_chunk(current_chunk, output_dir, chunk_number)
                files_created += 1
                print(f"✓ Created: {output_file} ({len(current_chunk)} rows)")
            
            # Print summary
            print("-" * 60)
            print(f"✅ Processing complete!")
            print(f"   Total rows processed: {rows_processed}")
            print(f"   Files created: {files_created}")
            print(f"   Output directory: {output_dir}")
            print("=" * 60)
            
    except FileNotFoundError:
        print(f"❌ Error: Input file not found: {input_file}")
        sys.exit(1)
    except PermissionError:
        print(f"❌ Error: Permission denied accessing file: {input_file}")
        sys.exit(1)
    except csv.Error as e:
        print(f"❌ CSV Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


def write_chunk(chunk_data, output_dir, chunk_number):
    """
    Write a chunk of data to a TXT file.
    
    Args:
        chunk_data: List of tuples (id, text)
        output_dir: Directory to save the file
        chunk_number: Current chunk number (for filename)
    
    Returns:
        Path to the created file
    """
    filename = f"rough_L_F_{chunk_number}.txt"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8', newline='') as outfile:
        writer = csv.writer(outfile, 
                          quoting=csv.QUOTE_MINIMAL,
                          lineterminator='\n')
        
        for id_value, text_value in chunk_data:
            writer.writerow([id_value, text_value])
    
    return filepath


def main():
    """Main entry point."""
    try:
        # Get user inputs
        input_file, output_dir = get_user_inputs()
        
        # Process the CSV file
        process_csv(input_file, output_dir, chunk_size=1000)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()