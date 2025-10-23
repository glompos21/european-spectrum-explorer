"""
Data processing module for European Frequency Allocation Table
Handles CSV parsing, frequency conversion, and data filtering
"""

import pandas as pd
import numpy as np
import re
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


class FrequencyDataProcessor:
    """Process and analyze European frequency allocation data"""

    def __init__(self, csv_file):
        self.csv_file = csv_file

    def parse_frequency(self, freq_str):
        """
        Convert frequency string to Hz (numeric value)
        Handles: Hz, kHz, MHz, GHz, THz
        """
        if pd.isna(freq_str) or freq_str == '':
            return None

        freq_str = str(freq_str).strip()

        # Extract number and unit
        match = re.match(r'([\d.]+)\s*([a-zA-Z]+)', freq_str)
        if not match:
            return None

        value = float(match.group(1))
        unit = match.group(2).upper()

        # Convert to Hz
        multipliers = {
            'HZ': 1,
            'KHZ': 1e3,
            'MHZ': 1e6,
            'GHZ': 1e9,
            'THZ': 1e12
        }

        return value * multipliers.get(unit, 1)

    def frequency_to_readable(self, freq_hz):
        """Convert frequency in Hz to readable string"""
        if freq_hz is None or pd.isna(freq_hz):
            return "N/A"

        if freq_hz >= 1e12:
            return f"{freq_hz/1e12:.2f} THz"
        elif freq_hz >= 1e9:
            return f"{freq_hz/1e9:.3f} GHz"
        elif freq_hz >= 1e6:
            return f"{freq_hz/1e6:.3f} MHz"
        elif freq_hz >= 1e3:
            return f"{freq_hz/1e3:.3f} kHz"
        else:
            return f"{freq_hz:.2f} Hz"

    def load_and_process_data(self):
        """Load CSV and process frequency data"""
        # Read CSV with semicolon separator
        df = pd.read_csv(self.csv_file, sep=';', encoding='utf-8-sig')

        # Remove BOM if present in column names
        df.columns = df.columns.str.replace('\ufeff', '')

        # Parse frequencies
        df['Lower_Freq_Hz'] = df['Lower Frequency'].apply(self.parse_frequency)
        df['Upper_Freq_Hz'] = df['Upper Frequency'].apply(self.parse_frequency)

        # Calculate bandwidth and center frequency
        df['Bandwidth_Hz'] = df['Upper_Freq_Hz'] - df['Lower_Freq_Hz']
        df['Center_Freq_Hz'] = (df['Lower_Freq_Hz'] + df['Upper_Freq_Hz']) / 2

        # Calculate logarithmic positions for better visualization
        df['Lower_Freq_Log'] = np.log10(df['Lower_Freq_Hz'].replace(0, np.nan))
        df['Upper_Freq_Log'] = np.log10(df['Upper_Freq_Hz'].replace(0, np.nan))
        df['Center_Freq_Log'] = (df['Lower_Freq_Log'] + df['Upper_Freq_Log']) / 2

        # Remove rows with invalid frequencies
        df = df.dropna(subset=['Lower_Freq_Hz', 'Upper_Freq_Hz'])

        # Create readable frequency labels
        df['Freq_Range'] = df.apply(
            lambda row: f"{self.frequency_to_readable(row['Lower_Freq_Hz'])} - "
                       f"{self.frequency_to_readable(row['Upper_Freq_Hz'])}",
            axis=1
        )

        return df

    def get_unique_applications(self):
        """Get list of unique applications"""
        df = pd.read_csv(self.csv_file, sep=';', encoding='utf-8-sig')
        df.columns = df.columns.str.replace('\ufeff', '')

        applications = df['Applications'].dropna().unique()
        return [app for app in applications if app.strip() != '']

    def get_unique_allocations(self):
        """Get list of unique allocations"""
        df = pd.read_csv(self.csv_file, sep=';', encoding='utf-8-sig')
        df.columns = df.columns.str.replace('\ufeff', '')

        allocations = df['European Common Allocation and ECA footnotes'].dropna().unique()
        return [alloc for alloc in allocations if alloc.strip() != '']

    def filter_data(self, df, search_term='', application_filter='',
                   allocation_filter='', freq_min=None, freq_max=None):
        """Filter dataframe based on various criteria"""
        filtered = df.copy()

        # Text search across all text columns
        if search_term:
            text_columns = ['Applications', 'European Common Allocation and ECA footnotes',
                          'Notes', 'Standard', 'ECC/ERC harmonisation measure']
            mask = filtered[text_columns].apply(
                lambda x: x.str.contains(search_term, case=False, na=False)
            ).any(axis=1)
            filtered = filtered[mask]

        # Application filter
        if application_filter:
            filtered = filtered[
                filtered['Applications'].str.contains(application_filter, case=False, na=False)
            ]

        # Allocation filter
        if allocation_filter:
            filtered = filtered[
                filtered['European Common Allocation and ECA footnotes'].str.contains(
                    allocation_filter, case=False, na=False
                )
            ]

        # Frequency range filter
        if freq_min is not None:
            filtered = filtered[filtered['Upper_Freq_Hz'] >= freq_min]
        if freq_max is not None:
            filtered = filtered[filtered['Lower_Freq_Hz'] <= freq_max]

        return filtered

    def create_spectrum_visualization(self, df):
        """Create interactive spectrum visualization using Plotly"""
        if len(df) == 0:
            # Return empty plot with message
            fig = go.Figure()
            fig.add_annotation(
                text="No data matches the current filters",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=20)
            )
            return fig

        # Don't sample - show all data but limit display
        df_viz = df.sort_values('Lower_Freq_Hz').reset_index(drop=True)

        # Limit to reasonable number for performance
        if len(df_viz) > 1000:
            df_viz = df_viz.sample(n=1000, random_state=42).sort_values('Lower_Freq_Hz').reset_index(drop=True)

        # Create color mapping based on primary allocation
        df_viz['Primary_Allocation'] = df_viz['European Common Allocation and ECA footnotes'].apply(
            lambda x: str(x).split(',')[0].split('(')[0].strip() if pd.notna(x) else 'Unknown'
        )

        # Get unique allocations for color mapping
        unique_allocations = df_viz['Primary_Allocation'].unique()
        colors_palette = px.colors.qualitative.Set3 + px.colors.qualitative.Pastel + px.colors.qualitative.Dark24
        color_map = {alloc: colors_palette[i % len(colors_palette)] for i, alloc in enumerate(unique_allocations)}

        fig = go.Figure()

        # Use two horizontal levels to distribute bands and reduce overlap
        box_height = 0.8
        y_levels = [0, 1.5]  # Two horizontal lines

        # Track which frequencies are occupied on each level to minimize overlap
        level_occupied = {0: [], 1: []}

        for idx, row in df_viz.iterrows():
            # Create detailed hover text with prominent frequency display
            hover_text = f"<b style='font-size:14px'>━━━ FREQUENCY BAND ━━━</b><br>"
            hover_text += f"<b style='font-size:13px; color:#0066cc'>START: {self.frequency_to_readable(row['Lower_Freq_Hz'])}</b><br>"
            hover_text += f"<b style='font-size:13px; color:#cc0066'>END: {self.frequency_to_readable(row['Upper_Freq_Hz'])}</b><br>"
            hover_text += f"<b>Bandwidth:</b> {self.frequency_to_readable(row['Bandwidth_Hz'])}<br>"
            hover_text += f"<br><b>Allocation:</b> {row['European Common Allocation and ECA footnotes']}<br>"
            hover_text += f"<b>Application:</b> {row['Applications']}<br>"
            if pd.notna(row['Notes']) and str(row['Notes']).strip():
                hover_text += f"<b>Notes:</b> {row['Notes']}<br>"
            if pd.notna(row['Standard']) and str(row['Standard']).strip():
                hover_text += f"<b>Standard:</b> {row['Standard']}"

            color = color_map.get(row['Primary_Allocation'], '#999999')

            # Choose which level to place this band on (alternate or check for overlap)
            y_level = y_levels[idx % 2]  # Simple alternating pattern

            # Create a rectangle for each frequency band
            # Using scatter with mode='lines' and fill to create boxes
            fig.add_trace(go.Scatter(
                x=[row['Lower_Freq_Log'], row['Upper_Freq_Log'],
                   row['Upper_Freq_Log'], row['Lower_Freq_Log'],
                   row['Lower_Freq_Log']],
                y=[y_level - box_height/2, y_level - box_height/2,
                   y_level + box_height/2, y_level + box_height/2,
                   y_level - box_height/2],
                fill='toself',
                fillcolor=color,
                line=dict(color='rgba(0,0,0,0.5)', width=1),
                mode='lines',
                name=row['Primary_Allocation'],
                hovertext=hover_text,
                hoverinfo='text',
                showlegend=False,
                opacity=0.85
            ))

        # Update layout for better visualization
        fig.update_layout(
            title={
                'text': 'European Frequency Allocation Spectrum (8.3 kHz - 3000 GHz)',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20, 'color': '#333'}
            },
            xaxis=dict(
                title='Frequency (logarithmic scale)',
                type='linear',
                tickmode='array',
                tickvals=[3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
                ticktext=['1 kHz', '10 kHz', '100 kHz', '1 MHz', '10 MHz',
                         '100 MHz', '1 GHz', '10 GHz', '100 GHz', '1 THz'],
                gridcolor='lightgray',
                showgrid=True,
                zeroline=False
            ),
            yaxis=dict(
                title='',
                showticklabels=False,
                gridcolor='white',
                showgrid=False,
                zeroline=False,
                range=[-1, 3]
            ),
            height=500,
            hovermode='closest',
            plot_bgcolor='white',
            paper_bgcolor='#f8f9fa',
            showlegend=False,
            margin=dict(l=80, r=50, t=100, b=80)
        )

        return fig

    def get_frequency_range_details(self, df, lower_freq_str, upper_freq_str):
        """Get all details for a specific frequency range"""
        lower_hz = self.parse_frequency(lower_freq_str)
        upper_hz = self.parse_frequency(upper_freq_str)

        if lower_hz is None or upper_hz is None:
            return {'error': 'Invalid frequency format'}

        # Find matching entries
        matches = df[
            (df['Lower_Freq_Hz'] == lower_hz) &
            (df['Upper_Freq_Hz'] == upper_hz)
        ]

        if len(matches) == 0:
            return {'error': 'No matching frequency range found'}

        # Convert to list of dictionaries
        details = matches.to_dict('records')

        return {
            'count': len(details),
            'entries': details
        }

    def get_search_suggestions(self, df, query):
        """Get search suggestions based on partial input"""
        suggestions = set()

        # Search in Applications
        apps = df['Applications'].dropna()
        matching_apps = apps[apps.str.contains(query, case=False, na=False)]
        suggestions.update(matching_apps.unique()[:5])

        # Search in Allocations
        allocs = df['European Common Allocation and ECA footnotes'].dropna()
        matching_allocs = allocs[allocs.str.contains(query, case=False, na=False)]
        suggestions.update(matching_allocs.unique()[:5])

        return sorted(list(suggestions))

    def get_statistics(self, df):
        """Calculate statistics about frequency allocations"""
        stats = {
            'total_entries': len(df),
            'frequency_range': {
                'min': self.frequency_to_readable(df['Lower_Freq_Hz'].min()),
                'max': self.frequency_to_readable(df['Upper_Freq_Hz'].max())
            },
            'total_bandwidth': self.frequency_to_readable(df['Bandwidth_Hz'].sum()),
            'unique_applications': len(df['Applications'].dropna().unique()),
            'unique_allocations': len(
                df['European Common Allocation and ECA footnotes'].dropna().unique()
            ),
            'top_applications': df['Applications'].value_counts().head(10).to_dict(),
            'top_allocations': df['European Common Allocation and ECA footnotes'].value_counts().head(10).to_dict()
        }

        return stats

    def get_data_summary(self, df):
        """Get a brief summary of the filtered data"""
        if len(df) == 0:
            return "No data matches the current filters"

        summary = f"Showing {len(df)} frequency allocations\n"
        summary += f"Range: {self.frequency_to_readable(df['Lower_Freq_Hz'].min())} "
        summary += f"to {self.frequency_to_readable(df['Upper_Freq_Hz'].max())}"

        return summary
