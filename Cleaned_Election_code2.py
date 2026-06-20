import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import os
if os.path.exists(r"C:\Users\Anuj kochar\Election_project\GE India 2024.xlsx"):
    print(f"File exists in directory")
else:
    print("File not exists")
#
election_df=pd.read_excel(r"C:\Users\Anuj kochar\Election_project\GE India 2024.xlsx",sheet_name="Final Result")
print(election_df)
print(election_df.shape)
print(election_df.info())
print(election_df.describe())
print(election_df.columns)
print(election_df.index)
print(election_df.isnull().sum())
print(election_df.isnull().sum().sum())


def clean_currency(x):
    if isinstance(x,str):
        return x.replace(',','').replace('-','0')  # if woh value agr text hogi toh yahi hoga perform
    return x    # if it is not a string then woh unchanged rahega and direct return karega numeric value ko 

    
columns_to_fixed=['EVM Votes','Postal Votes','Total Votes','Victory Margin' ]

for col in columns_to_fixed:  # used to clean each column
    election_df[col]=election_df[col].apply(clean_currency)
    election_df[col]=pd.to_numeric(election_df[col],errors='coerce').fillna(0)

election_df['Is_winner']=election_df['Victory Margin'].apply(lambda x:1 if x > 0 else 0) # new column is created 
print("Cleaned Data")
print(election_df.head())

# Sahi jagah save karne ke liye
save_path = r"C:\Users\Anuj kochar\Election_project\Cleaned_ElectionData_code.csv"
election_df.to_csv(save_path, index=False)