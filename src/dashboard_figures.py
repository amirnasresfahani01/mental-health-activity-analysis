"""Plotly figures for generated synthetic views only."""
import plotly.graph_objects as go


def activity_figure(view):
    x, y, counts = zip(*view.hourly)
    fig = go.Figure(go.Scatter(x=x, y=y, customdata=counts, mode='lines+markers',
                              marker={'size': 3}, connectgaps=False,
                              hovertemplate='%{x}<br>Observed mean: %{y:.2f}<br>Minutes: %{customdata}/60<extra></extra>'))
    fig.update_layout(title=f'{view.identifier} | Hourly observed activity',
                      xaxis_title='Synthetic timestamp', yaxis_title='Activity counts (not steps)',
                      template='plotly_white', height=420)
    return fig


def coverage_figure(view):
    x = [str(d) for d, _, _ in view.daily]
    observed = [n for _, n, _ in view.daily]
    fig = go.Figure([go.Bar(name='Observed', x=x, y=observed),
                     go.Bar(name='Missing', x=x, y=[1440-n for n in observed])])
    fig.update_layout(title=f'{view.identifier} | Scheduled recording coverage',
                      yaxis_title='Minutes per planned day', barmode='stack',
                      template='plotly_white', height=350)
    return fig
