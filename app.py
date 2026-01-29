from flask import Flask, render_template, request
import pandas as pd
import plotly.express as px
import json

app = Flask(__name__)

# ------------------------------
# Load NEW dataset
# ------------------------------
data = pd.read_csv("dataset/dropout.csv")

numeric_cols = [
    'Primary_Total','Secondary_Total','HrSecondary_Total',
    'Academic_Failure','Lack_of_Interest',
    'Financial_Issues','Family_Problems'
]

for col in numeric_cols:
    data[col] = pd.to_numeric(data[col], errors='coerce')

data.fillna(0, inplace=True)

data['State_UT'] = data['State_UT'].str.strip()

# Load India GeoJSON
with open('india_states.geojson', 'r', encoding='utf-8') as f:
    india_geo = json.load(f)

YEARS = sorted(data['Year'].unique())
STATES = ['All States'] + sorted(data['State_UT'].unique())


@app.route("/", methods=['GET', 'POST'])
def home():
    selected_year = request.form.get('year', YEARS[0])
    selected_state = request.form.get('state', 'All States')

    if selected_state == 'All States':
        year_data = data[data['Year'] == selected_year]
    else:
        year_data = data[(data['Year'] == selected_year) & (data['State_UT'] == selected_state)]

    # ------------------------- Bar Chart -------------------------
    bar_chart = px.bar(
        year_data,
        x='State_UT',
        y='Primary_Total',
        color='Primary_Total',
        title=f'Primary Dropouts by State ({selected_year})'
    )
    bar_chart.update_layout(xaxis_tickangle=-45)
    bar_div = bar_chart.to_html(full_html=False, include_plotlyjs='cdn')

    # --------------------- Stacked Bar ---------------------------
    reason_chart = px.bar(
        year_data,
        x='State_UT',
        y=['Academic_Failure','Lack_of_Interest','Financial_Issues','Family_Problems'],
        title=f'Dropout Reasons Breakdown ({selected_year})'
    )
    reason_chart.update_layout(barmode='stack', xaxis_tickangle=-45)
    reason_div = reason_chart.to_html(full_html=False, include_plotlyjs=False)

    # ------------------------- Pie Chart -------------------------
    pie_chart = px.pie(
        year_data,
        names='State_UT',
        values='Primary_Total',
        title=f'Primary Dropout Share by State ({selected_year})'
    )
    pie_div = pie_chart.to_html(full_html=False, include_plotlyjs=False)

    # ------------------------- Line Chart ------------------------
    line_chart = px.line(
        year_data if selected_state == 'All States' else data[data['State_UT']==selected_state],
        x='Year',
        y=['Secondary_Total','HrSecondary_Total'],
        markers=True,
        title=f'Year-wise Secondary & Hr.Secondary Dropouts ({selected_state})'
    )
    line_div = line_chart.to_html(full_html=False, include_plotlyjs=False)

    # ------------------------- India Map -------------------------
    map_chart = px.choropleth(
        year_data,
        geojson=india_geo,
        featureidkey="properties.NAME_1",
        locations='State_UT',
        color='Primary_Total',
        color_continuous_scale="Reds",
        title=f'Primary Dropouts by State ({selected_year})'
    )
    map_chart.update_geos(fitbounds="locations", visible=False)
    map_div = map_chart.to_html(full_html=False, include_plotlyjs=False)

    return render_template(
        'index.html',
        bar_plot=bar_div,
        stacked_plot=reason_div,
        pie_plot=pie_div,
        line_plot=line_div,
        map_plot=map_div,
        selected_year=selected_year,
        selected_state=selected_state,
        years=YEARS,
        states=STATES
    )


if __name__ == "__main__":
    app.run(debug=True)
