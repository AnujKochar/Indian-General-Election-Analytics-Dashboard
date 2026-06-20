import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib

cleaned_election_df=pd.read_csv('Cleaned_ElectionData_code.csv')
print(cleaned_election_df.head())

x=cleaned_election_df[['EVM Votes','Postal Votes']] # input
y=cleaned_election_df['Total Votes']

x_train,x_test,y_train,y_test = train_test_split(x,y,test_size=0.2,random_state=42)

model=LinearRegression()
model.fit(x_train,y_train)

print(f"Model Accuracy : {model.score(x_test,y_test)}")

joblib.dump(model,'vote_predict_model.pkl')
print("Model saved as 'vote_predict_model.pkl'")

