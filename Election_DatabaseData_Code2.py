import sqlite3
import pandas as pd
import os 


csv_file = 'Cleaned_ElectionData_code.csv'
db_file = 'election_db.sqlite'


if os.path.exists(csv_file):
    try: 
        
        
        cleaned_election_df = pd.read_csv(csv_file)
        print("CSV Data Loaded Successfully:")
        print(cleaned_election_df.head()) 
        conn = sqlite3.connect(db_file)
        
        cleaned_election_df.to_sql('Election_results', conn, if_exists='replace', index=False)
        print("\nData saved to Database.")

        query = "SELECT Party,SUM([Total Votes]) as total_votes FROM Election_results GROUP BY Party ORDER BY total_votes DESC "

        top_parties = pd.read_sql(query, conn)
        print("\nData Of Parties by Votes:")
        print(top_parties)
        

    except Exception as e:
        print(f"An error occurred: {e}")

    finally: 
        if 'conn' in locals():
            conn.close()
            print("\nDatabase connection closed.")

else:
    print(f" Error: File '{csv_file}' Not Found Check path please.")

conn.close()

