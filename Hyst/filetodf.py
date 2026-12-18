import pandas as pd
import re
filename = input('Filename path:')

def read_file_into_dataframe_and_dicts(filename):
    with open(filename, 'r') as file:
        lines = file.readlines()
    #Read the first line to find the table start index
    first_line = lines[0].strip()
    print(f'First line: {first_line}')
    # Count blank lines
    blank_line_count = 0
    for line in lines[1:]:
        if line.strip() == '':
            blank_line_count += 1
        else:
            break
    print(f'Blank line count:{blank_line_count}')

    table_start_index = None
    for i, line in enumerate(lines):
        if 'Table 1' in line:
            table_start_index = i + 1
            break
    
    if table_start_index is None: 
        print("Table 1 not found in the file or table is empty.")
        return None, None, None, None, None, None
    #Read the table with headers separated by tabs until a blank line is found
    table = []
    for line in lines[table_start_index:]:
        if line.strip() == '':
            break
        table.append(line.strip().split('\t'))  
    
    # Convert the table to a DataFrame
    df = None
    if table:
        headers = table[0]
        data = table[1:]
        df = pd.DataFrame(data, columns=headers)
        print("Table DataFrame:")
        print(df)
    #Skip blank lines until 'Word' is found
    PZM_index = None
    for i, line in enumerate(lines[table_start_index:], start=table_start_index):
        if 'Piezo' in line:
            PZM_index = i + 1
            break
    if PZM_index is None:
        print("Piezo not found in the file.")
        return df, None, None, None, None, None 
    

    # Read key-value pairs into a dictionary until a blank line is found
    dict1 = {}
    for line in lines[PZM_index:]:
        if line.strip() == '':
            break
        if ':' in line:
            key, value = line.strip().split(':', 1)
            dict1[key.strip()] = value.strip()

    # Prepare to read multiple sections of tables and dictionaries
    all_tables = []
    all_dicts = []
    current_index = PZM_index

    while current_index < len(lines):
        # Skip blank lines
        while current_index < len(lines) and lines[current_index].strip() == '':
            current_index += 1
         
        # Find 'Table <number>'
        table_number_match = None
        while current_index < len(lines):
            table_number_match = re.match(r'^Table (\d+)', lines[current_index])
            if table_number_match:
                table_number = table_number_match.group(1)
                current_index += 1
                break
            current_index += 1

        if not table_number_match:
            break

        # Read key-value pairs into a dictionary until a blank line is found
        current_dict = {}
        while current_index < len(lines):
            line = lines[current_index].strip()
            if line == '' or ':' not in line:
                break
            key, value = line.split(':', 1)
            current_dict[key.strip()] = value.strip()
            current_index += 1

        all_dicts.append((table_number, current_dict))

        # Skip blank lines
        while current_index < len(lines) and lines[current_index].strip() == '':
            current_index += 1

        # Read the table with headers separated by tabs until a blank line is found
        current_table = []
        while current_index < len(lines):
            line = lines[current_index].strip()
            if line == '':
                break
            current_table.append(line.split('\t'))
            current_index += 1

        if current_table:
            headers = current_table[0]
            data = current_table[1:]
            table_df = pd.DataFrame(data, columns=headers)
            table_df['Table Number'] = table_number  # Add table identifier column
            all_tables.append((table_number,table_df))

    # Create DataFrame from all dictionaries (excluding the initial dictionary)
    all_dicts_df = pd.DataFrame([{**{'Table Number': table_number}, **d} for table_number, d in all_dicts])

    # Verify that all tables share the same headers
    all_headers = [df.columns.tolist() for _, df in all_tables]
    # headers_df = pd.DataFrame(all_headers, columns=headers)
    
    # Combine all tables into a long table
    long_table_df = pd.concat([df for _, df in all_tables], ignore_index=True)

    return df, dict1, all_dicts, all_tables, all_dicts_df, all_headers, long_table_df
df, dict1, all_dicts, all_tables, all_dicts_df, all_headers, long_table_df = read_file_into_dataframe_and_dicts(filename)