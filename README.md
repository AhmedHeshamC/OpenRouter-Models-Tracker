# OpenRouter Model Tracker By Ahmed Hesham

A Python-based automated monitoring system that tracks and catalogs new AI models from the OpenRouter platform. The script runs continuously in the background, checking for new models every 6 hours and maintaining a comprehensive database of discovered models.

## Features

- 🔍 **Automated Discovery**: Automatically fetches new AI models from OpenRouter's public API
- 📊 **Comprehensive Database**: Maintains a CSV database with detailed model information
- 🔄 **Smart Caching**: Prevents duplicate entries and only logs truly new models
- ⏰ **Scheduled Monitoring**: Runs every 6 hours to check for new additions
- 📝 **Detailed Logging**: Provides clear output about new discoveries or confirmation of no changes
- 🎯 **Efficient Operation**: Silent background process with minimal resource usage

## Prerequisites

- Python 3.13 or higher
- Internet connection for API access
- Required Python packages (install with `pip install requests schedule`)

## Installation

1. **Clone or download the script**:
   ```bash
   git clone <repository-url>
   cd orscarper
   # or download the script directly
   ```

2. **Install dependencies**:
   ```bash
   pip install requests schedule
   ```

3. **Verify Python version**:
   ```bash
   python --version  # Should be 3.13+
   ```

## Usage

### Basic Usage

Run the script in your terminal:

```bash
python openrouter_model_tracker.py
```

The script will:
1. Perform an initial run to fetch all current models
2. Create/update the `openrouter_models.csv` database
3. Schedule automatic checks every 6 hours
4. Run continuously in the background

### Understanding the Output

**When new models are found:**
```
2025-09-25 19:04:25,784 - INFO - Starting OpenRouter Model Tracker run...
2025-09-25 19:04:25,785 - INFO - New model found: Qwen: Qwen3 VL 235B A22B Thinking (API)
2025-09-25 19:04:25,785 - INFO - New model found: DeepSeek: DeepSeek V3.1 (API)
2025-09-25 19:04:25,791 - INFO - Added 2 new models to openrouter_models.csv
2025-09-25 19:04:25,791 - INFO - Completed run. Found 2 new models.
```

**When no new models are found:**
```
2025-09-25 19:07:26,127 - INFO - Starting OpenRouter Model Tracker run...
2025-09-25 19:07:26,128 - INFO - No new models found!
```

### Running in Background

For continuous monitoring, run the script in a background process:

**Linux/macOS:**
```bash
nohup python openrouter_model_tracker.py > tracker.log 2>&1 &
```

**Windows:**
```bash
start /B python openrouter_model_tracker.py
```

## Database Structure

The script maintains a CSV database (`openrouter_models.csv`) with the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `model_name` | Name of the AI model | `Qwen: Qwen3 VL 235B A22B Thinking` |
| `url` | Direct link to the model on OpenRouter | `https://openrouter.ai/models/qwen/qwen3-vl-235b-a22b-thinking` |
| `type` | Model type (currently all "API") | `API` |
| `date_added` | ISO timestamp when model was discovered | `2025-09-25T19:04:25.784123` |
| `prices` | Pricing information | `Prompt: 0.000001, Completion: 0.000005` |
| `model_id` | Unique identifier from OpenRouter API | `qwen/qwen3-vl-235b-a22b-thinking` |

## Configuration

### Scheduling

The script automatically schedules checks every 6 hours. You can modify this interval by editing the `schedule_runs()` method in the script:

```python
# Change 6 to your desired interval in hours
schedule.every(6).hours.do(self.run_once)
```

### Logging

The script uses Python's built-in logging module. To change log level or format, modify the logging configuration:

```python
# At the top of the script
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
```

Available log levels:
- `DEBUG`: Detailed debugging information
- `INFO`: General information (default)
- `WARNING`: Warning messages
- `ERROR`: Error messages only
- `CRITICAL`: Critical errors only

## How It Works

1. **API Integration**: Uses OpenRouter's public API endpoint (`https://openrouter.ai/api/v1/models`)
2. **Model Identification**: Each model is uniquely identified by its `model_id` from the API
3. **Caching System**: Maintains a local CSV database to track already discovered models
4. **Duplicate Prevention**: Compares new API results with cached models before adding
5. **Scheduled Execution**: Uses the `schedule` library for automatic periodic checks
6. **Data Persistence**: Saves all discovered models to `openrouter_models.csv`

## Architecture

The script follows a clean, object-oriented design with four main classes:

- **`Model`**: Data class representing AI models with all necessary attributes
- **`CSVManager`**: Handles CSV file operations (load/append models with error handling)
- **`OpenRouterScraper`**: Fetches model data from OpenRouter's public API
- **`ModelTracker`**: Main orchestrator class that coordinates all operations

## Error Handling

The script includes comprehensive error handling for:
- **Network timeouts**: 15-second timeout for API requests
- **API failures**: Graceful handling of HTTP errors and rate limits
- **File operations**: Robust CSV file management with fallback logging
- **Data validation**: Skips malformed models while continuing processing
- **JSON parsing**: Handles API response decoding errors

## Troubleshooting

### Common Issues

**Script won't run:**
```bash
# Check Python version
python --version  # Must be 3.13+

# Install missing dependencies
pip install requests schedule
```

**No models being found:**
```bash
# Check internet connection
curl https://openrouter.ai/api/v1/models

# Verify API accessibility
python -c "import requests; print(requests.get('https://openrouter.ai/api/v1/models', timeout=10).status_code)"
```

**CSV file errors:**
```bash
# The script will automatically recreate the CSV if it's corrupted
# Simply delete the CSV file and restart the script
rm openrouter_models.csv
python openrouter_model_tracker.py
```

**Permission errors:**
```bash
# Ensure you have write permissions in the directory
ls -la .
# If needed, run with appropriate permissions
python openrouter_model_tracker.py
```

### Debug Mode

For detailed debugging information, temporarily modify the logging level:

```python
# Change this line in the script
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
```

## Performance

- **Memory Usage**: Minimal (only loads current models into memory)
- **Network Usage**: Light API calls every 6 hours
- **Storage**: Compact CSV format (approximately 1KB per model)
- **CPU Usage**: Negligible during normal operation

## Security Considerations

- **No API Key Required**: Uses OpenRouter's public API endpoint
- **No Personal Data**: Only collects publicly available model information
- **Local Storage**: All data is stored locally in CSV format
- **Network Security**: Uses HTTPS for all API communications

## Contributing

This script is designed for educational and monitoring purposes. When contributing:

1. Follow Python best practices and PEP 8 style guidelines
2. Add comprehensive error handling for new features
3. Test thoroughly with the live OpenRouter API
4. Update documentation for any new functionality

## License

This project is intended for educational and personal use. Please respect OpenRouter's terms of service and API usage guidelines.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify your internet connection and Python version
3. Review the script's error messages for specific issues
4. Test with a fresh CSV file (delete `openrouter_models.csv` and restart)

## Future Enhancements

Potential improvements for future versions:
- Email notifications for new model discoveries
- Model categorization and filtering capabilities
- Web dashboard for viewing discovered models
- Configuration file for customizing intervals and settings
- Unit tests for comprehensive testing coverage
- Support for additional AI model platforms
