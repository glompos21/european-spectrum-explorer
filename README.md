# European Frequency Allocation Visualization

An interactive web application for visualizing the European Table of Frequency Allocations and Applications (ECA Table) covering the frequency range from 8.3 kHz to 3000 GHz.

## Features

- **Interactive Spectrum Visualization**: Visual representation of frequency allocations using Plotly
- **Advanced Filtering**: Filter by application, allocation type, frequency range, or text search
- **Logarithmic Scale**: Better visualization across the wide frequency range
- **Detailed Information**: Hover over bands to see detailed allocation information
- **Statistics Dashboard**: View overall statistics about frequency allocations
- **Responsive Design**: Works on desktop and mobile devices

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. Navigate to the project directory:
```bash
cd /home/glompos21/sync/syncthing-dell-laptop/projects/softwre_Hardware_PCB/ham/spectrumVisualazation
```

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the web server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

3. The application will load and display the frequency allocation spectrum.

## Features Guide

### Filtering Options

- **Search All Fields**: Enter any text to search across applications, allocations, notes, and standards
- **Filter by Application**: Select a specific application type (e.g., "Amateur", "Radiolocation")
- **Filter by Allocation**: Select a specific allocation category
- **Frequency Range**: Enter minimum and maximum frequencies in Hz to focus on a specific range

### Navigation Tips

- **Zoom**: Use the Plotly zoom tools to focus on specific frequency bands
- **Hover**: Move your mouse over any band to see detailed information
- **Reset**: Click "Reset All" to clear all filters and return to the full spectrum view
- **Statistics**: Click "Show Statistics" to view summary information

### Frequency Units Reference

When entering frequency ranges, use Hz as the base unit:
- 1 kHz = 1,000 Hz
- 1 MHz = 1,000,000 Hz
- 1 GHz = 1,000,000,000 Hz
- 1 THz = 1,000,000,000,000 Hz

**Examples:**
- To view VHF band (30-300 MHz): Min = 30000000, Max = 300000000
- To view UHF band (300 MHz - 3 GHz): Min = 300000000, Max = 3000000000

## Data Source

The application uses data from `ECA_Table_2025-10-23.csv`, which contains:
- Lower and Upper Frequency bounds
- Radio Regulations (RR) Region 1 Allocations
- European Common Allocations (ECA)
- Applications
- Standards
- ECC/ERC harmonization measures
- Notes and footnotes

## Project Structure

```
spectrumVisualazation/
├── app.py                      # Flask web application
├── data_processor.py           # Data processing and visualization logic
├── ECA_Table_2025-10-23.csv   # Frequency allocation data
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── templates/
    └── index.html             # Web interface template
```

## API Endpoints

The application provides several API endpoints:

- `GET /` - Main web interface
- `GET /api/spectrum_data` - Get filtered spectrum data
  - Query parameters: search, application, allocation, freq_min, freq_max
- `GET /api/statistics` - Get overall statistics
- `GET /api/search_suggestions?q=<query>` - Get search suggestions

## Technology Stack

- **Backend**: Flask (Python web framework)
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **Frontend**: HTML5, CSS3, JavaScript

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, you can change it by editing the last line in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change port to 5001
```

### CSV File Not Found
Ensure that `ECA_Table_2025-10-23.csv` is in the same directory as `app.py`.

### Slow Performance
If the visualization is slow with many entries, the application automatically samples the data to show 500 representative entries for better performance.

## Future Enhancements

Potential features for future versions:
- Export filtered results to CSV
- Compare different frequency ranges
- Historical data comparison
- Mobile app version
- Advanced analytics and reports
- Bookmark favorite frequency ranges

## License

This is a visualization tool for the European Conference of Postal and Telecommunications Administrations (CEPT) frequency allocation data.

## Support

For issues or questions about the application, please check:
- Ensure all dependencies are installed correctly
- Verify the CSV file is in the correct format
- Check the terminal for error messages when running the app

## Version

Version 1.0.0 - Initial Release (2025)
