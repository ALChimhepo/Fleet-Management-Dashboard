import pandas as pd 
import matplotlib.pyplot as plt
import seaborn as sns 
import os
os.makedirs('outputs', exist_ok = True)

df = pd.read_csv('data/fleet_cleaned.csv', parse_dates=['date'])
df = df.dropna(subset=['efficiency_score'])

sns.set_style('whitegrid')

#print(df.shape)
#print(df.head())

driver_score = df.groupby('driver_name')['efficiency_score'].mean().round(2).sort_values(ascending=False)
#print(driver_score)
plt.figure(figsize = (10,6)) #Size of the figure 10 wide, 6 high
sns.barplot(x = driver_score.values, y = driver_score.index, palette = 'RdYlGn') #Draws bar chart using seaborn. The .index value retrieves the row labels and the .values retrieves the data scores.
plt.title('Average driver efficiency', fontsize = 14) #Title of the chart
plt.xlabel('Efficiency Score') #X-axis names
plt.ylabel('Driver Name') #Y-axis names
plt.tight_layout() #Auto spacing
#plt.savefig('outputs/driver_efficiency.png', dpi = 150) #Saves the chart as an image
#plt.show() #Shows the chart

df['route'] = df['origin'] + ' to ' + df['destination'] #Adding strings
route_fuel = df.groupby('route')['fuel_per_km'].mean().round(2).sort_values(ascending=False)
#print(route_fuel) 
plt.figure(figsize = (10,6))
sns.barplot(x = route_fuel.values, y = route_fuel.index, palette = 'YlOrRd')
plt.title('Average fuel consumption per route', fontsize = 14)
plt.xlabel('Fuel Consumption')
plt.ylabel('Route')
plt.tight_layout()
#plt.savefig('outputs/route_fuel_consumption.png', dpi = 150)
#plt.show()

df['day_of_week'] = df['date'].dt.day_name()
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
day_performance = df.groupby('day_of_week')['on_time'].mean().round(3) * 100
day_performance = day_performance.reindex(day_order)
#print(day_performance)

plt.figure(figsize = (10, 6))
sns.barplot(x = day_performance.index, y = day_performance.values, palette = 'Blues_d', order = day_order)
plt.title('On time performance by the day of the week', fontsize = 10)
plt.xlabel('Day of the week')
plt.ylabel('On time performance')
plt.ylim(0, 100) #Limits the y xis from 0 to 100
plt.tight_layout()
#plt.savefig('outputs/day_performance.png', dpi = 150)
#plt.show()

plt.figure(figsize = (10,6))
sns.barplot(x = 'vehicle_type', y = 'fuel_per_km', data = df, palette = 'Set2')
plt.title('Fuel consuption per vehicle tyep')
plt.xlabel('Vehicle Type')
plt.ylabel('Fuel consumption per km')
plt.tight_layout()
plt.savefig('outputs/fuel_consumption_per_vehicle_typr.png', dpi = 150)
plt.show()

plt.figure(figsize = (10,6))
sns.boxplot(x = 'driver_name',  y = 'efficiency_score', hue = 'vehicle_type', data = df, palette = 'Set2')
plt.title('Driver efficiency score by vehicle type')
plt.xlabel('Driver Name')
plt.ylabel('Efficiency Score')
plt.legend(title = 'Vehicle Type')
plt.xticks(rotation = 45)
#plt.savefig('outputs/driver_efficiency_by_vehicle_type.png', dpi = 150)
#plt.show()

df['month'] = df['date'].dt.month_name()
df = df[df['date'] <= '2024-06-30' ]
month_order = ['January', 'February', 'March', 'April', 'May', 'June',
               'July', 'August', 'September', 'October', 'November', 'December']
monthly_performance = df.groupby('month')['efficiency_score'].mean().round(2)
monthly_performance = monthly_performance.reindex(month_order).dropna()
plt.figure(figsize = (10,6))
sns.lineplot(x = monthly_performance.index, y = monthly_performance.values, marker = 'o', linewidth = 2, color = 'steelblue')
plt.title('Monthly efficiency score trend', fontsize = 14)
plt.xlabel('Month')
plt.ylabel('Average Efficiency Score')
plt.ylim(0, 100)
plt.tight_layout()
#plt.savefig('outputs/monthly_efficiency_trend.png', dpi = 150)
#plt.show()

numeric_cols = ['km_driven', 'fuel_used_litres', 'delivery_time_mins',
                'packages_delivered', 'customer_rating', 'fuel_per_km',
                'on_time', 'efficiency_score']
correlation = df[numeric_cols].corr().round(2)
plt.figure(figsize=(10, 8))
sns.heatmap(
    correlation,
    annot=True,
    fmt='.2f',
    cmap='coolwarm',
    center=0,
    square=True,
    linewidths=0.5
)
plt.title('Feature Correlation Heatmap', fontsize=14)
plt.tight_layout()
plt.savefig('outputs/correlation_heatmap.png', dpi=150)
plt.show()

