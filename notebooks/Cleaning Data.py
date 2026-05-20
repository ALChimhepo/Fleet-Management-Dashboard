import pandas as pd
import re 
from thefuzz import process

df = pd.read_csv("data/fleet_raw.csv")

#Step1 Remove the duplicates
df = df.drop_duplicates()
#print(df.shape) #check if the dupicates were removed

#Step2 Change the dates to the correct format
df['date'] = pd.to_datetime(df['date'], format='mixed', dayfirst=True)
#print(df['date'].head(10)) #shows the first 10 dates 
#print(df['date'].dtype) #shows the data type of the date column

#Step3 Fix the fuel column
def clean_fuel(value):
    if pd.isnull(value):
        return None
    value = str(value)
    value = re.sub(r'[a-zA-Z\s]', '', value)
    return pd.to_numeric(value, errors='coerce')
df['fuel_used_litres'] = df['fuel_used_litres'].apply(clean_fuel)
#print(df['fuel_used_litres'].dtype) #check the data type 
#print(df['fuel_used_litres'].head(10)) #Shows the first ten values

#Step4 Fix the km_driven column
df['km_driven'] = pd.to_numeric(df['km_driven'], errors='coerce')
#print(df['km_driven'].dtype) #Checks the data type
#print(df['km_driven'].describe()) #Gives you the mean, std, count, min, max and more

#Step5 Fix driver names
df['driver_name'] = df['driver_name'].str.strip()
df['driver_name'] = df['driver_name'].str.title()
CORRECT_NAMES = ['Thulani Mkhize', 'Bongani Zulu', 'Nomsa Shabalala', 'Siyanda Mthembu',
                'Andile Khumalo', 'Sifiso Zwane', 'Zanele Buthelezi', 'Kagiso Sithole',
                'Phindile Nkosi', 'Sibusiso Hadebe', 'Mpho Motsepe', 'Tshepiso Molefe',
                'Lungelo Nkosi', 'Mandla Cele', 'Sanele Radebe', 'Thabo Mokoena',
                'Lindiwe Dube', 'Lerato Mahlangu', 'Nhlanhla Ndlovu', 'Sipho Dlamini']
def fix_name(name):
    if pd.isnull(name):
        return None
    result = process.extractOne(name, CORRECT_NAMES)
    if result[1] >= 80:
        return result[0]
    return name 
df['driver_name'] = df['driver_name'].apply(fix_name)
#print(df['driver_name'].unique()) #Shows the unique driver names
#print(df['driver_name'].nunique()) #Number of unique driver names

#Step6 Change remaining columns to have float data types
df['delivery_time_mins'] = pd.to_numeric(df['delivery_time_mins'], errors='coerce')
df['packages_delivered'] = pd.to_numeric(df['packages_delivered'], errors='coerce')
df['customer_rating'] = pd.to_numeric(df['customer_rating'], errors='coerce')

#Step7 Fix missing values 
df['km_driven'] = df['km_driven'].fillna(df['km_driven'].median())
df['fuel_used_litres'] = df['fuel_used_litres'].fillna(df['fuel_used_litres'].median())
df['delivery_time_mins'] = df['delivery_time_mins'].fillna(df['delivery_time_mins'].median())
df['packages_delivered'] = df['packages_delivered'].fillna(df['packages_delivered'].median())
df['customer_rating'] = df['customer_rating'].fillna(df['customer_rating'].median())
df['notes'] = df['notes'].fillna('None')
#print(df.isnull().sum()) #Shows the number of null values

#Step8 Remove impossible values
df = df[df['km_driven'] >= 0]
df = df[df['km_driven'] <= 10000]
df = df[df['fuel_used_litres'] >= 0]
df = df[df['fuel_used_litres'] <= 120]
#print(df.shape) #Shows the number of rows and columns

#Step9 Fix the remaining inconsistences in the remaining string columns
df['vehicle_type'] = df['vehicle_type'].str.strip().str.title()
df['delivery_status'] = df['delivery_status'].str.strip().str.title()
#print(df['vehicle_type'].unique()) #Shows the unique vehicles
#print(df['delivery_status'].unique()) #Shows the unique delivery status

#Step10 Adding new colums for analysis
df['fuel_per_km'] = df['fuel_used_litres'] / df['km_driven']
df['on_time'] = (df['delivery_status'] == 'Completed').astype(int)
df['efficiency_score']= ((df['customer_rating'] / 5 * 40 ) + (df['on_time'] * 40) + ((1 - df['fuel_per_km'] / df['fuel_per_km'].max()) * 20)).round(2)
df.dropna(subset = [ 'fuel_per_km', 'efficiency_score']) #Removes any rows where fuel_per_km or efficiency_score is null, which can happen if km_driven is zero or fuel_used_litres is zero
#print(df[['driver_name', 'fuel_per_km', 'on_time', 'efficiency_score']].head(100)) #Shows the first 10 rows of the columns selected 

#Step11 Save the cleaned data as a csv
df.to_csv('fleet_cleaned.csv', index=False)
print('File has been cleaned and saved') 
print(f"final shape: {df.shape}") #Shows the final number of rows and columns after cleaning
print(f"columns: {list(df.columns)}") #Shows the columns in the cleaned data
