"""
Interactive Plotly Dash Web Application for ADIRE.
Provides multi-pillar radar visualizations, dynamic weight tuning,
and automated executive PDF report downloads.
"""

import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

from src.engine import ReadinessEngine
from src.report_generator import DiagnosticReportGenerator
from src.exceptions import InvalidWeightError

# Initialize engine and load sample agribusiness portfolio
engine = ReadinessEngine()
entities = engine.load_and_assess_csv("data/sample_agribusinesses.csv")
entity_map = {e.enterprise_id: e for e in entities}

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "ADIRE | Ragire Development Consult"

app.layout = dbc.Container(
    [
        dbc.NavbarSimple(
            brand="ADIRE | Agribusiness Diagnostic & Investment Readiness Engine",
            brand_href="#",
            color="success",
            dark=True,
            className="mb-4 rounded",
        ),
        dbc.Row(
            [
                # Left Control Panel
                dbc.Col(
                    [
                        dbc.Card(
                            [
                                dbc.CardHeader(html.B("1. Select Client Agribusiness")),
                                dbc.CardBody(
                                    [
                                        dcc.Dropdown(
                                            id="entity-dropdown",
                                            options=[
                                                {
                                                    "label": f"{e.name} ({e.enterprise_type} - {e.region})",
                                                    "value": e.enterprise_id,
                                                }
                                                for e in entities
                                            ],
                                            value=entities[0].enterprise_id,
                                            clearable=False,
                                        ),
                                        html.Hr(),
                                        html.Div(id="client-metadata-box"),
                                        html.Br(),
                                        dbc.Button(
                                            "Download Executive PDF Report",
                                            id="btn-download-pdf",
                                            color="primary",
                                            className="w-100",
                                        ),
                                        dcc.Download(id="download-pdf-component"),
                                    ]
                                ),
                            ],
                            className="mb-3 shadow-sm",
                        ),
                        dbc.Card(
                            [
                                dbc.CardHeader(html.B("2. Strategic Pillar Weights (Sum = 1.0)")),
                                dbc.CardBody(
                                    [
                                        html.Small("Adjust weights to simulate investor priorities:"),
                                        html.Div(
                                            [
                                                html.Label("Financial Health"),
                                                dcc.Slider(0.05, 0.50, 0.05, value=0.25, id="w-fin"),
                                                html.Label("Operational Performance"),
                                                dcc.Slider(0.05, 0.50, 0.05, value=0.20, id="w-ops"),
                                                html.Label("Market Readiness"),
                                                dcc.Slider(0.05, 0.50, 0.05, value=0.20, id="w-mkt"),
                                                html.Label("Management Capacity"),
                                                dcc.Slider(0.05, 0.50, 0.05, value=0.15, id="w-mgmt"),
                                                html.Label("Key Risks"),
                                                dcc.Slider(0.05, 0.50, 0.05, value=0.10, id="w-risk"),
                                                html.Label("Growth Readiness"),
                                                dcc.Slider(0.05, 0.50, 0.05, value=0.10, id="w-grow"),
                                            ]
                                        ),
                                        html.Div(id="weight-alert", className="mt-2"),
                                    ]
                                ),
                            ],
                            className="shadow-sm",
                        ),
                    ],
                    md=4,
                ),
                # Right Visualization & Diagnostic Output Panel
                dbc.Col(
                    [
                        dbc.Row(
                            [
                                dbc.Col(
                                    dbc.Card(
                                        dbc.CardBody(
                                            [
                                                html.H6("Investment Readiness Index", className="text-muted"),
                                                html.H2(id="kpi-index", className="text-success fw-bold"),
                                            ]
                                        ),
                                        className="text-center shadow-sm",
                                    ),
                                    md=6,
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        dbc.CardBody(
                                            [
                                                html.H6("Advisory Classification", className="text-muted"),
                                                html.H4(id="kpi-tier", className="text-primary fw-bold mt-2"),
                                            ]
                                        ),
                                        className="text-center shadow-sm",
                                    ),
                                    md=6,
                                ),
                            ],
                            className="mb-3",
                        ),
                        dbc.Card(
                            [
                                dbc.CardHeader(html.B("Six-Pillar Diagnostic Radar Profile")),
                                dbc.CardBody(dcc.Graph(id="radar-chart")),
                            ],
                            className="mb-3 shadow-sm",
                        ),
                        dbc.Card(
                            [
                                dbc.CardHeader(html.B("Actionable Advisory Recommendations")),
                                dbc.CardBody(html.Ul(id="recommendations-list")),
                            ],
                            className="shadow-sm",
                        ),
                    ],
                    md=8,
                ),
            ]
        ),
    ],
    fluid=True,
    className="py-3",
)


@app.callback(
    [
        Output("client-metadata-box", "children"),
        Output("kpi-index", "children"),
        Output("kpi-tier", "children"),
        Output("radar-chart", "figure"),
        Output("recommendations-list", "children"),
        Output("weight-alert", "children"),
    ],
    [
        Input("entity-dropdown", "value"),
        Input("w-fin", "value"),
        Input("w-ops", "value"),
        Input("w-mkt", "value"),
        Input("w-mgmt", "value"),
        Input("w-risk", "value"),
        Input("w-grow", "value"),
    ],
)
def update_dashboard(entity_id, w_fin, w_ops, w_mkt, w_mgmt, w_risk, w_grow):
    custom_weights = {
        "Financial Health": round(w_fin, 2),
        "Operational Performance": round(w_ops, 2),
        "Market Readiness": round(w_mkt, 2),
        "Management Capacity": round(w_mgmt, 2),
        "Key Risks": round(w_risk, 2),
        "Growth Readiness": round(w_grow, 2),
    }

    alert_msg = ""
    try:
        engine.weights = custom_weights
    except InvalidWeightError as err:
        alert_msg = dbc.Alert(str(err), color="danger", className="p-2 small")

    entity = entity_map[entity_id]
    engine.assess_entity(entity)

    meta = [
        html.P([html.B("Enterprise ID: "), entity.enterprise_id], className="mb-1"),
        html.P([html.B("Category: "), f"{entity.enterprise_type} Enterprise"], className="mb-1"),
        html.P([html.B("Region: "), entity.region], className="mb-0"),
    ]

    pillars = list(entity.pillar_scores.keys())
    values = list(entity.pillar_scores.values())
    benchmark = [75.0] * len(pillars)

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values + [values[0]],
            theta=pillars + [pillars[0]],
            fill="toself",
            name=entity.name,
            line_color="#18bc9c",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=benchmark + [benchmark[0]],
            theta=pillars + [pillars[0]],
            name="Investment Readiness Target (75)",
            line=dict(color="#e74c3c", dash="dash"),
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        margin=dict(l=40, r=40, t=30, b=30),
        height=380,
    )

    recs = DiagnosticReportGenerator.generate_recommendations(entity)
    rec_items = [html.Li(r, className="mb-2") for r in recs]
    tier = ReadinessEngine.classify_readiness(entity.readiness_index)

    return meta, f"{entity.readiness_index:.2f} / 100", tier, fig, rec_items, alert_msg


@app.callback(
    Output("download-pdf-component", "data"),
    Input("btn-download-pdf", "n_clicks"),
    State("entity-dropdown", "value"),
    prevent_initial_call=True,
)
def download_pdf(n_clicks, entity_id):
    entity = entity_map[entity_id]
    pdf_bytes = DiagnosticReportGenerator.export_pdf_bytes(entity)
    return dcc.send_bytes(pdf_bytes, filename=f"{entity.enterprise_id}_ADIRE_Report.pdf")


if __name__ == "__main__":
    app.run(debug=True)