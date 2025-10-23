#!/usr/bin/env python3
"""
European Frequency Allocation Visualization
Web application for visualizing the ECA frequency allocation table
"""

from flask import Flask, render_template, jsonify, request
from flask_compress import Compress
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from data_processor import FrequencyDataProcessor
import json

app = Flask(__name__)
Compress(app)

# Initialize data processor
processor = FrequencyDataProcessor('ECA_Table_2025-10-23.csv')
df = processor.load_and_process_data()

@app.route('/')
def index():
    """Main page"""
    # Get unique applications for filter dropdown
    applications = sorted(processor.get_unique_applications())
    allocations = sorted(processor.get_unique_allocations())

    return render_template('index.html',
                         applications=applications,
                         allocations=allocations,
                         total_entries=len(df))

@app.route('/api/spectrum_data')
def get_spectrum_data():
    """API endpoint to get filtered spectrum data"""
    # Get filter parameters
    search_term = request.args.get('search', '').lower()
    application_filter = request.args.get('application', '')
    allocation_filter = request.args.get('allocation', '')
    freq_min = request.args.get('freq_min', type=float)
    freq_max = request.args.get('freq_max', type=float)

    # Apply filters
    filtered_df = processor.filter_data(
        df,
        search_term=search_term,
        application_filter=application_filter,
        allocation_filter=allocation_filter,
        freq_min=freq_min,
        freq_max=freq_max
    )

    # Create visualization
    fig = processor.create_spectrum_visualization(filtered_df)

    return jsonify({
        'plot': fig.to_json(),
        'count': len(filtered_df),
        'summary': processor.get_data_summary(filtered_df)
    })

@app.route('/api/frequency_details/<freq_range>')
def get_frequency_details(freq_range):
    """Get detailed information for a specific frequency range"""
    try:
        lower, upper = freq_range.split('-')
        details = processor.get_frequency_range_details(df, lower, upper)
        return jsonify(details)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/search_suggestions')
def search_suggestions():
    """Get search suggestions based on partial input"""
    query = request.args.get('q', '').lower()
    if len(query) < 2:
        return jsonify([])

    suggestions = processor.get_search_suggestions(df, query)
    return jsonify(suggestions[:10])  # Limit to 10 suggestions

@app.route('/api/statistics')
def get_statistics():
    """Get overall statistics about the frequency allocations"""
    stats = processor.get_statistics(df)
    return jsonify(stats)

if __name__ == '__main__':
    print("Starting European Frequency Allocation Visualization Server...")
    print(f"Loaded {len(df)} frequency allocation entries")
    print("Access the application at: http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
