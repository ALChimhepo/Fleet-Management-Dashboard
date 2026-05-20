import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output
import os

df = pd.read_csv('data/fleet_cleaned.csv', parse_dates=['date'])
df = df.dropna(subset=['efficiency_score'])
df = df[df['date'] <= '2024-06-30']
df['route'] = df['origin'] + ' to ' + df['destination']
df['month'] = df['date'].dt.month_name()

#print(df.shape)

#create an app
app = Dash(__name__)

app.layout = html.Div([

    html.H1("SwiftHaul Fleet Analytics Dashboard",
            style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '10px'}),

    html.P("Monitor driver performance, fuel efficiency and delivery trends",
           style={'textAlign': 'center', 'color': '#7f8c8d', 'marginBottom': '30px'}),

    html.Div([
        html.Label("Filter by Vehicle Type:"),
        dcc.Dropdown(
            id='vehicle-filter',
            options=[{'label': v, 'value': v} for v in df['vehicle_type'].unique()],
            value=None,
            placeholder="All vehicle types",
            clearable=True,
            style={'width': '300px'}
        ),
    ], style={'marginBottom': '30px', 'padding': '0 40px'}),

    html.Div([
        dcc.Graph(id='driver-scores-chart'),
        dcc.Graph(id='route-fuel-chart'),
    ], style={'display': 'flex', 'flexWrap': 'wrap', 'padding': '0 40px'}),

    html.Div([
        dcc.Graph(id='ontime-by-day-chart'),
        dcc.Graph(id='monthly-trend-chart'),
    ], style={'display': 'flex', 'flexWrap': 'wrap', 'padding': '0 40px'}),

])

@app.callback(
    Output('driver-scores-chart', 'figure'),
    Output('route-fuel-chart', 'figure'),
    Output('ontime-by-day-chart', 'figure'),
    Output('monthly-trend-chart', 'figure'),
    Input('vehicle-filter', 'value'),
    prevent_initial_call=False
)
def update_charts(selected_vehicle):

    if selected_vehicle:
        filtered = df[df['vehicle_type'] == selected_vehicle]
    else:
        filtered = df

    driver_scores = filtered.groupby('driver_name')['efficiency_score'].mean().round(2).sort_values(ascending=False).reset_index()

    fig1 = px.bar(
        driver_scores,
        x='efficiency_score',
        y='driver_name',
        orientation='h',
        color='efficiency_score',
        color_continuous_scale='RdYlGn',
        title='Average Driver Efficiency Score',
        labels={'efficiency_score': 'Efficiency Score', 'driver_name': 'Driver'}
    )

    route_fuel = filtered.groupby('route')['fuel_per_km'].mean().round(3).sort_values(ascending=False).reset_index()

    fig2 = px.bar(
        route_fuel,
        x='fuel_per_km',
        y='route',
        orientation='h',
        color='fuel_per_km',
        color_continuous_scale='YlOrRd',
        title='Average Fuel Consumption by Route',
        labels={'fuel_per_km': 'Litres per km', 'route': 'Route'}
    )

    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    filtered = filtered.copy()
    filtered['day_of_week'] = filtered['date'].dt.day_name()
    day_perf = filtered.groupby('day_of_week')['on_time'].mean().round(3) * 100
    day_perf = day_perf.reindex(day_order).reset_index()
    day_perf.columns = ['day_of_week', 'on_time_pct']

    fig3 = px.bar(
        day_perf,
        x='day_of_week',
        y='on_time_pct',
        color='on_time_pct',
        color_continuous_scale='Blues',
        title='On Time Delivery Rate by Day of Week',
        labels={'day_of_week': 'Day', 'on_time_pct': 'On Time %'},
    )
    fig3.update_layout(yaxis_range=[0, 100])

    month_order = ['January', 'February', 'March', 'April', 'May', 'June']
    monthly = filtered.groupby('month')['efficiency_score'].mean().round(2)
    monthly = monthly.reindex(month_order).reset_index()

    fig4 = px.line(
        monthly,
        x='month',
        y='efficiency_score',
        markers=True,
        title='Monthly Fleet Efficiency Trend',
        labels={'month': 'Month', 'efficiency_score': 'Avg Efficiency Score'}
    )
    fig4.update_layout(yaxis_range=[0, 100])

    return fig1, fig2, fig3, fig4

if __name__ == '__main__':
    app.run(debug=True)