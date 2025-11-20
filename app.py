# Import required libraries
import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px

# Load data
spacex_df = pd.read_csv("Spacex.csv")

# Create required columns
spacex_df['class'] = spacex_df['Mission_Outcome'].apply(lambda x: 1 if x == 'Success' else 0)
spacex_df['Booster Version Category'] = spacex_df['Booster_Version'].str.split().str[0]

# Payload limits
min_payload = spacex_df['PAYLOAD_MASS__KG_'].min()
max_payload = spacex_df['PAYLOAD_MASS__KG_'].max()

# Dash app
app = dash.Dash(__name__)

app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}),

    # Dropdown
    dcc.Dropdown(
        id='site-dropdown',
        options=[{'label': 'All Sites', 'value': 'ALL'}] +
                [{'label': site, 'value': site} for site in spacex_df['Launch_Site'].unique()],
        value='ALL',
        placeholder='Select a Launch Site',
        searchable=True
    ),
    html.Br(),

    # Pie chart
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):"),
    
    # Payload slider
    dcc.RangeSlider(
        id='payload-slider',
        min=0,
        max=10000,
        step=1000,
        marks={i: f'{i}' for i in range(0, 10001, 2000)},
        value=[min_payload, max_payload]
    ),

    # Scatter chart
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# Pie chart callback
@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def update_pie(selected_site):
    if selected_site == 'ALL':
        fig = px.pie(spacex_df, names='Launch_Site', values='class',
                     title='Success Rate by Launch Site')
    else:
        df = spacex_df[spacex_df['Launch_Site'] == selected_site]
        fig = px.pie(df, names='class', title=f'Success vs Failure - {selected_site}')
    return fig

# Scatter chart callback
@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    [Input('site-dropdown', 'value'),
     Input('payload-slider', 'value')]
)
def update_scatter(selected_site, payload_range):
    low, high = payload_range
    mask = spacex_df['PAYLOAD_MASS__KG_'].between(low, high)
    filtered_df = spacex_df[mask]

    if selected_site != 'ALL':
        filtered_df = filtered_df[filtered_df['Launch_Site'] == selected_site]

    fig = px.scatter(
        filtered_df,
        x='PAYLOAD_MASS__KG_',
        y='class',
        color='Booster Version Category',
        title='Payload vs Success' + (f' - {selected_site}' if selected_site != 'ALL' else ' - All Sites'),
        labels={'PAYLOAD_MASS__KG_': 'Payload Mass (kg)', 'class': 'Success (1=Yes)'}
    )
    fig.update_yaxes(tickvals=[0, 1], ticktext=['Failure', 'Success'])
    return fig

# Run app
if __name__ == '__main__':
    app.run(debug=True)